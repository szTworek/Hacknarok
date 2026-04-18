"""
Data models for psychophysical analysis system.

These Pydantic models define the structure of analysis results and raw features
extracted from video/audio/text modalities.
"""

from pydantic import BaseModel, Field


class RawFeatures(BaseModel):
    """Raw signals extracted from all modalities."""
    
    # Video modality
    perclos: float = Field(..., description="Percentage of eye closure (0-1)")
    blink_rate: float = Field(..., description="Blinks per minute")
    emotion_distribution: dict[str, float] = Field(
        ..., 
        description="Distribution of emotions: neutral, sad, fear, anger, happy"
    )
    
    # Audio modality
    jitter: float = Field(..., description="Voice jitter (pitch perturbation)")
    shimmer: float = Field(..., description="Voice shimmer (amplitude perturbation)")
    f0_variance: float = Field(..., description="Fundamental frequency variance")
    speech_rate_wpm: float = Field(..., description="Speech rate in words per minute")
    arousal: float = Field(..., description="Vocal arousal level (0-1)")
    valence: float = Field(..., description="Vocal valence/pleasantness (-1 to 1)")
    
    # Text modality
    pause_ratio: float = Field(..., description="Ratio of pause time to speech time")
    filler_count: int = Field(..., description="Count of filler words (um, uh, etc)")
    stress_markers: float = Field(..., description="Linguistic stress markers score (0-1)")
    sentiment: float = Field(..., description="Text sentiment score (-1 to 1)")


class ScoreRecord(BaseModel):
    """Complete analysis record for a single day."""
    
    date: str = Field(..., description="Date in YYYY-MM-DD format")
    daily_score: int = Field(..., ge=0, le=100, description="Overall daily score (0-100)")
    
    # Sub-scores
    fatigue: int = Field(..., ge=0, le=100, description="Fatigue level (0-100)")
    stress: int = Field(..., ge=0, le=100, description="Stress level (0-100)")
    cognitive_load: int = Field(..., ge=0, le=100, description="Cognitive load (0-100)")
    apathy: int = Field(..., ge=0, le=100, description="Apathy level (0-100)")
    
    # Raw features from pipeline
    raw_features: RawFeatures


class TimelineResponse(BaseModel):
    """Response model for timeline endpoint."""
    records: list[ScoreRecord]


class AnalyzeResponse(BaseModel):
    """Response model for analyze endpoint."""
    job_id: str
    status: str = "processing"


class JobStatusResponse(BaseModel):
    """Response model for job status endpoint."""
    job_id: str
    status: str  # "processing" | "done" | "error"
    result: ScoreRecord | None = None
    error: str | None = None

 
