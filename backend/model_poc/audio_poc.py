import argparse
import json
import tempfile
from pathlib import Path
from functools import lru_cache
from typing import Dict, List

import librosa
import numpy as np
import opensmile
import torch
from huggingface_hub import snapshot_download
from torch import nn
from transformers import Wav2Vec2Processor
from transformers.models.wav2vec2.modeling_wav2vec2 import Wav2Vec2Model, Wav2Vec2PreTrainedModel


EMOTION_MODEL_ID = "audeering/wav2vec2-large-robust-12-ft-emotion-msp-dim"


def load_audio(path: str, target_sr: int = 16000) -> tuple[np.ndarray, int]:
    """Load audio, force mono, and resample to 16kHz."""
    audio_path = Path(path)
    if not audio_path.exists():
        raise FileNotFoundError(f"Audio file not found: {path}")

    audio, sr = librosa.load(audio_path.as_posix(), sr=target_sr, mono=True)
    if audio.size == 0:
        raise ValueError("Loaded audio is empty.")

    audio = np.nan_to_num(audio).astype(np.float32)
    peak = float(np.max(np.abs(audio)))
    if peak > 1e-6:
        audio = audio / peak

    return audio, sr


def _find_smile_feature(smile_df, candidates: List[str]) -> float:
    """Find first matching openSMILE feature column and return its mean."""
    normalized_candidates = [c.lower().replace("_", "") for c in candidates]
    for column in smile_df.columns:
        norm_col = column.lower().replace("_", "")
        if any(token in norm_col for token in normalized_candidates):
            values = smile_df[column].to_numpy(dtype=np.float64)
            value = float(np.nanmean(values))
            if np.isfinite(value):
                return abs(value)
    return 0.0


def extract_acoustic_features(audio: np.ndarray, sr: int) -> Dict[str, float]:
    """Extract jitter, shimmer, and F0 variance."""
    smile = opensmile.Smile(
        feature_set=opensmile.FeatureSet.eGeMAPSv02,
        feature_level=opensmile.FeatureLevel.Functionals,
    )
    smile_df = smile.process_signal(audio, sr)

    jitter = _find_smile_feature(
        smile_df,
        ["jitterLocal_sma3nz", "jitterLocal", "jitter"],
    )
    shimmer = _find_smile_feature(
        smile_df,
        ["shimmerLocaldB_sma3nz", "shimmerLocaldB", "shimmerLocal", "shimmer"],
    )

    f0_contour, _, _ = librosa.pyin(
        audio,
        sr=sr,
        fmin=librosa.note_to_hz("C2"),
        fmax=librosa.note_to_hz("C7"),
        hop_length=256,
    )
    valid_f0 = f0_contour[np.isfinite(f0_contour)] if f0_contour is not None else np.array([])
    f0_variance = float(np.var(valid_f0)) if valid_f0.size > 1 else 0.0

    return {
        "jitter": jitter,
        "shimmer": shimmer,
        "f0_variance": f0_variance,
    }


def estimate_speech_rate(audio: np.ndarray, sr: int) -> float:
    """Approximate speech rate in WPM using onset-based syllable counting."""
    intervals = librosa.effects.split(audio, top_db=25)
    if len(intervals) == 0:
        voiced = audio
    else:
        voiced = np.concatenate([audio[start:end] for start, end in intervals])

    speech_duration_sec = float(len(voiced) / sr)
    if speech_duration_sec < 0.5:
        return 0.0

    onset_env = librosa.onset.onset_strength(
        y=voiced,
        sr=sr,
        hop_length=256,
        aggregate=np.median,
    )
    peaks = librosa.util.peak_pick(
        onset_env,
        pre_max=3,
        post_max=3,
        pre_avg=3,
        post_avg=5,
        delta=0.25,
        wait=3,
    )

    syllables = max(int(len(peaks)), 1)
    words_estimate = syllables / 1.5  # average syllables per word
    wpm = words_estimate / (speech_duration_sec / 60.0)

    return float(np.clip(wpm, 40.0, 240.0))


def _get_emotion_indices(model) -> tuple[int, int]:
    """Resolve arousal and valence indices from model labels if available."""
    id2label = getattr(model.config, "id2label", {}) or {}
    if isinstance(id2label, dict) and id2label:
        lowered = {int(k): str(v).lower() for k, v in id2label.items()}
        arousal_idx = next((k for k, v in lowered.items() if "arousal" in v), 0)
        valence_idx = next((k for k, v in lowered.items() if "valence" in v), min(2, len(lowered) - 1))
        return arousal_idx, valence_idx

    # Typical MSP-Dim order fallback: arousal, dominance, valence
    return 0, 2


def _normalize_arousal(raw_value: float) -> float:
    if 0.0 <= raw_value <= 1.0:
        return float(raw_value)
    if 1.0 <= raw_value <= 7.0:
        return float(np.clip((raw_value - 1.0) / 6.0, 0.0, 1.0))
    return float(np.clip(raw_value, 0.0, 1.0))


def _normalize_valence(raw_value: float) -> float:
    if -1.0 <= raw_value <= 1.0:
        return float(raw_value)
    if 0.0 <= raw_value <= 1.0:
        return float(np.clip(2.0 * raw_value - 1.0, -1.0, 1.0))
    if 1.0 <= raw_value <= 7.0:
        return float(np.clip((raw_value - 4.0) / 3.0, -1.0, 1.0))
    return float(np.tanh(raw_value))


class RegressionHead(nn.Module):
    """Regression head used by the audEERING emotion model."""

    def __init__(self, config):
        super().__init__()
        self.dense = nn.Linear(config.hidden_size, config.hidden_size)
        self.dropout = nn.Dropout(config.final_dropout)
        self.out_proj = nn.Linear(config.hidden_size, config.num_labels)

    def forward(self, features, **kwargs):
        x = self.dropout(features)
        x = self.dense(x)
        x = torch.tanh(x)
        x = self.dropout(x)
        return self.out_proj(x)


class EmotionModel(Wav2Vec2PreTrainedModel):
    """Speech emotion regressor matching the audEERING checkpoint."""

    def __init__(self, config):
        super().__init__(config)
        self.config = config
        self.wav2vec2 = Wav2Vec2Model(config)
        self.classifier = RegressionHead(config)
        self.post_init()

    def forward(self, input_values):
        outputs = self.wav2vec2(input_values)
        hidden_states = outputs[0]
        hidden_states = torch.mean(hidden_states, dim=1)
        logits = self.classifier(hidden_states)
        return hidden_states, logits


@lru_cache(maxsize=1)
def _get_emotion_model_path() -> str:
    """Download the checkpoint to a local folder and patch invalid config fields."""
    cache_dir = Path(tempfile.gettempdir()) / "hacknarok_emotion_model"
    cache_dir.mkdir(parents=True, exist_ok=True)

    model_dir = Path(
        snapshot_download(
            repo_id=EMOTION_MODEL_ID,
            local_dir=cache_dir.as_posix(),
            local_dir_use_symlinks=False,
        )
    )

    config_path = model_dir / "config.json"
    if config_path.exists():
        config_data = json.loads(config_path.read_text(encoding="utf-8"))
        if config_data.get("vocab_size") is None:
            # The checkpoint does not use a token vocabulary for inference, but
            # newer config validation requires this field to be an integer.
            config_data["vocab_size"] = 32
            config_path.write_text(json.dumps(config_data, indent=2), encoding="utf-8")

    return model_dir.as_posix()


def predict_emotion(audio: np.ndarray, sr: int) -> Dict[str, float]:
    """Predict arousal and valence using a pretrained Wav2Vec2 model."""
    model_path = _get_emotion_model_path()
    processor = Wav2Vec2Processor.from_pretrained(model_path, local_files_only=True)
    model = EmotionModel.from_pretrained(model_path, local_files_only=True)
    model.eval()

    if audio.size < sr // 2:
        pad = sr // 2 - audio.size
        audio = np.pad(audio, (0, pad), mode="constant")

    chunk_size = 20 * sr
    chunks: List[np.ndarray]
    if audio.size <= chunk_size:
        chunks = [audio]
    else:
        chunks = [audio[i : i + chunk_size] for i in range(0, audio.size, chunk_size)]

    arousal_idx, valence_idx = _get_emotion_indices(model)
    chunk_preds: List[np.ndarray] = []

    with torch.no_grad():
        for chunk in chunks:
            inputs = processor(
                chunk,
                sampling_rate=sr,
                return_tensors="pt",
            ).input_values
            _, logits = model(inputs)
            logits = logits.squeeze(0).detach().cpu().numpy()
            chunk_preds.append(np.atleast_1d(logits))

    preds = np.mean(np.vstack(chunk_preds), axis=0)
    raw_arousal = float(preds[arousal_idx]) if arousal_idx < len(preds) else float(preds[0])
    raw_valence = float(preds[valence_idx]) if valence_idx < len(preds) else float(preds[-1])

    return {
        "arousal": _normalize_arousal(raw_arousal),
        "valence": _normalize_valence(raw_valence),
    }


def main(path: str) -> Dict[str, float]:
    audio, sr = load_audio(path)
    acoustic = extract_acoustic_features(audio, sr)
    speech_rate_wpm = estimate_speech_rate(audio, sr)
    emotion = predict_emotion(audio, sr)

    result = {
        "jitter": round(acoustic["jitter"], 6),
        "shimmer": round(acoustic["shimmer"], 6),
        "f0_variance": round(acoustic["f0_variance"], 6),
        "speech_rate_wpm": round(speech_rate_wpm, 2),
        "arousal": round(emotion["arousal"], 6),
        "valence": round(emotion["valence"], 6),
    }

    print(json.dumps(result, indent=2))
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Krok 4 - Analiza audio (biomarkers + emotion)")
    parser.add_argument("audio_path", type=str, help="Path to input WAV file")
    args = parser.parse_args()
    main(args.audio_path)