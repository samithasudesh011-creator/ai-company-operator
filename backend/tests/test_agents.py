import pytest
from fastapi.testclient import TestClient

from app import agents
from app.db import connect
from app.llm import LLMError
from app.main import app

client = TestClient(app)
EMAIL = "pytest-agents@example.com"


@pytest.fixture(autouse=True)
def cleanup(monkeypatch):
    monkeypatch.delenv("AGENTS_PAUSED", raising=False)
    monkeypatch.setenv("MAX_AGENT_RUNS_PER_DAY", "100000")
    yield
    with connect() as conn:
        conn.execute("delete from tickets where customer_email = %s", (EMAIL,))


def fake(route="engineer", reply="Thanks, we are checking this."):
    seen = []

    def generate(system, user, schema):
        seen.append(user)
        if "route" in schema["properties"]:
            return {"route": route, "priority": "high", "reason": "test"}, 10, 5
        return {"reply": reply}, 10, 5

    return generate, seen


def complain(message="Checkout is not working"):
    res = client.post("/complaints", json={"email": EMAIL, "message": message})
    assert res.status_code == 202
    return res.json()["ticket_id"]


def ticket(ticket_id):
    return next(t for t in client.get("/tickets").json() if t["id"] == ticket_id)


def runs(ticket_id):
    return [r for r in client.get("/runs").json() if r["ticket_id"] == ticket_id]


def test_complaint_is_routed_and_traced(monkeypatch):
    generate, seen = fake()
    monkeypatch.setattr(agents, "generate", generate)
    tid = complain("Checkout broken, mail me at a@b.com or +94 77 123 4567")
    t = ticket(tid)
    assert (t["status"], t["route"], t["priority"]) == ("triaged", "engineer", "high")
    assert t["reply_draft"] and not t["needs_human"]
    assert [r["agent"] for r in runs(tid)] == ["support", "manager"]
    assert "a@b.com" not in seen[0] and "123 4567" not in seen[0]


def test_refund_promise_is_flagged(monkeypatch):
    monkeypatch.setattr(agents, "generate", fake("support", "We will refund you.")[0])
    assert ticket(complain())["needs_human"]


def test_llm_failure_keeps_ticket_new_and_can_rerun(monkeypatch):
    def broken(*args):
        raise LLMError("boom")

    monkeypatch.setattr(agents, "generate", broken)
    tid = complain()
    assert ticket(tid)["status"] == "new"
    assert runs(tid)[0]["error"] == "boom"
    monkeypatch.setattr(agents, "generate", fake()[0])
    assert client.post(f"/tickets/{tid}/run").status_code == 202
    assert ticket(tid)["status"] == "triaged"
    assert client.post(f"/tickets/{tid}/run").status_code == 409


def test_pause_switch_stops_llm_calls(monkeypatch):
    monkeypatch.setenv("AGENTS_PAUSED", "1")
    monkeypatch.setattr(agents, "generate", lambda *a: pytest.fail("LLM called"))
    assert ticket(complain())["status"] == "new"
