import json
import threading
from pathlib import Path
from typing import Optional

from .models import ScoreRecord

DATA_FILE = Path("./data/scores.json")
_LOCK = threading.Lock()


def _ensure_dir() -> None:
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)


def load_records() -> list[ScoreRecord]:
    if not DATA_FILE.exists():
        return []
    with DATA_FILE.open("r", encoding="utf-8") as f:
        raw = json.load(f)
    return [ScoreRecord.model_validate(r) for r in raw]


def save_records(records: list[ScoreRecord]) -> None:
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


def append_record(record: ScoreRecord) -> None:
    with _LOCK:
        existing = load_records()
        existing = [r for r in existing if r.date != record.date]
        existing.append(record)
        existing.sort(key=lambda r: r.date)
    save_records(existing)


def get_by_date(date: str) -> Optional[ScoreRecord]:
    for r in load_records():
        if r.date == date:
            return r
    return None
