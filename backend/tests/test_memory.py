import pytest
from psycopg.types.json import Jsonb

from app import memory
from app.db import connect

EMAIL = "pytest-memory@example.com"


@pytest.fixture
def ticket_id():
    with connect() as conn:
        tid = conn.execute(
            "insert into tickets (title, body, customer_email, status) "
            "values ('zebracorn checkout broken', 'x', %s, 'resolved') returning id",
            (EMAIL,)).fetchone()["id"]
        run = conn.execute(
            "insert into agent_runs (ticket_id, agent, model, status) "
            "values (%s, 'engineer', 'test', 'ok') returning id", (tid,)).fetchone()["id"]
        conn.execute("insert into run_steps (run_id, kind, detail) values (%s, 'output', %s)",
                     (run, Jsonb({"summary": "handled it"})))
    yield tid
    with connect() as conn:
        conn.execute("delete from tickets where customer_email = %s", (EMAIL,))


def test_resolved_fix_is_found_until_it_expires(ticket_id):
    memory.remember()
    memory.remember()  # no duplicates
    found = memory.search("zebracorn problem")
    assert [m["ticket_id"] for m in found] == [ticket_id]
    with connect() as conn:
        conn.execute("update memories set expires_at = now() where ticket_id = %s", (ticket_id,))
    assert memory.search("zebracorn problem") == []
