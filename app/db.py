"""
SQLAlchemy engine/session setup for the structured data store (Approach
Note section 4.2 "Flowchart tables in PostgreSQL").
"""

import os

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker


class Base(DeclarativeBase):
    pass


def get_engine():
    database_url = os.environ.get("DATABASE_URL")
    if not database_url:
        raise RuntimeError("DATABASE_URL is not configured")
    return create_engine(database_url)


_engine = None
_SessionLocal = None


def _init():
    global _engine, _SessionLocal
    if _engine is None:
        _engine = get_engine()
        _SessionLocal = sessionmaker(bind=_engine, expire_on_commit=False)
    return _engine, _SessionLocal


def get_session() -> Session:
    _, SessionLocal = _init()
    return SessionLocal()


def create_all():
    engine, _ = _init()
    Base.metadata.create_all(engine)
