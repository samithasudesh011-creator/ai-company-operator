from fastapi import APIRouter

from app.db import connect

router = APIRouter()

SQL = """
with o as (
    select
        count(*) filter (where created_at >= now() - interval '30 days') as orders,
        count(*) filter (where created_at < now() - interval '30 days') as orders_prev,
        coalesce(sum(total_cents) filter (where created_at >= now() - interval '30 days'), 0)::bigint as revenue_cents,
        coalesce(sum(total_cents) filter (where created_at < now() - interval '30 days'), 0)::bigint as revenue_cents_prev
    from orders
    where status = 'paid' and created_at >= now() - interval '60 days'
), c as (
    select
        count(*) filter (where created_at >= now() - interval '30 days') as customers,
        count(*) filter (where created_at < now() - interval '30 days') as customers_prev
    from customers
    where created_at >= now() - interval '60 days'
)
select * from o, c
"""


@router.get("/metrics/summary")
def summary():
    with connect() as conn:
        return conn.execute(SQL).fetchone()


DAILY_SQL = """
select to_char(d, 'YYYY-MM-DD') as day,
    coalesce(sum(o.total_cents), 0)::bigint as revenue_cents,
    count(o.id)::int as orders
from generate_series(current_date - 29, current_date, interval '1 day') d
left join orders o on o.status = 'paid'
    and o.created_at >= d and o.created_at < d + interval '1 day'
group by d
order by d
"""


@router.get("/metrics/daily")
def daily():
    with connect() as conn:
        return conn.execute(DAILY_SQL).fetchall()
