from typing import Literal, Optional

from pydantic import BaseModel, Field


class RawFeatures(BaseModel):
    # Video
    perclos: float
    blink_rate: float
    ear_mean: float = 0.0
    blink_duration_mean: float = 0.0
    emotion_distribution: dict[str, float]  # 5-class (folded): neutral/sad/fear/anger/happy
    emotion_distribution_8: dict[str, float] = Field(default_factory=dict)  # anger/contempt/disgust/fear/happy/neutral/sad/surprise
    # Audio
    jitter: float
    shimmer: float
    f0_variance: float
    speech_rate_wpm: float
    arousal: float
    valence: float
    # Text
    pause_ratio: float
    filler_count: int
    # Gemini-derived (frontend cherry-pick 4fddc19) — consumed by scoring formulas
    negative_sentiment: Optional[float] = None  # N in [0,1]
    cognitive_complexity: Optional[float] = None  # C in [0,1]


class ScoreRecord(BaseModel):
    date: str = Field(..., description="ISO date YYYY-MM-DD")
    daily_score: int
    fatigue: int
    stress: int
    cognitive_load: int
    apathy: int
    raw_features: RawFeatures


class JobStatus(BaseModel):
    job_id: str
    status: Literal["processing", "done", "error"]
    result: Optional[ScoreRecord] = None
    error: Optional[str] = None


class AnalyzeResponse(BaseModel):
    job_id: str
    status: Literal["processing"]


class TimelineResponse(BaseModel):
    records: list[ScoreRecord]


class DailyQuestionSet(BaseModel):
    date: str = Field(..., description="ISO date YYYY-MM-DD")
    questions: list[str]  # zawsze 3
    answer_summary: Optional[str] = None  # opisowe streszczenie calego dnia
    answer_negative_sentiment: Optional[float] = None  # N in [0,1]
    answer_cognitive_complexity: Optional[float] = None  # C in [0,1]
