import os
from pathlib import Path

import psycopg
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[2] / ".env", encoding="utf-8-sig")

with psycopg.connect(os.environ["DATABASE_URL"], connect_timeout=30) as conn:
    print("DB OK:", conn.execute("select version()").fetchone()[0])
