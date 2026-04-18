import logging
from contextlib import asynccontextmanager
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv
from fastapi import BackgroundTasks, FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware

load_dotenv()

from . import gemini_service, jobs, questions_storage, storage
from .models import (
    AnalyzeResponse,
    DailyQuestionSet,
    JobStatus,
    ScoreRecord,
    TimelineResponse,
)
from .pipeline import model_loader
from .pipeline.runner import run_pipeline

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
logger = logging.getLogger(__name__)

RECORDINGS_DIR = Path("./recordings")
RECORDINGS_DIR.mkdir(parents=True, exist_ok=True)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("lifespan: preloading ML models...")
    model_loader.preload_all()
    logger.info("lifespan: ready to serve")
    yield


app = FastAPI(title="Psychophysical State Analysis API", lifespan=lifespan)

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


def _build_history(before_date: str, days: int = 2) -> list[dict]:
    scores = {r.date: r for r in storage.load_records()}
    qsets = {r.date: r for r in questions_storage.load_all()}
    all_dates = sorted(
        {d for d in scores if d < before_date}
        | {d for d in qsets if d < before_date}
    )
    recent = all_dates[-days:]
    history: list[dict] = []
    for d in recent:
        s = scores.get(d)
        q = qsets.get(d)
        history.append(
            {
                "date": d,
                "daily_score": s.daily_score if s else None,
                "fatigue": s.fatigue if s else None,
                "stress": s.stress if s else None,
                "cognitive_load": s.cognitive_load if s else None,
                "apathy": s.apathy if s else None,
                "questions": q.questions if q else [],
                "answer_summary": q.answer_summary if q else None,
                "answer_negative_sentiment": q.answer_negative_sentiment if q else None,
                "answer_cognitive_complexity": q.answer_cognitive_complexity if q else None,
            }
        )
    return history


@app.get("/api/questions/today", response_model=DailyQuestionSet)
def questions_today() -> DailyQuestionSet:
    today = datetime.now().strftime("%Y-%m-%d")
    cached = questions_storage.get_by_date(today)
    if cached is not None:
        return cached

    history = _build_history(before_date=today, days=2)
    questions = gemini_service.generate_questions(history)
    qset = DailyQuestionSet(date=today, questions=questions)
    questions_storage.upsert(qset)
    return qset


@app.get("/api/questions/{date}", response_model=DailyQuestionSet)
def questions_by_date(date: str) -> DailyQuestionSet:
    qset = questions_storage.get_by_date(date)
    if qset is None:
        raise HTTPException(status_code=404, detail=f"no questions for {date}")
    return qset
