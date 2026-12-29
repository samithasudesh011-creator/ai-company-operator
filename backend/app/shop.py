from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.db import connect

router = APIRouter()

COUPONS = {"WELCOME10": 10, "SAVE20": 20}


class Item(BaseModel):
    product_id: int
    quantity: int = Field(gt=0, le=20)


class Checkout(BaseModel):
    email: str
    country: str
    items: list[Item] = Field(min_length=1)
    coupon: str | None = None


@router.get("/products")
def list_products():
    with connect() as conn:
        return conn.execute(
            "select id, name, price_cents, stock from products order by id"
        ).fetchall()


@router.post("/checkout", status_code=201)
def checkout(body: Checkout):
    with connect() as conn:
        total = 0
        lines = []
        for item in body.items:
            product = conn.execute(
                "update products set stock = stock - %s "
                "where id = %s and stock >= %s returning price_cents",
                (item.quantity, item.product_id, item.quantity),
            ).fetchone()
            if product is None:
                raise HTTPException(409, "Product unavailable")
            total += product["price_cents"] * item.quantity
            lines.append((item.product_id, item.quantity, product["price_cents"]))

        code = body.coupon.strip().upper() if body.coupon is not None else ""
        discount = total * COUPONS.get(code, 0) // 100

        customer = conn.execute(
            "insert into customers (email, country) values (%s, %s) "
            "on conflict (email) do update set email = excluded.email returning id",
            (body.email, body.country),
        ).fetchone()
        order = conn.execute(
            "insert into orders (customer_id, total_cents) values (%s, %s) returning id",
            (customer["id"], total - discount),
        ).fetchone()
        for product_id, quantity, price in lines:
            conn.execute(
                "insert into order_items (order_id, product_id, quantity, unit_price_cents) "
                "values (%s, %s, %s, %s)",
                (order["id"], product_id, quantity, price),
            )
        return {"order_id": order["id"], "total_cents": total - discount}
