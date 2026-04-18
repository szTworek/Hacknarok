import json
import threading
from pathlib import Path
from typing import Optional

from .models import DailyQuestionSet

DATA_FILE = Path("./data/questions.json")
_LOCK = threading.Lock()


def _ensure_dir() -> None:
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)


def load_all() -> list[DailyQuestionSet]:
    if not DATA_FILE.exists():
        return []
    with DATA_FILE.open("r", encoding="utf-8") as f:
        raw = json.load(f)
    return [DailyQuestionSet.model_validate(r) for r in raw]


def save_all(records: list[DailyQuestionSet]) -> None:
    _ensure_dir()
    with _LOCK:
        tmp = DATA_FILE.with_suffix(".json.tmp")
        with tmp.open("w", encoding="utf-8") as f:
            json.dump(
                [r.model_dump() for r in records],
                f,
                indent=2,
                ensure_ascii=False,
            )
        tmp.replace(DATA_FILE)


def get_by_date(date: str) -> Optional[DailyQuestionSet]:
    for r in load_all():
        if r.date == date:
            return r
    return None


def upsert(qset: DailyQuestionSet) -> None:
    with _LOCK:
        existing = load_all()
        existing = [r for r in existing if r.date != qset.date]
        existing.append(qset)
        existing.sort(key=lambda r: r.date)
    save_all(existing)


def last_n_days(n: int, before_date: str) -> list[DailyQuestionSet]:
    """Zwraca do n ostatnich rekordow ze scisle mniejsza data niz before_date, posortowane rosnaco."""
    records = [r for r in load_all() if r.date < before_date]
    records.sort(key=lambda r: r.date)
    return records[-n:]
