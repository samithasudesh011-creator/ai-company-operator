"""Incident memory. Only fixes that a human approved and that passed the health check get in."""
import re

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.db import connect

router = APIRouter()


def remember():
    """Stores every resolved engineer ticket that has no memory yet."""
    from app.agents import mask

    with connect() as conn:
        rows = conn.execute(
            "select distinct on (t.id) t.id, t.title, s.detail->>'summary' as summary "
            "from tickets t "
            "join agent_runs r on r.ticket_id = t.id and r.agent = 'engineer' and r.status = 'ok' "
            "join run_steps s on s.run_id = r.id and s.kind = 'output' "
            "where t.status = 'resolved' "
            "and not exists (select 1 from memories m where m.ticket_id = t.id) "
            "order by t.id, r.id desc"
        ).fetchall()
        for row in rows:
            conn.execute(
                "insert into memories (ticket_id, content) values (%s, %s) on conflict do nothing",
                (row["id"], mask(f"Complaint: {row['title']}. Fix: {row['summary']}")))


def search(text: str) -> list[dict]:
    words = " | ".join(sorted(set(re.findall(r"[a-zA-Z]{3,}", text))))
    if not words:
        return []
    with connect() as conn:
        return conn.execute(
            "select m.id, m.ticket_id, m.content "
            "from memories m, to_tsquery('english', %s) q "
            "where m.verified and m.expires_at > now() and to_tsvector('english', m.content) @@ q "
            "order by ts_rank(to_tsvector('english', m.content), q) desc limit 3",
            (words,),
        ).fetchall()


@router.get("/memories")
def list_memories():
    with connect() as conn:
        return conn.execute(
            "select id, ticket_id, content, expires_at, expires_at <= now() as expired "
            "from memories order by id desc"
        ).fetchall()


class Password(BaseModel):
    password: str


@router.post("/memories/{memory_id}/expire")
def expire(memory_id: int, body: Password):
    from app.approvals import _check_password

    _check_password(body.password)
    with connect() as conn:
        row = conn.execute("update memories set expires_at = now() where id = %s returning id",
                           (memory_id,)).fetchone()
    if row is None:
        raise HTTPException(404, "Memory not found")
    return row
