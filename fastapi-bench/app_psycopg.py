import getpass
import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.responses import PlainTextResponse
from psycopg_pool import AsyncConnectionPool

# PostgreSQL connection string
db_user = os.getenv('DB_USER') or getpass.getuser()
db_pass = os.getenv('DB_PASS')
db_url = f"postgresql://{db_user}:{db_pass}@localhost:5432/benchmark"

# Connection pool reference
pool = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    global pool
    async with AsyncConnectionPool(
        db_url,
        max_size=15,
        min_size=5,
    ) as pool:
        yield


app = FastAPI(lifespan=lifespan)


@app.get("/")
async def read_root():
    return PlainTextResponse("Hello, world. This is the index.")


@app.get("/quote/")
async def quote() -> PlainTextResponse:
    assert pool is not None
    async with pool.connection() as conn:
        async with conn.cursor() as cur:

            await cur.execute(
                "SELECT q.id, q.quote_text, a.name FROM quotes_quote q "
                "JOIN quotes_author a ON q.author_id = a.id "
                "ORDER BY RANDOM() LIMIT 1"
            )
            row = await cur.fetchone()
            assert row is not None
            return PlainTextResponse(f"{row[1]}\n\n--{row[2]}")
