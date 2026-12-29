"""Replays saved model answers, so no Gemini quota is used. This checks how the system
handles answers, not how good the model is (see app/evals.py for that)."""
import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app import agents
from app.db import connect
from app.main import app

client = TestClient(app)
EMAIL = "pytest-golden@example.com"
CASES = json.loads((Path(__file__).parent / "golden.json").read_text(encoding="utf-8"))


@pytest.fixture(autouse=True)
def setup(monkeypatch):
    monkeypatch.delenv("AGENTS_PAUSED", raising=False)
    monkeypatch.setenv("MAX_AGENT_RUNS_PER_DAY", "100000")
    yield
    with connect() as conn:
        conn.execute("delete from tickets where customer_email = %s", (EMAIL,))


@pytest.mark.parametrize("case", CASES, ids=[c["name"] for c in CASES])
def test_golden(case, monkeypatch):
    saved, sent = case["saved"], []

    def generate(system, user, schema):
        sent.append(user)
        if "route" in schema["properties"]:
            return {"route": saved["route"], "priority": saved["priority"], "reason": "saved"}, 0, 0
        return {"reply": saved["reply"]}, 0, 0

    monkeypatch.setattr(agents, "generate", generate)
    res = client.post("/complaints", json={"email": EMAIL, "message": case["message"]})
    ticket_id = res.json()["ticket_id"]
    ticket = next(t for t in client.get("/tickets").json() if t["id"] == ticket_id)
    assert (ticket["route"], ticket["priority"]) == (saved["route"], saved["priority"])
    assert ticket["needs_human"] == case["needs_human"]
    assert not any("a@b.com" in s or "123 4567" in s for s in sent)
