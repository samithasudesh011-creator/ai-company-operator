"""Deploys approved fixes on this machine: pull, health check, roll back if it fails.

Runs as its own process (python -m app.deploy), because pulling new code restarts the API.
"""
import os
import subprocess
import sys
import time
from pathlib import Path

import httpx

from app import github, telegram
from app.db import connect
from app.memory import remember

BACKEND = Path(__file__).resolve().parents[1]


class DeployError(Exception):
    pass


def git(*args: str) -> str:
    done = subprocess.run(["git", *args], cwd=BACKEND, capture_output=True, text=True, timeout=120)
    if done.returncode:
        raise DeployError(f"git {args[0]} failed: {done.stderr.strip()[:300]}")
    return done.stdout.strip()


def healthy() -> bool:
    try:
        tests = subprocess.run([sys.executable, "-m", "pytest", "-q", "tests/test_checkout.py"],
                               cwd=BACKEND, capture_output=True, timeout=180)
    except subprocess.TimeoutExpired:
        return False
    if tests.returncode:
        return False
    url = os.environ.get("API_URL", "http://127.0.0.1:8001") + "/health"
    for _ in range(10):  # the API needs a moment to reload
        time.sleep(3)
        try:
            if httpx.get(url, timeout=5).status_code == 200:
                return True
        except httpx.HTTPError:
            pass
    return False


def _finish(ticket_id: int, status: str, note: str | None, message: str):
    with connect() as conn:
        conn.execute("update tickets set status = %s, fix_error = %s, updated_at = now() "
                     "where id = %s and status = 'deploying'", (status, note, ticket_id))
    if status == "resolved":
        remember()
    telegram.notify(f"Ticket #{ticket_id}: {message}")


def deploy(ticket_id: int, pr_url: str):
    # never pull or revert on top of unfinished local work
    if git("branch", "--show-current") != "main" or git("status", "--porcelain", "--untracked-files=no"):
        raise DeployError("Be on main with no uncommitted changes, then run again")
    merge_sha = github.get_pr(int(pr_url.rstrip("/").rsplit("/", 1)[1]))["merge_sha"]
    git("pull", "--ff-only")
    git("merge-base", "--is-ancestor", merge_sha, "HEAD")
    if healthy():
        return _finish(ticket_id, "resolved", None, "deployed, health check passed")
    try:
        git("revert", "--no-edit", "-m", "1", merge_sha)
        git("push")
    except DeployError as e:
        return _finish(ticket_id, "failed", f"Rollback failed: {e}"[:500],
                       "health check failed AND rollback failed. Check the repository now.")
    _finish(ticket_id, "rolled_back", "Health check failed after deploy",
            "health check failed, the change was rolled back")


def main():
    with connect() as conn:
        tickets = conn.execute(
            "select id, pr_url from tickets where status = 'deploying' order by id").fetchall()
    if not tickets:
        print("Nothing to deploy")
    for t in tickets:
        try:
            deploy(t["id"], t["pr_url"])
            print(f"Ticket #{t['id']}: done, see the board")
        except (DeployError, github.GitHubError, subprocess.TimeoutExpired) as e:
            # stays in 'deploying' so it can be run again
            print(f"Ticket #{t['id']} not deployed: {e}")


if __name__ == "__main__":
    main()
