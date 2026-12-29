import pytest

from app import deploy, github


@pytest.fixture
def calls(monkeypatch):
    seen = {"git": [], "finish": []}

    def git(*args):
        seen["git"].append(args[0])
        return "main" if args[0] == "branch" else ""

    monkeypatch.setattr(deploy, "git", git)
    monkeypatch.setattr(github, "get_pr", lambda n: {"merge_sha": "abc"})
    monkeypatch.setattr(deploy, "_finish", lambda tid, status, *a: seen["finish"].append(status))
    return seen


def test_healthy_deploy_resolves(calls, monkeypatch):
    monkeypatch.setattr(deploy, "healthy", lambda: True)
    deploy.deploy(1, "https://github.com/o/r/pull/7")
    assert calls["finish"] == ["resolved"]
    assert "revert" not in calls["git"]


def test_failed_health_check_rolls_back(calls, monkeypatch):
    monkeypatch.setattr(deploy, "healthy", lambda: False)
    deploy.deploy(1, "https://github.com/o/r/pull/7")
    assert calls["finish"] == ["rolled_back"]
    assert calls["git"][-2:] == ["revert", "push"]
