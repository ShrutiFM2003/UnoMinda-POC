from fastapi import APIRouter

from app.controllers import jobs_controller

router = APIRouter(prefix="/api/jobs", tags=["jobs"])


@router.get("/{job_id}")
def job_status(job_id: int) -> dict:
    return jobs_controller.job_status(job_id)
