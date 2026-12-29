import pytest
from fastapi.testclient import TestClient

from app import github
from app.db import connect
from app.main import app

EMAIL = "pytest-approval@example.com"
client = TestClient(app)


@pytest.fixture
def setup(monkeypatch):
    monkeypatch.setenv("ADMIN_PASSWORD", "test-password")
    merged = []
    monkeypatch.setattr(github, "get_pr", lambda n: {
        "sha": "abc", "merged": False, "files": [{"path": "backend/app/shop.py", "patch": ""}]})
    monkeypatch.setattr(github, "merge_pr", lambda n, sha: merged.append((n, sha)))
    with connect() as conn:
        tid = conn.execute(
            "insert into tickets (title, body, customer_email, status, route, pr_url) "
            "values ('bug', 'x', %s, 'awaiting_approval', 'engineer', "
            "'https://github.com/o/r/pull/7') returning id", (EMAIL,)).fetchone()["id"]
    yield tid, merged
    with connect() as conn:
        conn.execute("delete from tickets where customer_email = %s", (EMAIL,))


def approve(tid, password):
    return client.post(f"/approvals/{tid}/approve", json={"sha": "abc", "password": password})


def test_wrong_password_never_merges(setup):
    tid, merged = setup
    assert approve(tid, "nope").status_code == 401
    assert merged == []


def test_approve_merges_once(setup):
    tid, merged = setup
    assert approve(tid, "test-password").json() == {"status": "deploying"}
    assert approve(tid, "test-password").status_code == 409
    assert merged == [(7, "abc")]
