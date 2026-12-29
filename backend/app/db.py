import os
from pathlib import Path

import psycopg
from dotenv import load_dotenv
from psycopg.rows import dict_row

load_dotenv(Path(__file__).resolve().parents[2] / ".env", encoding="utf-8-sig")


def connect():
    return psycopg.connect(os.environ["DATABASE_URL"], row_factory=dict_row)
