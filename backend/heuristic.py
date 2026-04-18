import json
import numpy as np
import matplotlib.pyplot as plt

# --- Load your JSON ---
with open("hacknarok_220730.json", "r") as f:
    data = json.load(f)["session"]

# --- Collect signals ---
valence = []
arousal = []
emotions = []
ear_values = []
speech_rates = []

for entry in data:
    if entry["modality"] == "audio":
        valence.append(entry.get("valence", 0))
        arousal.append(entry.get("arousal", 0))
        speech_rates.append(entry.get("speech_rate_wpm", 0))
    elif entry["modality"] == "vision":
        emotions.append(entry.get("emotion", "neutral"))
        ear_values.append(entry.get("ear", 0))

# --- Heuristic computations ---
def safe_mean(x):
    return np.mean(x) if len(x) > 0 else 0

valence_mean = safe_mean(valence)
arousal_mean = safe_mean(arousal)
speech_mean = safe_mean(speech_rates)
ear_mean = safe_mean(ear_values)

# Emotion distribution
emotion_counts = {
    "happy": emotions.count("happy"),
    "neutral": emotions.count("neutral"),
    "anger": emotions.count("anger"),
}

total_emotions = sum(emotion_counts.values()) + 1e-6

# --- Traits (0–1 scale heuristics) ---
traits = {
    "Positivity": valence_mean,
    "Energy": arousal_mean,
    "Engagement": min(speech_mean / 150, 1),  # normalize speech rate
    "Focus": min(ear_mean / 0.4, 1),          # higher EAR ≈ alertness
    "Emotional Stability": 1 - (emotion_counts["anger"] / total_emotions),
    "Expressiveness": emotion_counts["happy"] / total_emotions
}

# Normalize to 0–1
traits = {k: max(0, min(v, 1)) for k, v in traits.items()}

# --- Radar plot ---
labels = list(traits.keys())
values = list(traits.values())

# Close the loop
values += values[:1]
angles = np.linspace(0, 2 * np.pi, len(labels), endpoint=False).tolist()
angles += angles[:1]

# Plot
plt.figure(figsize=(6, 6))
ax = plt.subplot(111, polar=True)

ax.plot(angles, values)
ax.fill(angles, values, alpha=0.25)

ax.set_xticks(angles[:-1])
ax.set_xticklabels(labels)

ax.set_yticks([0.2, 0.4, 0.6, 0.8, 1.0])
ax.set_ylim(0, 1)

plt.title("Psychological Traits (Heuristic Estimate)")
plt.show()