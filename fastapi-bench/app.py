import getpass
import os

from fastapi import FastAPI
from fastapi.responses import PlainTextResponse
from sqlalchemy import ForeignKey, func, select
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from sqlalchemy.orm import (
    DeclarativeBase,
    Mapped,
    mapped_column,
    relationship,
    selectinload,
)
from sqlalchemy.pool import NullPool

app = FastAPI()

# Share the same db
DATABASE_URL = f"postgresql+psycopg://{os.getenv('DB_USER') or getpass.getuser()}:{os.getenv('DB_PASS')}@localhost:5432/benchmark"

# Create engine with connection pooling
engine = create_async_engine(
    DATABASE_URL,
    pool_pre_ping=True,  # Verify connections before using
    poolclass=None
    if os.getenv("DB_USE_POOL", "True") in ("true", "True", "1")
    else NullPool,
)
sessions = async_sessionmaker(engine)


class Base(DeclarativeBase): ...


class Author(Base):
    __tablename__ = "quotes_author"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str]


class Quote(Base):
    __tablename__ = "quotes_quote"
    id: Mapped[int] = mapped_column(primary_key=True)
    author_id: Mapped[int] = mapped_column(ForeignKey("quotes_author.id"))
    author: Mapped[Author] = relationship()
    quote_text: Mapped[str]
    views: Mapped[int] = mapped_column(default=0)


@app.get("/")
async def read_root():
    return PlainTextResponse("Hello, world. This is the index.")


@app.get("/quote/")
async def quote() -> PlainTextResponse:
    async with sessions() as session:
        statement = (
            select(Quote)
            .order_by(func.random())
            .limit(1)
            .options(selectinload(Quote.author))
        )
        result = await session.execute(statement)
        quote = result.scalar_one()
        return PlainTextResponse(f"{quote.quote_text}\n\n--{quote.author.name}")
