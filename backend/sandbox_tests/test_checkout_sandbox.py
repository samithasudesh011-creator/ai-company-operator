"""Runs inside the sandbox: no network, no database. The Engineer agent cannot edit this file."""
from app import shop


class FakeConn:
    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def execute(self, sql, params=None):
        if "update products" in sql:
            self.row = {"price_cents": 1999}
        else:
            self.row = {"id": 1}
        return self

    def fetchone(self):
        return self.row


def order(monkeypatch, **extra):
    monkeypatch.setattr(shop, "connect", FakeConn)
    body = shop.Checkout(email="a@example.com", country="LK",
                         items=[{"product_id": 1, "quantity": 2}], **extra)
    return shop.checkout(body)["total_cents"]


def test_without_coupon(monkeypatch):
    assert order(monkeypatch) == 3998


def test_with_coupon(monkeypatch):
    assert order(monkeypatch, coupon="WELCOME10") == 3599


def test_unknown_coupon(monkeypatch):
    assert order(monkeypatch, coupon="NOPE") == 3998
