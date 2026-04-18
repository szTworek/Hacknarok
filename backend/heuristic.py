import json
import numpy as np
import matplotlib.pyplot as plt
from datetime import datetime

# =========================
# LOAD DATA
# =========================
with open("hacknarok_221745.json", "r") as f:
    data = json.load(f)["session"]

# =========================
# COLLECT SIGNALS
# =========================
valence, arousal, speech_rates = [], [], []
emotions, ear_values = [], []
blink_count_total = 0
blink_durations = []
timestamps = []

for entry in data:
    ts = datetime.fromisoformat(entry["timestamp"].replace("Z", "+00:00"))
    timestamps.append(ts)

    if entry["modality"] == "audio":
        valence.append(entry.get("valence", 0))
        arousal.append(entry.get("arousal", 0))
        speech_rates.append(entry.get("speech_rate_wpm", 0))

    elif entry["modality"] == "vision":
        emotions.append(entry.get("emotion", "neutral"))
        ear_values.append(entry.get("ear", 0))

        blink_count_total += entry.get("blink_count", 0)

        if entry.get("last_blink_duration", 0) > 0:
            blink_durations.append(entry["last_blink_duration"])

# =========================
# HELPERS
# =========================
def safe_mean(x):
    return np.mean(x) if len(x) > 0 else 0

# =========================
# TIME
# =========================
duration_seconds = (max(timestamps) - min(timestamps)).total_seconds() + 1e-6

# =========================
# BASIC STATS
# =========================
valence_mean = safe_mean(valence)
arousal_mean = safe_mean(arousal)
speech_mean = safe_mean(speech_rates)
ear_mean = safe_mean(ear_values)
ear_std = np.std(ear_values) if len(ear_values) > 0 else 0

# =========================
# EMOTIONS (8-class model)
# =========================
emotion_labels = [
    "anger",
    "contempt",
    "disgust",
    "fear",
    "happy",
    "neutral",
    "sad",
    "surprise"
]

emotion_counts = {e: emotions.count(e) for e in emotion_labels}
total_emotions = sum(emotion_counts.values()) + 1e-6

# =========================
# BLINK METRICS
# =========================
blink_rate_per_min = (blink_count_total / duration_seconds) * 60
avg_blink_duration = safe_mean(blink_durations)

# =========================
# ROBUST BLINK MODEL
# =========================
def blink_focus_factor(blink_rate):
    optimal = 15
    sigma = 10
    return np.exp(-((blink_rate - optimal) ** 2) / (2 * sigma ** 2))

blink_factor = blink_focus_factor(blink_rate_per_min)

# short session handling
if duration_seconds < 10:
    blink_weight = 0.2
else:
    blink_weight = 0.7

# =========================
# COMPONENTS
# =========================
ear_component = np.clip(ear_mean / 0.4, 0, 1)

# stability (low variance = good)
stability = 1 - np.clip(ear_std / 0.05, 0, 1)

# =========================
# FOCUS
# =========================
focus_score = (
    (1 - blink_weight) * ear_component +
    blink_weight * (ear_component * blink_factor)
)

focus_score *= (0.7 + 0.3 * stability)
focus_score = np.clip(focus_score, 0, 1)

# =========================
# FATIGUE
# =========================
fatigue_score = np.clip(
    (1 - blink_factor) * 0.7 +
    avg_blink_duration * 2,
    0,
    1
)

# =========================
# OTHER TRAITS
# =========================
traits = {
    "Positivity": valence_mean,
    "Energy": arousal_mean,
    "Engagement": min(speech_mean / 150, 1),
    "Focus": focus_score,

    # improved emotional stability (negative emotions aggregated)
    "Emotional Stability": 1 - (
        (emotion_counts["anger"] +
         emotion_counts["fear"] +
         emotion_counts["disgust"] +
         emotion_counts["sad"]) / total_emotions
    ),

    # improved expressiveness
    "Expressiveness": (
        emotion_counts["happy"] +
        emotion_counts["surprise"]
    ) / total_emotions,

    "Fatigue": fatigue_score
}

traits = {k: float(np.clip(v, 0, 1)) for k, v in traits.items()}

# =========================
# RADAR PLOT
# =========================
labels = list(traits.keys())
values = list(traits.values())

values += values[:1]
angles = np.linspace(0, 2 * np.pi, len(labels), endpoint=False).tolist()
angles += angles[:1]

plt.figure(figsize=(7, 7))
ax = plt.subplot(111, polar=True)

ax.plot(angles, values)
ax.fill(angles, values, alpha=0.25)

ax.set_xticks(angles[:-1])
ax.set_xticklabels(labels)

ax.set_ylim(0, 1)
plt.title("Psychological Traits (Robust Model)")
plt.show()

# =========================
# DEBUG OUTPUT
# =========================
print("\n=== DEBUG ===")
print(f"Duration: {duration_seconds:.2f}s")
print(f"Blink count: {blink_count_total}")
print(f"Blink rate/min: {blink_rate_per_min:.2f}")
print(f"Blink factor: {blink_factor:.3f}")
print(f"EAR mean: {ear_mean:.3f}")
print(f"EAR std: {ear_std:.4f}")
print(f"Stability: {stability:.3f}")
print(f"Focus: {focus_score:.3f}")
print(f"Fatigue: {fatigue_score:.3f}")