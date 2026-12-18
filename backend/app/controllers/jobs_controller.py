"""Request handling for ingestion-job polling — called by routes/jobs.py."""

from fastapi import HTTPException

from app.models import db_models as m
from app.db import get_session


def _job_result(version: m.DocumentVersion) -> dict:
    return {
        "document": {"code": version.document.code, "title": version.document.title},
        "revision": version.revision_number,
        "document_version_id": version.id,
        "step_count": len(version.workflow.steps) if version.workflow else 0,
        "transition_count": len(version.workflow.transitions) if version.workflow else 0,
        "chunk_count": len(version.chunks),
    }


def job_status(job_id: int) -> dict:
    session = get_session()
    try:
        job = session.get(m.IngestionJob, job_id)
        if job is None:
            raise HTTPException(404, "Job not found")

        result = None
        if job.status == "completed" and job.document_version_id is not None:
            version = session.get(m.DocumentVersion, job.document_version_id)
            if version is not None:
                result = _job_result(version)

        return {
            "id": job.id,
            "filename": job.filename,
            "status": job.status,
            "error": job.error_message,
            "result": result,
        }
    finally:
        session.close()
