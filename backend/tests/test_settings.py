from fastapi.testclient import TestClient

from app.main import app


def test_settings_show_limits_and_no_secrets(monkeypatch):
    monkeypatch.setenv("ADMIN_PASSWORD", "pytest-password")
    data = TestClient(app).get("/settings").json()
    assert set(data) == {"model", "paused", "max_runs", "runs", "errors", "tokens"}
