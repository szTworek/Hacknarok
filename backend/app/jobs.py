from typing import Optional

from .models import JobStatus, ScoreRecord

JOBS: dict[str, JobStatus] = {}


def create_job(job_id: str) -> JobStatus:
    job = JobStatus(job_id=job_id, status="processing")
    JOBS[job_id] = job
    return job


def update_job(
    job_id: str,
    status: str,
    result: Optional[ScoreRecord] = None,
    error: Optional[str] = None,
) -> None:
    if job_id not in JOBS:
        JOBS[job_id] = JobStatus(job_id=job_id, status=status)  # type: ignore[arg-type]
    job = JOBS[job_id]
    job.status = status  # type: ignore[assignment]
    if result is not None:
        job.result = result
    if error is not None:
        job.error = error


def get_job(job_id: str) -> Optional[JobStatus]:
    return JOBS.get(job_id)
