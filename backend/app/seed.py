"""
Seed dataset: generuje 45 dni historii do ./data/scores.json.

Uruchom PRZED pierwszym startem backendu:
    python -m app.seed

Wzorzec daily_score:
    - baseline 72
    - poniedzialki: -8..-15
    - weekendy: +5..+10
    - szum gaussowski sigma=6
    - co ~10 dni "zly dzien" (-20..-25)
raw_features generowane heurystycznie odwrotnie do scoringu zeby byly spojne.
"""

import random
from datetime import date, timedelta

from . import storage
from .models import RawFeatures, ScoreRecord

NUM_DAYS = 45
BASELINE = 72


def _gen_raw_features_for_score(target_score: int) -> RawFeatures:
    """
    Heurystyka: gorszy score -> gorsze metryki.
    stress_level w 0..1 (im wyzej tym gorzej).
    """
    stress_level = max(0.0, min(1.0, (100 - target_score) / 100))

    def _pick(lo: float, hi: float, direction: str = "worse_up") -> float:
        mid = lo + (hi - lo) * (stress_level if direction == "worse_up" else 1 - stress_level)
        jitter = random.gauss(0, (hi - lo) * 0.1)
        return max(lo, min(hi, mid + jitter))

    neutral = 0.25 + 0.35 * stress_level + random.uniform(-0.05, 0.05)
    neutral = max(0.1, min(0.8, neutral))
    happy = max(0.05, (1 - stress_level) * 0.4 + random.uniform(-0.05, 0.05))
    remaining = max(0.0, 1 - neutral - happy)
    sad = remaining * random.uniform(0.25, 0.5)
    fear = remaining * random.uniform(0.15, 0.35)
    anger = max(0.0, remaining - sad - fear)
    total = neutral + happy + sad + fear + anger
    emotion_distribution = {
        "neutral": round(neutral / total, 3),
        "happy": round(happy / total, 3),
        "sad": round(sad / total, 3),
        "fear": round(fear / total, 3),
        "anger": round(anger / total, 3),
    }

    return RawFeatures(
        perclos=round(_pick(0.12, 0.45), 3),
        blink_rate=round(_pick(6, 18, "worse_down"), 1),
        emotion_distribution=emotion_distribution,
        jitter=round(_pick(0.005, 0.04), 4),
        shimmer=round(_pick(0.02, 0.08), 4),
        f0_variance=round(_pick(10, 80, "worse_down"), 2),
        speech_rate_wpm=round(_pick(90, 180, "worse_down"), 1),
        arousal=round(_pick(0.2, 0.9), 3),
        valence=round(_pick(0.1, 0.8, "worse_down"), 3),
        pause_ratio=round(_pick(0.05, 0.35), 3),
        filler_count=int(_pick(0, 25)),
        stress_markers=round(_pick(0.0, 0.6), 3),
        sentiment=round(_pick(-0.9, 0.9, "worse_down"), 3),
    )


def _target_score(day: date, idx: int) -> int:
    score = BASELINE
    if day.weekday() == 0:  # poniedzialek
        score -= random.randint(8, 15)
    elif day.weekday() >= 5:  # sobota / niedziela
        score += random.randint(5, 10)
    score += int(random.gauss(0, 6))
    if idx > 0 and idx % 10 == 0:
        score -= random.randint(20, 25)
    return max(15, min(95, score))


def _derive_subscores(target: int) -> dict[str, int]:
    """Rozklada (100 - target) na 4 sub-score z szumem."""
    deficit = 100 - target
    base = [0.3, 0.3, 0.2, 0.2]
    noise = [random.gauss(0, 8) for _ in range(4)]
    values = [
        max(0, min(100, int(round(deficit * 100 / sum(base) * b / 100 + n))))
        for b, n in zip(base, noise)
    ]
    return {
        "fatigue": values[0],
        "stress": values[1],
        "cognitive_load": values[2],
        "apathy": values[3],
    }


def generate() -> list[ScoreRecord]:
    random.seed(42)
    records: list[ScoreRecord] = []
    today = date.today()
    for i in range(NUM_DAYS):
        day = today - timedelta(days=(NUM_DAYS - 1 - i))
        target = _target_score(day, i)
        subs = _derive_subscores(target)
        rf = _gen_raw_features_for_score(target)
        records.append(
            ScoreRecord(
                date=day.isoformat(),
                daily_score=target,
                fatigue=subs["fatigue"],
                stress=subs["stress"],
                cognitive_load=subs["cognitive_load"],
                apathy=subs["apathy"],
                raw_features=rf,
            )
        )
    return records


def main() -> None:
    records = generate()
    storage.save_records(records)
    print(f"[seed] wrote {len(records)} records to {storage.DATA_FILE}")
    print(f"[seed] date range: {records[0].date} .. {records[-1].date}")


if __name__ == "__main__":
    main()
