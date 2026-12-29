"""Human approval. The only place that can merge, and only with the admin password."""
import hmac
import os
import time
from typing import Literal

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app import github
from app.db import connect
from app.engineer import PATH

router = APIRouter()


class Decision(BaseModel):
    sha: str
    password: str


def _number(pr_url: str) -> int:
    return int(pr_url.rstrip("/").rsplit("/", 1)[1])


def _check_password(given: str):
    expected = os.environ.get("ADMIN_PASSWORD", "")
    if len(expected) < 8:
        raise HTTPException(503, "Set ADMIN_PASSWORD (8+ characters) in .env")
    if not hmac.compare_digest(given.encode(), expected.encode()):
        time.sleep(1)  # slows down guessing
        raise HTTPException(401, "Wrong password")


def _set_status(ticket_id: int, old: str, new: str):
    with connect() as conn:
        return conn.execute(
            "update tickets set status = %s, updated_at = now() "
            "where id = %s and status = %s returning pr_url",
            (new, ticket_id, old),
        ).fetchone()


@router.get("/approvals")
def list_approvals():
    with connect() as conn:
        rows = conn.execute(
            "select t.id, t.title, t.pr_url, o.detail as review, i.detail->>'test_output' as tests "
            "from tickets t "
            "left join lateral (select id from agent_runs where ticket_id = t.id "
            "  and agent = 'reviewer' and status = 'ok' order by id desc limit 1) r on true "
            "left join run_steps o on o.run_id = r.id and o.kind = 'output' "
            "left join run_steps i on i.run_id = r.id and i.kind = 'input' "
            "where t.status = 'awaiting_approval' order by t.id"
        ).fetchall()
    for row in rows:
        try:
            pr = github.get_pr(_number(row["pr_url"]))
            row.update(sha=pr["sha"], files=pr["files"], error=None)
        except github.GitHubError as e:
            row.update(sha=None, files=[], error=str(e)[:300])
    return rows


@router.post("/approvals/{ticket_id}/{decision}")
def decide(ticket_id: int, decision: Literal["approve", "reject"], body: Decision):
    _check_password(body.password)
    new = "deploying" if decision == "approve" else "rejected"
    # claim first, so a double click cannot act twice
    ticket = _set_status(ticket_id, "awaiting_approval", new)
    if ticket is None:
        raise HTTPException(409, "This ticket is not waiting for approval")
    try:
        number = _number(ticket["pr_url"])
        pr = github.get_pr(number)
        if decision == "reject":
            github.close_pr(number)
        elif not pr["merged"]:
            if [f["path"] for f in pr["files"]] != [PATH]:
                raise github.GitHubError("The PR changes unexpected files")
            github.merge_pr(number, body.sha)
    except Exception as e:
        _set_status(ticket_id, new, "awaiting_approval")
        if isinstance(e, github.GitHubError):
            raise HTTPException(502, str(e)[:300])
        raise
    with connect() as conn:
        conn.execute("insert into audit_log (ticket_id, action, sha) values (%s, %s, %s)",
                     (ticket_id, decision, body.sha))
    return {"status": new}
