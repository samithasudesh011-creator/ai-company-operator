from fastapi.testclient import TestClient

from app.db import connect
from app.main import app

client = TestClient(app)
EMAIL = "pytest@example.com"


def cleanup(order_id):
    with connect() as conn:
        conn.execute(
            "update products p set stock = p.stock + i.quantity "
            "from order_items i where i.product_id = p.id and i.order_id = %s",
            (order_id,),
        )
        conn.execute("delete from orders where id = %s", (order_id,))
        conn.execute(
            "delete from customers c where c.email = %s "
            "and not exists (select 1 from orders o where o.customer_id = c.id)",
            (EMAIL,),
        )


def place_order(**extra):
    payload = {"email": EMAIL, "country": "LK",
               "items": [{"product_id": 1, "quantity": 2}], **extra}
    response = client.post("/checkout", json=payload)
    if response.status_code == 201:
        cleanup(response.json()["order_id"])
    return response


def test_checkout_without_coupon():
    response = place_order()
    assert response.status_code == 201
    assert response.json()["total_cents"] == 3998


def test_checkout_with_coupon():
    response = place_order(coupon="WELCOME10")
    assert response.status_code == 201
    assert response.json()["total_cents"] == 3599
