import logging
import json
from datetime import datetime

from .. import gemini_service, jobs, questions_storage, storage
from . import audio_analysis, scoring, text_analysis, video_analysis

logger = logging.getLogger(__name__)

# Temporary mock transcript until Whisper is integrated.
# Simulates the user's response to the 3 questions.
MOCK_TRANSCRIPT = (
    "Today I feel more or less okay — some energy but not much, "
    "I slept six hours and it was hard to get up in the morning. "
    "The hardest part was a meeting at work that wore me out — lots of stressful topics. "
    "What helped most was a short lunchtime walk and a coffee with a colleague."
)


def _today_iso() -> str:
    return datetime.now().strftime("%Y-%m-%d")


def _summarize_today_answers(date: str, transcript: str) -> None:
    """If today's questions are stored, call Gemini and fill in the narrative day summary."""
    qset = questions_storage.get_by_date(date)
    if qset is None:
        return
    try:
        analysis = gemini_service.summarize_day(qset.questions, transcript)
    except Exception:  # noqa: BLE001
        logger.exception("[pipeline] summarize_day failed")
        return

    summary_text = ""
    negative = None
    complexity = None
    try:
        parsed = json.loads(analysis)
        summary_text = str(parsed.get("summary", "")).strip()

        n_raw = parsed.get("N")
        c_raw = parsed.get("C")
        negative = max(0.0, min(1.0, float(n_raw))) if n_raw is not None else None
        complexity = max(0.0, min(1.0, float(c_raw))) if c_raw is not None else None
    except Exception:  # noqa: BLE001
        logger.warning("[pipeline] summarize_day: expected JSON payload, got: %r", analysis)
        summary_text = str(analysis).strip()

    qset.answer_summary = summary_text or "no day description"
    qset.answer_negative_sentiment = negative
    qset.answer_cognitive_complexity = complexity
    questions_storage.upsert(qset)


def run_pipeline(video_path: str, job_id: str) -> None:
    """
    Orchestrates analysis of one recording.

    Steps:
      1. Update job to "processing".
      2. TODO: ffmpeg extract audio + frames @ 5 FPS (not implemented).
      3. Run mock video / audio / text analysis.
      4. Aggregate raw signals -> ScoreRecord.
      5. Save to scores.json.
      6. Mark job as "done" with the result.
    """
    try:
        jobs.update_job(job_id, "processing")

        # TODO: ffmpeg extract audio + frames
        #   audio_path = ffmpeg_extract_audio(video_path)
        #   frames_dir = ffmpeg_extract_frames(video_path, fps=5)
        audio_path = None
        frames_dir = None
        transcript = MOCK_TRANSCRIPT

        video_raw = video_analysis.analyze_video(frames_dir)
        audio_raw = audio_analysis.analyze_audio(audio_path)
        text_raw = text_analysis.analyze_text(transcript)

        raw_features = {**video_raw, **audio_raw, **text_raw}
        date = _today_iso()
        record = scoring.aggregate(raw_features, date=date)

        storage.append_record(record)
        _summarize_today_answers(date, transcript)
        jobs.update_job(job_id, "done", result=record)
    except Exception as exc:  # noqa: BLE001
        jobs.update_job(job_id, "error", error=str(exc))
