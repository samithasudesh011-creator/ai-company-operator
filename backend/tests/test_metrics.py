from fastapi.testclient import TestClient

from app.main import app


def test_daily_metrics_cover_30_days():
    days = TestClient(app).get("/metrics/daily").json()
    assert len(days) == 30
    assert [d["day"] for d in days] == sorted(d["day"] for d in days)
