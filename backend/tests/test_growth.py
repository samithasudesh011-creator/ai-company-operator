import pytest
from fastapi.testclient import TestClient

from app import agents
from app.db import connect
from app.main import app

client = TestClient(app)
MODEL = "pytest-growth"
PASSWORD = "pytest-password"


@pytest.fixture(autouse=True)
def setup(monkeypatch):
    monkeypatch.delenv("AGENTS_PAUSED", raising=False)
    monkeypatch.setenv("MAX_AGENT_RUNS_PER_DAY", "100000")
    monkeypatch.setenv("ADMIN_PASSWORD", PASSWORD)
    monkeypatch.setenv("GEMINI_MODEL_LITE", MODEL)
    made = []
    yield made
    with connect() as conn:
        conn.execute("delete from experiments where id = any(%s)", (made,))
        conn.execute("delete from agent_runs where model = %s", (MODEL,))


def fake(system, user, schema):
    return {"title": "Bundle offer", "hypothesis": "h", "action": "a", "metric": "orders",
            "success_criteria": "s", "evidence": "e"}, 10, 5


def test_experiment_is_proposed_and_decided_once(monkeypatch, setup):
    monkeypatch.setattr(agents, "generate", fake)
    res = client.post("/experiments", json={"password": PASSWORD})
    assert res.status_code == 200
    eid = res.json()["id"]
    setup.append(eid)
    url = f"/experiments/{eid}/approve"
    assert client.post(url, json={"password": PASSWORD}).json()["status"] == "approved"
    assert client.post(url, json={"password": PASSWORD}).status_code == 409


def test_wrong_password_makes_no_llm_call(monkeypatch):
    monkeypatch.setattr(agents, "generate", lambda *a: pytest.fail("LLM called"))
    assert client.post("/experiments", json={"password": "wrong-password"}).status_code == 401
