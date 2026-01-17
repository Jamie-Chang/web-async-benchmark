import getpass
import os

from flask import Flask
from sqlalchemy import ForeignKey, func, select
from sqlalchemy.orm import (
    DeclarativeBase,
    Mapped,
    mapped_column,
    relationship,
    Session,
    selectinload,
)
from sqlalchemy import create_engine
from sqlalchemy.pool import NullPool

app = Flask(__name__)

# Database configuration
DATABASE_URL = f"postgresql+psycopg://{os.getenv('DB_USER') or getpass.getuser()}:{os.getenv('DB_PASS')}@localhost:5432/benchmark"

# Create engine with connection pooling
engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    poolclass=None if os.getenv("DB_USE_POOL", "True") in ("true", "True", "1") else NullPool,
)


class Base(DeclarativeBase):
    pass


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
def read_root():
    return "Hello, world. This is the index."


@app.get("/quote/")
def quote():
    with Session(engine) as session:
        statement = (
            select(Quote)
            .order_by(func.random())
            .limit(1)
            .options(selectinload(Quote.author))
        )
        quote_obj = session.execute(statement).scalar_one()
        return f"{quote_obj.quote_text}\n\n--{quote_obj.author.name}"


@app.get("/quote_views/")
def quote_views():
    with Session(engine) as session:
        statement = (
            select(Quote)
            .with_for_update()
            .order_by(func.random())
            .limit(1)
            .options(selectinload(Quote.author))
        )
        quote_obj = session.execute(statement).scalar_one()
        quote_obj.views += 1
        session.commit()
        return f"{quote_obj.quote_text}\n\n--{quote_obj.author.name}"
