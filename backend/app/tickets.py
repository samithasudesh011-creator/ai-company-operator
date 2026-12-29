from fastapi import APIRouter, BackgroundTasks, HTTPException
from pydantic import BaseModel, Field

from app.agents import process_ticket
from app.db import connect
from app.engineer import claim, fix_ticket

router = APIRouter()


class Complaint(BaseModel):
    email: str = Field(min_length=3, max_length=200)
    message: str = Field(min_length=3, max_length=2000)


@router.post("/complaints", status_code=202)
def create_complaint(body: Complaint, tasks: BackgroundTasks):
    with connect() as conn:
        ticket = conn.execute(
            "insert into tickets (title, body, customer_email) values (%s, %s, %s) returning id",
            (body.message[:80], body.message, body.email),
        ).fetchone()
    # ponytail: in-process background task; move to the jobs table when retries matter
    tasks.add_task(process_ticket, ticket["id"])
    return {"ticket_id": ticket["id"]}


@router.post("/tickets/{ticket_id}/run", status_code=202)
def run_ticket(ticket_id: int, tasks: BackgroundTasks):
    with connect() as conn:
        row = conn.execute("select status from tickets where id = %s", (ticket_id,)).fetchone()
    if row is None:
        raise HTTPException(404, "Ticket not found")
    if row["status"] != "new":
        raise HTTPException(409, "Only new tickets can be run")
    tasks.add_task(process_ticket, ticket_id)
    return {"ticket_id": ticket_id}


@router.post("/tickets/{ticket_id}/fix", status_code=202)
def fix(ticket_id: int, tasks: BackgroundTasks):
    ticket = claim(ticket_id)
    if ticket is None:
        raise HTTPException(409, "Only triaged or failed engineer tickets can be fixed")
    tasks.add_task(fix_ticket, ticket_id, ticket)
    return {"ticket_id": ticket_id}


@router.get("/tickets")
def list_tickets():
    with connect() as conn:
        return conn.execute(
            "select id, title, priority, status, route, reply_draft, needs_human, pr_url, fix_error "
            "from tickets order by created_at desc, id desc"
        ).fetchall()


@router.get("/runs")
def list_runs():
    with connect() as conn:
        return conn.execute(
            "select r.id, r.ticket_id, r.agent, r.status, r.model, r.tokens_in, r.tokens_out, "
            "r.latency_ms, r.error, "
            "coalesce(json_agg(json_build_object('kind', s.kind, 'detail', s.detail) order by s.id) "
            "filter (where s.id is not null), '[]') as steps "
            "from agent_runs r left join run_steps s on s.run_id = r.id "
            "group by r.id order by r.id desc limit 50"
        ).fetchall()
