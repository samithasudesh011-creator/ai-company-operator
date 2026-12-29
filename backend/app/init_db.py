import os
from pathlib import Path

import psycopg
from dotenv import load_dotenv

APP_DIR = Path(__file__).resolve().parent
load_dotenv(APP_DIR.parents[1] / ".env", encoding="utf-8-sig")

with psycopg.connect(os.environ["DATABASE_URL"]) as conn:
    conn.execute((APP_DIR / "schema.sql").read_text(encoding="utf-8-sig"))
    rows = conn.execute(
        "select tablename from pg_tables where schemaname = 'public' order by 1"
    ).fetchall()
    print("Tables:", [r[0] for r in rows])

from app.memory import remember  # noqa: E402

remember()  # backfill fixes that were resolved before memory existed
