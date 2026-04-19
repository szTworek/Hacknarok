import json
import sys
from pathlib import Path
BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR / "model_poc"))
import numpy as np
import sounddevice as sd
import torch
from datetime import datetime, timezone, timedelta
import audio_poc  # Import Twojego skryptu

class FastAnalyzer:
    def __init__(self, sr=16000):
        self.sr = sr
        print("--- KROK 1: Ładowanie modelu (tylko raz) ---")
        model_path = audio_poc._get_emotion_model_path()
        self.processor = audio_poc.Wav2Vec2Processor.from_pretrained(model_path, local_files_only=True)
        self.model = audio_poc.EmotionModel.from_pretrained(model_path, local_files_only=True)
        self.model.eval()
        self.arousal_idx, self.valence_idx = audio_poc._get_emotion_indices(self.model)
        print("--- KROK 2: Gotowy do nagrywania ---\n")

    def process(self, audio_segment):
        # Parametry akustyczne
        acoustic = audio_poc.extract_acoustic_features(audio_segment, self.sr)
        speech_rate = audio_poc.estimate_speech_rate(audio_segment, self.sr)

        # Emocje
        with torch.no_grad():
            inputs = self.processor(audio_segment, sampling_rate=self.sr, return_tensors="pt").input_values
            _, logits = self.model(inputs)
            preds = logits.squeeze(0).cpu().numpy()
            
        return {
            "jitter": round(acoustic["jitter"], 6),
            "shimmer": round(acoustic["shimmer"], 6),
            "f0_variance": round(acoustic["f0_variance"], 6),
            "speech_rate_wpm": round(speech_rate, 2),
            "arousal": audio_poc._normalize_arousal(float(preds[self.arousal_idx])),
            "valence": audio_poc._normalize_valence(float(preds[self.valence_idx]))
        }

def main():
    SR = 16000
    DURATION = 10
    analyzer = FastAnalyzer(sr=SR)

    # Zapisujemy czas rozpoczęcia nagrywania
    start_recording_wall_time = datetime.now(timezone.utc)

    print(f"Mów do mikrofonu... (Nagrywanie {DURATION}s)")
    recording = sd.rec(int(DURATION * SR), samplerate=SR, channels=1, dtype='float32')
    sd.wait()
    audio = recording.flatten()
    print("Nagrywanie zakończone. Rozpoczynam analizę...\n")

    all_segments = []
    window_samples = int(2.0 * SR)
    hop_samples = int(0.5 * SR)

    for start in range(0, len(audio) - window_samples + 1, hop_samples):
        end = start + window_samples
        segment_audio = audio[start:end]
        
        # Relatywny czas startu w sekundach
        start_sec = start / SR
        
        # Obliczanie bezwzględnego timestampu dla tego segmentu
        segment_timestamp = start_recording_wall_time + timedelta(seconds=start_sec)
        
        # Analiza
        res = analyzer.process(segment_audio)
        
        # Budowanie finalnego obiektu segmentu
        segment_result = {
            "timestamp": segment_timestamp.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "start": round(start_sec, 2),
            "end": round(end / SR, 2),
            **res # Dokleja jitter, shimmer, arousal itd.
        }
        
        all_segments.append(segment_result)
        
        # Wyświetlanie wyniku na bieżąco w konsoli
        print(json.dumps(segment_result, indent=2))
        print("-" * 40)

    # Zapis do pliku
    output_data = {"segments": all_segments}
    with open("results.json", "w") as f:
        json.dump(output_data, f, indent=2)
    
    print(f"\nAnaliza kompletna. Wyniki zapisano w 'results.json'")

if __name__ == "__main__":
    main()