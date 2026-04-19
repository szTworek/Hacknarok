"""
Seed dataset: generates 45 days of history into ./data/scores.json.

Run BEFORE the first backend start:
    python -m app.seed

daily_score pattern:
    - baseline 72
    - Mondays: -8..-15
    - weekends: +5..+10
    - Gaussian noise sigma=6
    - every ~10 days "bad day" (-20..-25)
raw_features are generated heuristically inverse to scoring so they stay consistent.
"""

import random
from datetime import date, timedelta

from . import questions_storage, storage
from .models import DailyQuestionSet, RawFeatures, ScoreRecord, Traits

NUM_DAYS = 45
BASELINE = 72

QUESTION_POOL = [
    "How would you rate your energy level from the morning?",
    "What drained you most today?",
    "Did you manage to take a break today?",
    "What helped you relax today?",
    "Which thoughts kept coming back to you today?",
    "What can you be grateful for today?",
    "What was your biggest challenge today?",
    "Did you feel focused at work today?",
    "How did you sleep last night?",
    "Did you talk to someone close today?",
    "What would help you feel better today?",
    "How did you care for your body today?",
    "What brought you joy today, even if small?",
    "Did you feel overwhelmed today?",
    "Which emotions dominated for you today?",
]

# Descriptive, narrative summaries of the whole day (2-3 sentences) parameterized
# by stress_level (0.0 = great day, 1.0 = very hard).
LOW_STRESS_SUMMARIES = [
    "The day flowed calmly — plenty of energy from the morning and a good mood. A short walk and a chat with someone close lifted him further.",
    "He felt rested after a good night, everything went smoothly. No major stress, focused and content with himself.",
    "A successful day full of small, light joys: coffee, music, errands handled. By evening, a sense of satisfaction and calm.",
    "Energy held through most of the day, supporting focus and motivation. He felt present and in touch with himself.",
    "Morning moved briskly, the day unfolded as planned. Grateful for a moment of ordinary, everyday pleasure.",
]

MID_STRESS_SUMMARIES = [
    "An average day with a few stressful moments but without overload. Energy fluctuated, noticeable fatigue by evening.",
    "Mixed feelings all day — hard in the morning, better later. He got tasks handled, though it took effort.",
    "Mediocre mood, mediocre sleep. A day neither especially good nor bad — just one to get through.",
    "A lot of input and tasks, hard to find a moment for himself. The end of the day felt lighter but with a sense of things left unsaid.",
    "Focus and distraction took turns, small irritations threaded through brief good moments. State within normal range.",
]

HIGH_STRESS_SUMMARIES = [
    "A heavy day — a lot of stress and trouble focusing. Total exhaustion in the evening and difficulty unwinding.",
    "Overwhelmed from the morning — tense meetings and the feeling that everything was too much. Lacking energy and drive.",
    "Poor sleep made everything sharper — irritation, apathy, negative thoughts returning all day. Hard to find anything positive.",
    "Survival mode: too many obligations, no time for himself. The evening passed in worrying and insomnia.",
    "An emotionally draining day, tension building from the morning. He felt he had no control over what was happening.",
]


def _pick_summary(stress_level: float, rng: random.Random) -> str:
    if stress_level < 0.35:
        pool = LOW_STRESS_SUMMARIES
    elif stress_level < 0.65:
        pool = MID_STRESS_SUMMARIES
    else:
        pool = HIGH_STRESS_SUMMARIES
    return rng.choice(pool)


def _gen_question_set(day: date, target_score: int) -> DailyQuestionSet:
    """3 questions + one descriptive day summary, deterministic per date."""
    rng = random.Random(day.toordinal())
    questions = rng.sample(QUESTION_POOL, 3)
    stress_level = max(0.0, min(1.0, (100 - target_score) / 100))
    return DailyQuestionSet(
        date=day.isoformat(),
        questions=questions,
        answer_summary=_pick_summary(stress_level, rng),
        answer_negative_sentiment=round(0.1 + 0.75 * stress_level + rng.uniform(-0.05, 0.05), 3),
        answer_cognitive_complexity=round(0.3 + 0.3 * rng.random(), 3),
    )


REPVGG_LABELS = ("anger", "contempt", "disgust", "fear", "happy", "neutral", "sad", "surprise")
MENTAL_LABELS = ("neutral", "depressed", "anxiety", "stressed", "suicidal")


def _gen_traits_for_score(target_score: int) -> Traits:
    """Heurystycznie generuje 7 cech ~ 0..1 odwrotnie do stress_level."""
    stress_level = max(0.0, min(1.0, (100 - target_score) / 100))
    good = 1.0 - stress_level

    def _pick(center: float, spread: float = 0.1) -> float:
        v = center + random.uniform(-spread, spread)
        return max(0.0, min(1.0, v))

    e8_raw = [random.random() for _ in REPVGG_LABELS]
    total_e = sum(e8_raw) or 1.0
    emotion_distribution_8 = {
        label: round(v / total_e, 3) for label, v in zip(REPVGG_LABELS, e8_raw)
    }

    m_raw = [random.random() for _ in MENTAL_LABELS]
    total_m = sum(m_raw) or 1.0
    mental_distribution = {
        label: round(v / total_m, 3) for label, v in zip(MENTAL_LABELS, m_raw)
    }

    return Traits(
        positivity=_pick(good * 0.8 + 0.1),
        energy=_pick(good * 0.7 + 0.15),
        engagement=_pick(good * 0.6 + 0.2),
        focus=_pick(good * 0.7 + 0.15),
        emotional_stability=_pick(good * 0.75 + 0.1),
        expressiveness=_pick(good * 0.5 + 0.2),
        fatigue=_pick(stress_level * 0.7 + 0.1),
        emotion_distribution_8=emotion_distribution_8,
        mental_distribution=mental_distribution,
    )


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

    # 8-class: split 5-class into RepVGG labels (happy->happy+surprise, fear->fear+disgust, neutral->neutral+contempt)
    happy_share = happy / total
    fear_share = fear / total
    neutral_share = neutral / total
    e8 = {
        "anger": round(anger / total, 3),
        "contempt": round(neutral_share * 0.15, 3),
        "disgust": round(fear_share * 0.35, 3),
        "fear": round(fear_share * 0.65, 3),
        "happy": round(happy_share * 0.7, 3),
        "neutral": round(neutral_share * 0.85, 3),
        "sad": round(sad / total, 3),
        "surprise": round(happy_share * 0.3, 3),
    }
    # renormalize
    e8_total = sum(e8.values()) or 1.0
    emotion_distribution_8 = {k: round(v / e8_total, 4) for k, v in e8.items()}

    return RawFeatures(
        perclos=round(_pick(0.12, 0.45), 3),
        blink_rate=round(_pick(6, 18, "worse_down"), 1),
        ear_mean=round(_pick(0.15, 0.35, "worse_down"), 3),
        blink_duration_mean=round(_pick(0.08, 0.35), 3),
        emotion_distribution=emotion_distribution,
        emotion_distribution_8=emotion_distribution_8,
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
        negative_sentiment=round(_pick(0.05, 0.85), 3),
        cognitive_complexity=round(_pick(0.15, 0.75), 3),
    )


def _target_score(day: date, idx: int) -> int:
    score = BASELINE
    if day.weekday() == 0:  # Monday
        score -= random.randint(8, 15)
    elif day.weekday() >= 5:  # Saturday / Sunday
        score += random.randint(5, 10)
    score += int(random.gauss(0, 6))
    if idx > 0 and idx % 10 == 0:
        score -= random.randint(20, 25)
    return max(15, min(95, score))


def _derive_subscores(target: int) -> dict[str, int]:
    """Distributes (100 - target) across 4 sub-scores with noise."""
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


def generate() -> tuple[list[ScoreRecord], list[DailyQuestionSet]]:
    random.seed(42)
    records: list[ScoreRecord] = []
    qsets: list[DailyQuestionSet] = []
    today = date.today()
    for i in range(NUM_DAYS):
        day = today - timedelta(days=(NUM_DAYS - 1 - i))
        target = _target_score(day, i)
        subs = _derive_subscores(target)
        rf = _gen_raw_features_for_score(target)
        traits = _gen_traits_for_score(target)
        records.append(
            ScoreRecord(
                date=day.isoformat(),
                daily_score=target,
                fatigue=subs["fatigue"],
                stress=subs["stress"],
                cognitive_load=subs["cognitive_load"],
                apathy=subs["apathy"],
                raw_features=rf,
                traits=traits,
            )
        )
        qsets.append(_gen_question_set(day, target))
    return records, qsets


def main() -> None:
    records, qsets = generate()
    storage.save_records(records)
    questions_storage.save_all(qsets)
    print(f"[seed] wrote {len(records)} records to {storage.DATA_FILE}")
    print(f"[seed] wrote {len(qsets)} question sets to {questions_storage.DATA_FILE}")
    print(f"[seed] date range: {records[0].date} .. {records[-1].date}")


if __name__ == "__main__":
    main()
