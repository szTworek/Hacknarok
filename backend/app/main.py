"""
FastAPI application - main entry point for the backend API.

Provides endpoints for video upload, analysis status, and timeline data.
"""

from datetime import datetime
from pathlib import Path
from fastapi import FastAPI, UploadFile, File, BackgroundTasks, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from app.models import (
    AnalyzeResponse,
    JobStatusResponse,
    TimelineResponse,
    ScoreRecord,
)
from app.jobs import job_tracker
from app.storage import load_records, get_record_by_date
from app.pipeline.runner import run_pipeline

# Initialize FastAPI app
app = FastAPI(
    title="Psychophysical Analysis API",
    description="API for analyzing psychophysical states from video recordings",
    version="1.0.0",
)

# Configure CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Ensure recordings directory exists
RECORDINGS_DIR = Path(__file__).parent.parent / "recordings"
RECORDINGS_DIR.mkdir(exist_ok=True)


@app.get("/")
def root():
    """Health check endpoint."""
    return {
        "status": "ok",
        "message": "Psychophysical Analysis API is running",
        "version": "1.0.0",
    }


@app.post("/api/analyze", response_model=AnalyzeResponse)
async def analyze_video(
    background_tasks: BackgroundTasks,
    video: UploadFile = File(...),
):
    """
    Upload a video for analysis.
    
    Accepts a video file (webm format), saves it locally, and starts
    background processing. Returns a job ID for status tracking.
    
    Args:
        video: Uploaded video file (multipart/form-data)
        
    Returns:
        AnalyzeResponse with job_id and status
    """
    # Generate job ID from timestamp
    job_id = datetime.now().strftime("%Y-%m-%dT%H-%M-%S")
    
    # Save uploaded file
    file_path = RECORDINGS_DIR / f"{job_id}.webm"
    
    try:
        contents = await video.read()
        with open(file_path, "wb") as f:
            f.write(contents)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to save video: {str(e)}")
    
    # Create job and start background processing
    job_tracker.create_job(job_id)
    background_tasks.add_task(run_pipeline, str(file_path), job_id)
    
    return AnalyzeResponse(job_id=job_id, status="processing")


@app.get("/api/status/{job_id}", response_model=JobStatusResponse)
def get_job_status(job_id: str):
    """
    Get the status of an analysis job.
    
    Poll this endpoint to check if analysis is complete.
    
    Args:
        job_id: Job identifier returned from /api/analyze
        
    Returns:
        JobStatusResponse with status and result (if done)
    """
    job = job_tracker.get_job(job_id)
    
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    
    return JobStatusResponse(
        job_id=job_id,
        status=job["status"],
        result=job["result"],
        error=job["error"],
    )


@app.get("/api/timeline", response_model=TimelineResponse)
def get_timeline():
    """
    Get all score records for timeline visualization.
    
    Returns the complete history of analysis results, sorted by date.
    
    Returns:
        TimelineResponse with list of all ScoreRecords
    """
    records = load_records()
    return TimelineResponse(records=records)


@app.get("/api/day/{date}", response_model=ScoreRecord)
def get_day_detail(date: str):
    """
    Get detailed analysis for a specific day.
    
    Returns the complete ScoreRecord including raw features for drill-down view.
    
    Args:
        date: Date in YYYY-MM-DD format
        
    Returns:
        ScoreRecord for the specified date
    """
    record = get_record_by_date(date)
    
    if not record:
        raise HTTPException(
            status_code=404,
            detail=f"No record found for date {date}",
        )
    
    return record


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

 
