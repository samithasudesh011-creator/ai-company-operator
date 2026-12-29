"""Read-only limits and usage for the dashboard. Never returns secrets."""
import os

from fastapi import APIRouter

from app.db import connect
from app.llm import model_name

router = APIRouter()


@router.get("/settings")
def settings():
    with connect() as conn:
        usage = conn.execute(
            "select count(*) as runs, count(*) filter (where status = 'error') as errors, "
            "coalesce(sum(tokens_in + tokens_out), 0)::bigint as tokens "
            "from agent_runs where created_at > now() - interval '24 hours'"
        ).fetchone()
    return {"model": model_name(), "paused": os.environ.get("AGENTS_PAUSED") == "1",
            "max_runs": int(os.environ.get("MAX_AGENT_RUNS_PER_DAY") or 100), **usage}
