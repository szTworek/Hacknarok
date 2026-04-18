import json
import numpy as np
import matplotlib.pyplot as plt
from datetime import datetime

"""
=========================
FEATURE DOCUMENTATION
=========================

VISUAL / EYE SIGNALS
--------------------
EAR (Eye Aspect Ratio)
- Measures eye openness (0 = closed, higher = open)
- ↓ EAR → fatigue, drowsiness, reduced attention
- Stability of EAR → attentional stability vs fatigue

blink_count / blink_rate (B)
- Number of blinks (converted to blinks per minute)
- ↑ blink rate → stress or fatigue
- Very low blink rate → hyper-focus or tension

last_blink_duration (D_blink)
- Duration of a single blink
- ↑ duration → fatigue / micro-sleep tendency

emotion (vision labels)
- Facial expression classification (e.g., neutral, happy, sad)
- Negative emotions → stress ↑
- Flat/neutral → apathy ↑

EAR std (ear_std)
- Variability of eye openness
- High variability → unstable attention
- Low variability → either stability or fatigue “lock-in”

AUDIO SIGNALS
-------------
valence (V)
- Emotional positivity (-1 to +1)
- Low valence → stress / apathy

arousal (A)
- Emotional activation level
- High arousal → stress / excitement
- Low arousal → fatigue / apathy

speech_rate_wpm (S)
- Speaking speed
- Low → fatigue / cognitive load
- High → stress or high engagement

jitter
- Frequency instability of voice (pitch variation)
- High → stress / physiological tension

shimmer
- Amplitude instability of voice
- High → stress / fatigue

f0_variance
- Pitch variability
- High → emotional instability or stress
- Low → monotone speech (fatigue/apathy)

TEXT FEATURES (MOCKED)
----------------------
N (Negative sentiment)
- Level of negativity in speech/text
- High → stress / frustration

C (Cognitive complexity)
- Linguistic complexity (syntax, vocabulary, sentence length)
- High → cognitive load

H (Hesitation rate)
- Frequency of pauses, fillers (“um”, “uh”)
- High → cognitive load / uncertainty

TEMPORAL FEATURES
------------------
blink_rate_per_min
- Normalized blink frequency
- High → fatigue/stress
- Low → focus

avg_blink_duration
- Average blink duration
- High → fatigue

duration_seconds
- Session length (used for normalization of signals)

=========================
PSYCHOLOGICAL TARGETS
=========================

Stress:
- ↑ arousal, ↑ negative sentiment, ↑ blink rate, ↑ jitter/shimmer

Fatigue:
- ↓ EAR, ↑ blink rate, ↑ blink duration, ↓ speech rate, ↓ arousal

Cognitive Load:
- ↑ hesitation, ↑ complexity, ↓ speech rate, ↑ pauses, ↑ negative sentiment

Apathy:
- ↓ arousal, flat valence, low emotional variance, low speech energy

Emotional Stability:
- inverse of variability in valence, arousal, and voice pitch
"""


# =========================
# LOAD DATA
# =========================
# Ensure the file 'hacknarok_221745.json' exists in your directory
try:
    with open("hacknarok_221745.json", "r") as f:
        data = json.load(f)["session"]
except FileNotFoundError:
    print("Error: hacknarok_221745.json not found. Please provide data.")
    data = []

# =========================
# COLLECT SIGNALS
# =========================
valence, arousal, speech_rates = [], [], []
ear_values, emotions = [], []
blink_count_total = 0
blink_durations = []
timestamps = []

# =========================
# MOCK TEXT FEATURES
# =========================
def mock_text_features():
    return {
        "N": 0.35,  # negative sentiment
        "C": 0.42   # complexity
    }

text_features = mock_text_features()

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

def safe_std(x):
    return np.std(x) if len(x) > 0 else 0

# =========================
# TIME & SIGNALS
# =========================
if timestamps:
    duration_seconds = (max(timestamps) - min(timestamps)).total_seconds() + 1e-6
else:
    duration_seconds = 1

valence_mean = safe_mean(valence)
arousal_mean = safe_mean(arousal)
speech_mean = safe_mean(speech_rates)
ear_mean = safe_mean(ear_values)
blink_rate_per_min = (blink_count_total / duration_seconds) * 60
avg_blink_duration = safe_mean(blink_durations)

# =========================
# SCORES (UPDATED MODEL)
# =========================

def stress_score(valence, arousal, jitter=0.2, shimmer=0.2, text=None):
    N = text["N"]
    return np.clip(
        0.25 * (1 - valence) +
        0.20 * (blink_rate_per_min / 60) +
        0.20 * N +
        0.20 * arousal +
        0.15 * (jitter + shimmer),
        0, 1
    )

def fatigue_score(ear, blink_rate, blink_dur, arousal):
    speech_norm = min(speech_mean / 150, 1)
    return np.clip(
        0.30 * (1 - ear) +
        0.20 * (blink_rate / 60) +
        0.20 * blink_dur +
        0.15 * (1 - speech_norm) +
        0.15 * (1 - arousal),
        0, 1
    )

def cognitive_load(text, speech_rate):
    """
    CognitiveLoad (Updated: Weights redistributed from Hesitation)
    w1*P + w2*(1-S) + w3*C + w4*N
    """
    N, C = text["N"], text["C"]
    pause_proxy = 0.2  # mock pause detection
    speech_norm = min(speech_rate / 150, 1)

    return np.clip(
        0.30 * pause_proxy +       # Increased weight
        0.30 * (1 - speech_norm) + # Increased weight
        0.25 * C +                 # Increased weight
        0.15 * N,
        0, 1
    )

def apathy_score(valence, arousal, text):
    N = text["N"]
    C = text["C"]
    return np.clip(
        0.30 * (1 - abs(valence)) +
        0.25 * (1 - arousal) +
        0.15 * (1 - abs(N)) +
        0.15 * (1 - C) +
        0.15 * (1 - speech_mean / 150),
        0, 1
    )

# =========================
# COMPUTE SCORES
# =========================
stress = stress_score(valence_mean, arousal_mean, text=text_features)
fatigue = fatigue_score(ear_mean, blink_rate_per_min, avg_blink_duration, arousal_mean)
cog_load = cognitive_load(text_features, speech_mean)
apathy = apathy_score(valence_mean, arousal_mean, text_features)

traits = {
    "Stress": stress,
    "Fatigue": fatigue,
    "Cognitive Load": cog_load,
    "Apathy": apathy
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

ax.plot(angles, values, color='teal', linewidth=2)
ax.fill(angles, values, color='teal', alpha=0.25)

ax.set_xticks(angles[:-1])
ax.set_xticklabels(labels)
ax.set_ylim(0, 1)

plt.title("Multimodal Psychological State Model")
plt.show()

# =========================
# DEBUG
# =========================
print("\n=== PSYCHOLOGICAL REPORT ===")
for trait, score in traits.items():
    print(f"{trait}: {score:.3f}")