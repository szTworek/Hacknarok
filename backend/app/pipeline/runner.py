from datetime import datetime

from .. import jobs, storage
from . import audio_analysis, scoring, text_analysis, video_analysis


def _today_iso() -> str:
    return datetime.now().strftime("%Y-%m-%d")


def run_pipeline(video_path: str, job_id: str) -> None:
    """
    Orkiestracja analizy 1 nagrania.

    Kroki:
      1. Update jobu na "processing".
      2. TODO: ffmpeg extract audio + frames @ 5 FPS (nie zaimplementowane).
      3. Uruchom mock analizy wideo / audio / tekstu.
      4. Zagreguj surowe sygnaly -> ScoreRecord.
      5. Zapisz do scores.json.
      6. Oznacz job jako "done" z wynikiem.
    """
    try:
        jobs.update_job(job_id, "processing")

        # TODO: ffmpeg extract audio + frames
        #   audio_path = ffmpeg_extract_audio(video_path)
        #   frames_dir = ffmpeg_extract_frames(video_path, fps=5)
        audio_path = None
        frames_dir = None
        transcript = None

        video_raw = video_analysis.analyze_video(frames_dir)
        audio_raw = audio_analysis.analyze_audio(audio_path)
        text_raw = text_analysis.analyze_text(transcript)

        raw_features = {**video_raw, **audio_raw, **text_raw}
        record = scoring.aggregate(raw_features, date=_today_iso())

        storage.append_record(record)
        jobs.update_job(job_id, "done", result=record)
    except Exception as exc:  # noqa: BLE001
        jobs.update_job(job_id, "error", error=str(exc))
