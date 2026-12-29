from app.db import connect

TICKETS = [
    ("Checkout is not working", "customer1@example.com", "high", "new"),
    ("Where is my order?", "customer2@example.com", "medium", "new"),
    ("Product page loads slowly", "customer3@example.com", "low", "triaged"),
    ("Wrong total shown in cart", "customer4@example.com", "high", "fixing"),
    ("Question about USB-C Hub", "customer5@example.com", "low", "resolved"),
]

with connect() as conn:
    if conn.execute("select count(*) as n from tickets").fetchone()["n"]:
        print("Tickets already seeded")
    else:
        for row in TICKETS:
            conn.execute(
                "insert into tickets (title, customer_email, priority, status) "
                "values (%s, %s, %s, %s)",
                row,
            )
        print("Seeded", len(TICKETS), "tickets")
