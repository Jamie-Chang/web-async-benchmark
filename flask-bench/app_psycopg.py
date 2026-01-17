import getpass
import os

from flask import Flask
from psycopg_pool import ConnectionPool

app = Flask(__name__)

# Database configuration
db_user = os.getenv("DB_USER") or getpass.getuser()
db_pass = os.getenv("DB_PASS", "")
db_host = "localhost"
db_port = "5432"
db_name = "benchmark"

DATABASE_URL = f"postgresql://{db_user}:{db_pass}@{db_host}:{db_port}/{db_name}"

# Create connection pool
pool = ConnectionPool(DATABASE_URL, min_size=5, max_size=15, num_workers=10)


@app.get("/")
def read_root():
    return "Hello, world. This is the index."


@app.get("/quote/")
def quote():
    with pool.connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT q.id, q.quote_text, a.name
                FROM quotes_quote q
                JOIN quotes_author a ON q.author_id = a.id
                ORDER BY RANDOM()
                LIMIT 1
            """)
            result = cur.fetchone()
            assert result is not None
            quote_text, author_name = result[1:3]
            return f"{quote_text}\n\n--{author_name}"
