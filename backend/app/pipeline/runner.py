import logging
from datetime import datetime

from .. import gemini_service, jobs, questions_storage, storage
from . import audio_analysis, scoring, text_analysis, video_analysis

logger = logging.getLogger(__name__)

# Tymczasowy mock transkryptu do czasu integracji Whisper.
# Symuluje wypowiedz uzytkownika odpowiadajacego na 3 pytania.
MOCK_TRANSCRIPT = (
    "Dzisiaj czuje sie w miare ok, mam troche energii ale nie za duzo, "
    "spalem 6 godzin i rano bylo mi ciezko wstac. "
    "Najtrudniejsze bylo spotkanie w pracy ktore mnie wykonczylo - duzo stresujacych tematow. "
    "Najbardziej pomoglo mi krotkie wyjscie na spacer w porze obiadowej i kawa z kolega."
)


def _today_iso() -> str:
    return datetime.now().strftime("%Y-%m-%d")


def _summarize_today_answers(date: str, transcript: str) -> None:
    """Jesli sa zapisane dzisiejsze pytania, wywolaj Gemini i uzupelnij opisowe streszczenie dnia."""
    qset = questions_storage.get_by_date(date)
    if qset is None:
        return
    try:
        summary = gemini_service.summarize_day(qset.questions, transcript)
    except Exception:  # noqa: BLE001
        logger.exception("[pipeline] summarize_day failed")
        return
    qset.answer_summary = summary
    questions_storage.upsert(qset)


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
