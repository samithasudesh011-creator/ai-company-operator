import pytest

from app import agents, github, sandbox, telegram
from app.db import connect
from app.engineer import claim, fix_ticket

EMAIL = "pytest-engineer@example.com"


@pytest.fixture
def ticket_id(monkeypatch):
    monkeypatch.delenv("AGENTS_PAUSED", raising=False)
    monkeypatch.setenv("MAX_AGENT_RUNS_PER_DAY", "100000")
    monkeypatch.setattr(agents, "generate",
                        lambda *a: ({"content": "new code", "summary": "fixed"}, 10, 5))
    monkeypatch.setattr(github, "read_file",
                        lambda path: {"base": "b", "sha": "s", "content": "old code\n"})
    with connect() as conn:
        tid = conn.execute(
            "insert into tickets (title, body, customer_email, status, route) "
            "values ('bug', 'checkout broken', %s, 'triaged', 'engineer') returning id",
            (EMAIL,),
        ).fetchone()["id"]
    yield tid
    with connect() as conn:
        conn.execute("delete from tickets where customer_email = %s", (EMAIL,))


def row(tid):
    with connect() as conn:
        return conn.execute("select status, pr_url, fix_error from tickets where id = %s",
                            (tid,)).fetchone()


def test_passing_fix_opens_pr(ticket_id, monkeypatch):
    monkeypatch.setattr(sandbox, "run_tests", lambda *a: (True, "3 passed"))
    monkeypatch.setattr(github, "open_pr", lambda *a: "https://example.com/pr/1")
    ticket = claim(ticket_id)
    assert claim(ticket_id) is None
    fix_ticket(ticket_id, ticket)
    assert row(ticket_id)["status"] == "review"
    assert row(ticket_id)["pr_url"] == "https://example.com/pr/1"


def test_three_failures_never_open_pr(ticket_id, monkeypatch):
    calls = []
    monkeypatch.setattr(sandbox, "run_tests", lambda *a: calls.append(1) or (False, "1 failed"))
    monkeypatch.setattr(github, "open_pr", lambda *a: pytest.fail("PR opened"))
    fix_ticket(ticket_id, claim(ticket_id))
    assert len(calls) == 3
    assert row(ticket_id)["status"] == "failed"


def test_approved_review_waits_for_human(ticket_id, monkeypatch):
    sent = []
    answers = iter([{"content": "new code", "summary": "fixed"},
                    {"approve": True, "risk": "low", "reason": "small fix"}])
    monkeypatch.setattr(agents, "generate", lambda *a: (next(answers), 10, 5))
    monkeypatch.setattr(sandbox, "run_tests", lambda *a: (True, "3 passed"))
    monkeypatch.setattr(github, "open_pr", lambda *a: "https://example.com/pr/1")
    monkeypatch.setattr(telegram, "notify", sent.append)
    fix_ticket(ticket_id, claim(ticket_id))
    assert row(ticket_id)["status"] == "awaiting_approval"
    assert len(sent) == 1
