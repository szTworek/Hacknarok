import json
import numpy as np
import matplotlib.pyplot as plt
from datetime import datetime
from collections import Counter

"""
=========================
FEATURE DOCUMENTATION
=========================

VISUAL / EYE SIGNALS
--------------------
EAR (Eye Aspect Ratio)
- ↓ EAR (zamknięte oczy) → ↑ Fatigue

blink_rate (B)
- Częstotliwość mrugania na minutę
- ↑ B → ↑ Stress / ↑ Fatigue

last_blink_duration (D_blink)
- Długość pojedynczego mrugnięcia
- ↑ D_blink → ↑ Fatigue (mikrosen)

FACIAL EXPRESSIONS (8 Basic Emotions)
-------------------------------------
1. Anger, Contempt, Disgust, Fear (E_stress)
   - Wysoka obecność → ↑ Stress
2. Sad, Neutral (E_low_energy)
   - Wysoka obecność → ↑ Fatigue
3. Neutral, Surprise (E_cognitive)
   - Neutral (skupienie), Surprise (przetwarzanie informacji) → ↑ Cognitive Load
4. Neutral vs Happy (E_apathy)
   - ↑ Neutral + ↓ Happy → ↑ Apathy

AUDIO SIGNALS
-------------
Valence (V) [-1 do +1]: Pozytywność emocjonalna
Arousal (A) [0 do 1]: Poziom pobudzenia
Speech Rate (S): Tempo mówienia (WPM)

TEXT FEATURES (N, C)
--------------------
N (Negative sentiment): Negatywność wypowiedzi → Stress
C (Cognitive complexity): Złożoność językowa → Cognitive Load

=========================
PSYCHOLOGICAL TARGETS (FORMULAS)
=========================

Stress = 0.25*(1-V) + 0.20*(B/60) + 0.20*N + 0.15*A + 0.20*(Anger+Fear+Disgust+Contempt)
- Reakcja na negatywne emocje wizualne i wysoką stymulację audio.

Fatigue = 0.30*(1-EAR) + 0.20*(B/60) + 0.20*D_blink + 0.15*(1-A) + 0.15*(Sad+Neutral)
- Fizyczne oznaki zmęczenia oczu połączone z niskim pobudzeniem i smutkiem.

Cognitive Load = 0.30*C + 0.25*(1-S_norm) + 0.20*Pause_Proxy + 0.25*(Neutral+Surprise)
- Wysoka złożoność tekstu, spowolniona mowa i twarz "skupiona" lub zaskoczona.

Apathy = 0.40*Neutral + 0.20*(1-Happy) + 0.20*(1-|V|) + 0.20*(1-A)
- Dominacja braku ekspresji (Neutral), brak radości i płaska linia audio.
"""

import json
import numpy as np
import matplotlib.pyplot as plt
from datetime import datetime
from collections import Counter

# =========================
# LOAD DATA
# =========================
try:
    with open("hacknarok_221745.json", "r") as f:
        data = json.load(f)["session"]
except FileNotFoundError:
    print("Error: hacknarok_221745.json not found.")
    data = []

# =========================
# COLLECT SIGNALS
# =========================
valence, arousal, speech_rates = [], [], []
ear_values, vision_emotions = [], []
blink_counts = [0] # Lista do przechowywania licznika, aby wziąć max()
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
        if "emotion" in entry:
            vision_emotions.append(entry["emotion"].lower())
        
        ear_values.append(entry.get("ear", 0))
        
        # POPRAWKA: blink_count jest kumulatywny, więc zbieramy wartości, by wziąć ostatnią
        blink_counts.append(entry.get("blink_count", 0))
        
        if entry.get("last_blink_duration", 0) > 0:
            blink_durations.append(entry["last_blink_duration"])

# =========================
# EMOTION PROBABILITY CALCULATIONS
# =========================
counts = Counter(vision_emotions)
total_v = len(vision_emotions) if vision_emotions else 1
p = {emo: counts.get(emo, 0) / total_v for emo in 
     ["anger", "contempt", "disgust", "fear", "happy", "neutral", "sad", "surprise"]}
p_stress_v = p["anger"] + p["contempt"] + p["disgust"] + p["fear"]

# =========================
# BASIC CALCULATIONS
# =========================
duration_sec = (max(timestamps) - min(timestamps)).total_seconds() + 1e-6 if timestamps else 1

# Prawidłowy blink_count_total to wartość maksymalna (ostatnia) z licznika
blink_count_total = max(blink_counts)

v_mean = np.mean(valence) if valence else 0
a_mean = np.mean(arousal) if arousal else 0
s_mean = np.mean(speech_rates) if speech_rates else 0
ear_mean = np.mean(ear_values) if ear_values else 0
blink_rate_min = (blink_count_total / duration_sec) * 60
avg_blink_d = np.mean(blink_durations) if blink_durations else 0

text_features = {"N": 0.35, "C": 0.42} # Mocked

# =========================
# SCORE FUNCTIONS
# =========================
def calculate_stress(v, a, p_stress_v, text):
    return np.clip(0.25 * (1 - v) + 0.20 * (blink_rate_min / 60) + 0.20 * text["N"] + 0.15 * a + 0.20 * p_stress_v, 0, 1)

def calculate_fatigue(ear, blink_r, blink_d, a, p_sad, p_neut):
    s_norm = min(s_mean / 150, 1)
    return np.clip(0.30 * (1 - ear) + 0.20 * (blink_r / 60) + 0.20 * blink_d + 0.15 * (1 - a) + 0.15 * (p_sad + p_neut), 0, 1)

def calculate_cognitive_load(text, s_rate, p_neut, p_surp):
    s_norm = min(s_rate / 150, 1)
    return np.clip(0.30 * text["C"] + 0.25 * (1 - s_norm) + 0.20 * 0.2 + 0.25 * (p_neut + p_surp), 0, 1)

def calculate_apathy(v, a, p_neut, p_happy):
    return np.clip(0.40 * p_neut + 0.20 * (1 - p_happy) + 0.20 * (1 - abs(v)) + 0.20 * (1 - a), 0, 1)

# =========================
# EXECUTION
# =========================
scores = {
    "Stress": calculate_stress(v_mean, a_mean, p_stress_v, text_features),
    "Fatigue": calculate_fatigue(ear_mean, blink_rate_min, avg_blink_d, a_mean, p["sad"], p["neutral"]),
    "Cognitive Load": calculate_cognitive_load(text_features, s_mean, p["neutral"], p["surprise"]),
    "Apathy": calculate_apathy(v_mean, a_mean, p["neutral"], p["happy"])
}

# =========================
# RAPORT PARAMETRÓW I WYNIKÓW (PRINT)
# =========================
print("\n" + "="*55)
print("       MULTIMODAL PSYCHOLOGICAL STATE ANALYSIS ")
print("="*55)

print("\n[1] WEJŚCIOWE SYGNAŁY WIZUALNE (VISION):")
print(f"  - EAR (Eye Openness):    {ear_mean:.3f}")
print(f"  - Total Blink Count:     {blink_count_total} (Last counter value)")
print(f"  - Blink Rate:            {blink_rate_min:.2f} mrug/min")
print(f"  - Avg Blink Duration:    {avg_blink_d:.3f} s")
print("  - Rozkład emocji twarzy:")
for emo, val in p.items():
    if val > 0:
        print(f"    * {emo.capitalize():<10}: {val*100:>5.1f}%")

print("\n[2] WEJŚCIOWE SYGNAŁY AUDIO & TEKST:")
print(f"  - Valence (Audio):       {v_mean:.3f}")
print(f"  - Arousal (Audio):       {a_mean:.3f}")
print(f"  - Speech Rate:           {s_mean:.1f} WPM")
print(f"  - Negativity (Text):     {text_features['N']:.3f}")
print(f"  - Complexity (Text):     {text_features['C']:.3f}")

# =========================
# SZCZEGÓŁOWE WZORY Z PODSTAWIONYCH WARTOŚCIAMI
# =========================
print("-" * 55)
print(" LOGI OBLICZENIOWE (PODSTAWIONE WARTOŚCI DO WZORÓW):")
print("-" * 55)

s_norm = min(s_mean / 150, 1) # Normalizacja tempa mowy
pause_p = 0.2 # Stała dla pauz

print("""
Stress = 0.25*(1-V) + 0.20*(B/60) + 0.20*N + 0.15*A + 0.20*(Anger+Fear+Disgust+Contempt)
- Reakcja na negatywne emocje wizualne i wysoką stymulację audio.

Fatigue = 0.30*(1-EAR) + 0.20*(B/60) + 0.20*D_blink + 0.15*(1-A) + 0.15*(Sad+Neutral)
- Fizyczne oznaki zmęczenia oczu połączone z niskim pobudzeniem i smutkiem.

Cognitive Load = 0.30*C + 0.25*(1-S_norm) + 0.20*Pause_Proxy + 0.25*(Neutral+Surprise)
- Wysoka złożoność tekstu, spowolniona mowa i twarz "skupiona" lub zaskoczona.

Apathy = 0.40*Neutral + 0.20*(1-Happy) + 0.20*(1-|V|) + 0.20*(1-A)
- Dominacja braku ekspresji (Neutral), brak radości i płaska linia audio.
      """)

print("\n" + "="*55)

# 1. STRESS
print(f"STRESS = 0.25*(1 - {v_mean:.2f}) + 0.20*({blink_rate_min:.2f}/60) + 0.20*{text_features['N']:.2f} + 0.15*{a_mean:.2f} + 0.20*({p['anger']:.2f}+{p['fear']:.2f}+{p['disgust']:.2f}+{p['contempt']:.2f})")
print(f"       = {scores['Stress']:.3f}")

# 2. FATIGUE
print(f"\nFATIGUE = 0.30*(1 - {ear_mean:.2f}) + 0.20*({blink_rate_min:.2f}/60) + 0.20*{avg_blink_d:.2f} + 0.15*(1 - {a_mean:.2f}) + 0.15*({p['sad']:.2f} + {p['neutral']:.2f})")
print(f"        = {scores['Fatigue']:.3f}")

# 3. COGNITIVE LOAD
print(f"\nCOG_LOAD = 0.30*{text_features['C']:.2f} + 0.25*(1 - {s_norm:.2f}) + 0.20*{pause_p:.1f} + 0.25*({p['neutral']:.2f} + {p['surprise']:.2f})")
print(f"         = {scores['Cognitive Load']:.3f}")

# 4. APATHY
print(f"\nAPATHY = 0.40*{p['neutral']:.2f} + 0.20*(1 - {p['happy']:.2f}) + 0.20*(1 - {abs(v_mean):.2f}) + 0.20*(1 - {a_mean:.2f})")
print(f"       = {scores['Apathy']:.3f}")



print("\n" + "-"*55)
print(" FINAL SCORE BREAKDOWN: ")
print("-"*55)
for trait, score in scores.items():
    print(f"  {trait:<15}: {score:.3f}")

print("="*55 + "\n")

# =========================
# RADAR PLOT
# =========================
labels = list(scores.keys())
values = list(scores.values())
values += values[:1]
angles = np.linspace(0, 2 * np.pi, len(labels), endpoint=False).tolist()
angles += angles[:1]

fig, ax = plt.subplots(figsize=(7, 7), subplot_kw=dict(polar=True))

ax.plot(angles, values, color='teal', linewidth=2, marker='o')
ax.fill(angles, values, color='teal', alpha=0.25)
ax.set_xticks(angles[:-1])
ax.set_xticklabels(labels)
ax.set_ylim(0, 1)

plt.title("Psychological State Profile", size=15, pad=20)
plt.show()