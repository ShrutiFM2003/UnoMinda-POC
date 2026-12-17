"""
SQLAlchemy engine/session setup for the structured data store (Approach
Note section 4.2 "Flowchart tables in PostgreSQL").
"""

import os

from sqlalchemy import create_engine, text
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
    # `create_all` never alters an existing table, so columns added to a
    # model after its table already exists (e.g. document_chunks.embedding)
    # need an explicit, idempotent ALTER here — there's no migration tool
    # (Alembic) in this project yet.
    with engine.begin() as conn:
        conn.execute(
            text("ALTER TABLE document_chunks ADD COLUMN IF NOT EXISTS embedding JSON")
        )
        conn.execute(
            text("ALTER TABLE document_versions ADD COLUMN IF NOT EXISTS summary VARCHAR")
        )
        conn.execute(
            text(
                "ALTER TABLE document_versions ADD COLUMN IF NOT EXISTS "
                "key_points JSON DEFAULT '[]'::json"
            )
        )
        # Several columns were originally given a short VARCHAR(N) cap as a
        # guess at "this is normally a short code" — real documents regularly
        # write a full sentence into fields like control_reference or
        # responsibility, and a value a few characters over the cap fails
        # the whole ingestion (confirmed live: risks.control_reference at
        # VARCHAR(100) rejected a 119-char value). Widen every column here
        # that holds free-text copied from a table cell, not a true short
        # code/enum, to unbounded VARCHAR.
        for table, column in [
            ("document_versions", "process_owner"),
            ("workflow_steps", "responsibility"),
            ("workflow_transitions", "condition"),
            ("document_references", "retention_period"),
            ("document_references", "responsibility"),
            ("document_references", "indexing_method"),
            ("risks", "control_reference"),
            ("opportunities", "control_reference"),
        ]:
            conn.execute(text(f"ALTER TABLE {table} ALTER COLUMN {column} TYPE VARCHAR"))
        # Same situation for a constraint: create_all only applies a new
        # model's FK options (e.g. ondelete="SET NULL" on
        # IngestionJob.document_version_id) to a table it creates fresh —
        # an existing ingestion_jobs table keeps whatever constraint it was
        # first created with. Drop-and-recreate is idempotent and cheap
        # (ingestion_jobs is small), unlike document_chunks above.
        conn.execute(
            text(
                "ALTER TABLE ingestion_jobs "
                "DROP CONSTRAINT IF EXISTS ingestion_jobs_document_version_id_fkey"
            )
        )
        conn.execute(
            text(
                "ALTER TABLE ingestion_jobs ADD CONSTRAINT "
                "ingestion_jobs_document_version_id_fkey "
                "FOREIGN KEY (document_version_id) REFERENCES document_versions(id) "
                "ON DELETE SET NULL"
            )
        )
