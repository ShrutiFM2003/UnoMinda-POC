"""
Bounded, in-process background processing for document ingestion.

Extraction is a slow, synchronous vision-LLM call over every PDF page — it
must not run on the request thread (that would block the server for the
whole call) and must not run unbounded (Azure OpenAI rate limits/cost). A
small thread pool bounds how many extractions run at once; each job gets
its own DB session since sessions aren't thread-safe to share.

The Azure client has a request timeout (app.llm_config) so a hung call
eventually surfaces as a failure instead of occupying a pool slot forever
— confirmed live: a reprocess call once hung past 10 minutes with no
error, which is exactly what that timeout now bounds.

Known limitation: jobs don't survive a process restart — one still
"processing" when the server restarts is simply lost (its status never
updates again). Acceptable at this POC's scale; a real queue (Celery/RQ +
Redis, surviving restarts with persistence/retries) would be the fix if
that ever matters.
"""

from __future__ import annotations

import logging
import traceback
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

from app.models import db_models as m
from app.services.catalog_service import write_catalog
from app.db import get_session
from app.services.extraction_service import extract_sop
from app.services.indexer_service import index_document_version
from app.services.loader_service import load_extraction

logger = logging.getLogger(__name__)

MAX_CONCURRENT_EXTRACTIONS = 3

_executor = ThreadPoolExecutor(
    max_workers=MAX_CONCURRENT_EXTRACTIONS, thread_name_prefix="ingest"
)


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


def _short_error_message(e: Exception, max_len: int = 300) -> str:
    """A short, user-safe one-liner for `IngestionJob.error_message` — never
    the raw SQLAlchemy/driver dump (full SQL text, every bound parameter,
    nested "Original exception was" wrapping), which can run to thousands of
    characters and exposes internals the UI has no business showing. The
    full detail still goes to the server log via logger.exception."""
    orig = getattr(e, "orig", None)  # the underlying DBAPI error, if any — much shorter than str(e)
    text = str(orig) if orig is not None else str(e)
    text = " ".join(text.split())  # collapse newlines/whitespace into one line
    if len(text) > max_len:
        text = text[: max_len - 1].rstrip() + "…"
    return text


def _mark_failed(job_id: int, message: str) -> None:
    """Best-effort: used both for a pipeline failure and for anything that
    escapes the pipeline entirely (DB hiccup, programming error) — a fresh
    session, since whatever session was in use when things went wrong may
    itself be the thing that's broken."""
    session = get_session()
    try:
        job = session.get(m.IngestionJob, job_id)
        if job is not None:
            job.status = "failed"
            job.error_message = message
            job.finished_at = _utcnow()
            session.commit()
    except Exception:
        logger.exception("Also failed to record job %s as failed", job_id)
    finally:
        session.close()


def _run_job(job_id: int, pdf_path: Path) -> None:
    """Every exception must end with the job marked "failed" — a fire-and-
    forget ThreadPoolExecutor task (see `submit_ingestion_job`) silently
    swallows anything that escapes here, which would otherwise leave the
    job stuck "processing" forever with no visible error and permanently
    occupy one of the pool's few concurrency slots."""
    try:
        session = get_session()
        try:
            job = session.get(m.IngestionJob, job_id)
            if job is None:
                return
            job.status = "processing"
            session.commit()

            try:
                extraction = extract_sop(pdf_path)
                result = load_extraction(session, extraction)
                index_document_version(
                    session, result.version, extraction, result.removed_chunk_ids
                )
            except Exception as e:
                # A failed flush/commit leaves the session unusable until
                # rolled back — without this, the commit() below raises its
                # own wrapping error ("transaction has been rolled back due
                # to a previous exception..."), which then buries the real,
                # short cause inside a second, much longer exception instead
                # of recording it.
                session.rollback()
                job.status = "failed"
                job.error_message = _short_error_message(e)
                job.finished_at = _utcnow()
                session.commit()
                logger.exception("Ingestion job %s failed", job_id)
                return

            job.status = "completed"
            job.document_version_id = result.version.id
            job.finished_at = _utcnow()
            session.commit()

            try:
                write_catalog(session)
            except Exception:
                # Best-effort: the catalog file/prompt block is an
                # orientation aid, not load-bearing — a write failure here
                # must not undo an otherwise-successful ingestion.
                logger.exception("Failed to regenerate document catalog after job %s", job_id)
        finally:
            session.close()
    except Exception as e:
        logger.error(
            "Ingestion job %s: unhandled error outside the pipeline itself:\n%s",
            job_id,
            traceback.format_exc(),
        )
        _mark_failed(job_id, f"Unhandled worker error: {_short_error_message(e)}")


def submit_ingestion_job(job_id: int, pdf_path: Path) -> None:
    """Fire-and-forget: runs on the bounded thread pool above, never on the
    caller's (request) thread."""
    _executor.submit(_run_job, job_id, pdf_path)
