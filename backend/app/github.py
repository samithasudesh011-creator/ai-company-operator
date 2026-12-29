"""The only GitHub actions the Engineer has: read a file, open a PR. There is no merge here."""
import base64
import os
import time

import httpx


class GitHubError(Exception):
    pass


def _call(method: str, path: str, **kwargs) -> dict:
    token, repo = os.environ.get("GITHUB_TOKEN"), os.environ.get("GITHUB_REPO")
    if not token or not repo:
        raise GitHubError("GITHUB_TOKEN or GITHUB_REPO is missing in .env")
    try:
        res = httpx.request(
            method, f"https://api.github.com/repos/{repo}/{path}", timeout=30,
            headers={"Authorization": f"Bearer {token}",
                     "Accept": "application/vnd.github+json"}, **kwargs)
    except httpx.HTTPError as e:
        raise GitHubError(f"GitHub request failed: {type(e).__name__}") from e
    if res.status_code >= 300:
        raise GitHubError(f"GitHub HTTP {res.status_code} on {method} {path}: {res.text[:200]}")
    return res.json()


def read_file(path: str) -> dict:
    base = _call("GET", "git/ref/heads/main")["object"]["sha"]
    data = _call("GET", f"contents/{path}", params={"ref": base})
    return {"base": base, "sha": data["sha"],
            "content": base64.b64decode(data["content"]).decode("utf-8-sig")}


def open_pr(ticket_id: int, path: str, source: dict, content: str, body: str) -> str:
    branch = f"agent/ticket-{ticket_id}-{int(time.time())}"
    title = f"Fix for ticket #{ticket_id}"
    _call("POST", "git/refs", json={"ref": f"refs/heads/{branch}", "sha": source["base"]})
    _call("PUT", f"contents/{path}", json={
        "message": title, "branch": branch, "sha": source["sha"],
        "content": base64.b64encode(content.encode("utf-8")).decode()})
    pr = _call("POST", "pulls", json={
        "title": title, "head": branch, "base": "main", "body": body})
    return pr["html_url"]
