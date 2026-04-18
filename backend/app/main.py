from datetime import datetime
from pathlib import Path

from fastapi import BackgroundTasks, FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware

from . import jobs, storage
from .models import AnalyzeResponse, JobStatus, ScoreRecord, TimelineResponse
from .pipeline.runner import run_pipeline

RECORDINGS_DIR = Path("./recordings")
RECORDINGS_DIR.mkdir(parents=True, exist_ok=True)

app = FastAPI(title="Psychophysical State Analysis API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/api/analyze", response_model=AnalyzeResponse)
async def analyze(
    background_tasks: BackgroundTasks,
    video: UploadFile = File(...),
) -> AnalyzeResponse:
    job_id = datetime.now().strftime("%Y-%m-%dT%H-%M-%S")
    target = RECORDINGS_DIR / f"{job_id}.webm"

    data = await video.read()
    target.write_bytes(data)

    jobs.create_job(job_id)
    background_tasks.add_task(run_pipeline, str(target), job_id)

    return AnalyzeResponse(job_id=job_id, status="processing")


@app.get("/api/status/{job_id}", response_model=JobStatus)
def get_status(job_id: str) -> JobStatus:
    job = jobs.get_job(job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="job not found")
    return job


@app.get("/api/timeline", response_model=TimelineResponse)
def timeline() -> TimelineResponse:
    records = storage.load_records()
    records.sort(key=lambda r: r.date)
    return TimelineResponse(records=records)


@app.get("/api/day/{date}", response_model=ScoreRecord)
def get_day(date: str) -> ScoreRecord:
    record = storage.get_by_date(date)
    if record is None:
        raise HTTPException(status_code=404, detail=f"no record for {date}")
    return record
