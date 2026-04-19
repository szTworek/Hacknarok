import json
import logging
import json
import shutil
import sys
from datetime import datetime
from pathlib import Path
from typing import Optional

from .. import gemini_service, jobs, questions_storage, storage
from . import (
    audio_analysis,
    ffmpeg_utils,
    scoring,
    text_analysis,
    traits as traits_mod,
    video_analysis,
)

logger = logging.getLogger(__name__)


def _today_iso() -> str:
    return datetime.now().strftime("%Y-%m-%d")


def _summarize_today_answers(date: str, transcript: str) -> tuple[Optional[float], Optional[float]]:
    """Call Gemini on today's questions+transcript, persist summary+N/C, return (N, C).

    Returns (None, None) if no qset exists or Gemini fails — scoring falls back to 0.0.
    """
    qset = questions_storage.get_by_date(date)
    if qset is None:
        return None, None
    try:
        analysis = gemini_service.summarize_day(qset.questions, transcript)
    except Exception:  # noqa: BLE001
        logger.exception("[pipeline] summarize_day failed")
        return None, None

    summary_text = ""
    negative: Optional[float] = None
    complexity: Optional[float] = None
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
    return negative, complexity


def _transcribe(audio_path: str) -> dict:
    BACKEND_ROOT = Path(__file__).resolve().parent.parent.parent
    mp_path = str(BACKEND_ROOT / "model_poc")
    if mp_path not in sys.path:
        sys.path.insert(0, mp_path)
    import transcript_poc  # type: ignore

    return transcript_poc.transcribe_audio(audio_path)


def run_pipeline(video_path: str, job_id: str) -> None:
    """
    Real pipeline (replaces the mock stubs).

    Steps:
      1. Update job -> "processing".
      2. ffmpeg: extract audio (wav 16 kHz) + frames @ DEFAULT_FPS.
      3. Whisper: transcribe once (shared by text pipeline + Gemini summary).
      4. Run video / audio / text analysis sequentially.
      5. Aggregate raw features into a 4-subscore ScoreRecord (scoring.py).
      6. Run traits.compute_traits for the secondary 7-trait radar.
      7. Persist record, fill Gemini day summary, mark job "done".
    """
    audio_path: str | None = None
    frames_dir: str | None = None
    try:
        jobs.update_job(job_id, "processing")

        audio_path = ffmpeg_utils.extract_audio(video_path)
        frames_dir = ffmpeg_utils.extract_frames(video_path, fps=video_analysis.DEFAULT_FPS)

        whisper_out = _transcribe(audio_path)
        transcript = whisper_out.get("transcript", "") or ""
        timestamps = whisper_out.get("timestamps", []) or []
        logger.info("[pipeline] transcript chars=%d", len(transcript))

        video_raw = video_analysis.analyze_video(frames_dir, fps=video_analysis.DEFAULT_FPS)
        audio_raw = audio_analysis.analyze_audio(audio_path)
        text_raw = text_analysis.analyze_text(transcript, timestamps)
        print("transcript: ", transcript)
        date = _today_iso()

        # Gemini N/C before scoring — they feed directly into _stress and _cognitive_load.
        negative, complexity = _summarize_today_answers(date, transcript)

        raw_features = {
            k: v
            for k, v in {**video_raw, **audio_raw, **text_raw}.items()
            if not k.startswith("_")
        }
        raw_features["negative_sentiment"] = negative
        raw_features["cognitive_complexity"] = complexity

        record = scoring.aggregate(raw_features, date=date)

        try:
            record.traits = traits_mod.compute_traits(
                valence_series=audio_raw["_aux"]["valence_series"],
                arousal_series=audio_raw["_aux"]["arousal_series"],
                speech_rate_series=audio_raw["_aux"]["speech_rate_series"],
                ear_values=video_raw["_aux"]["ear_values"],
                blink_count=video_raw["_aux"]["blink_count"],
                blink_durations=video_raw["_aux"]["blink_durations"],
                duration_s=video_raw["_aux"]["duration_s"],
                emotion_counts_8=video_raw["_aux"]["emotion_counts_8"],
                emotion_distribution_8=video_raw["_aux"]["emotion_distribution_8"],
                mental_distribution=text_raw["_aux"]["mental_distribution"],
            )
        except Exception:
            logger.exception("[pipeline] traits.compute_traits failed; record.traits stays None")

        storage.append_record(record)
        jobs.update_job(job_id, "done", result=record)
    except Exception as exc:
        logger.exception("[pipeline] pipeline failed")
        jobs.update_job(job_id, "error", error=str(exc))
    finally:
        if frames_dir:
            shutil.rmtree(frames_dir, ignore_errors=True)
        if audio_path:
            try:
                Path(audio_path).unlink(missing_ok=True)
            except Exception:
                pass
