"""Video analysis: PERCLOS + blink rate from MediaPipe + 8-class emotion from RepVGG.

Input: a directory of frame JPEGs sampled at `fps` (produced by ffmpeg_utils.extract_frames).
Output: dict with scoring-shape keys + `_aux` bag consumed by traits.compute_traits().
"""

from __future__ import annotations

import logging
import math
from collections import deque
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)

EAR_THRESHOLD = 0.20
SMOOTH_WINDOW = 5
BLINK_CONSEC = 2
EMOTION_EVERY_N_FRAMES = 3
DEFAULT_FPS = 5  # must match ffmpeg_utils.extract_frames default

LEFT_EYE_IDX = [362, 385, 387, 263, 373, 380]
RIGHT_EYE_IDX = [33, 160, 158, 133, 153, 144]

REPVGG_LABELS = (
    "anger",
    "contempt",
    "disgust",
    "fear",
    "happy",
    "neutral",
    "sad",
    "surprise",
)


def _euclidean(p1, p2) -> float:
    return math.sqrt((p1.x - p2.x) ** 2 + (p1.y - p2.y) ** 2)


def _compute_ear(lm, indices) -> float:
    p = [lm[i] for i in indices]
    va = _euclidean(p[1], p[5])
    vb = _euclidean(p[2], p[4])
    h = _euclidean(p[0], p[3])
    return (va + vb) / (2.0 * h) if h > 1e-8 else 0.0


def _face_bbox(lm, h: int, w: int, pad_ratio: float = 0.15) -> tuple[int, int, int, int]:
    xs = [p.x for p in lm]
    ys = [p.y for p in lm]
    bw = max(xs) - min(xs)
    bh = max(ys) - min(ys)
    x1 = max(0, int((min(xs) - pad_ratio * bw) * w))
    y1 = max(0, int((min(ys) - pad_ratio * bh) * h))
    x2 = min(w, int((max(xs) + pad_ratio * bw) * w))
    y2 = min(h, int((max(ys) + pad_ratio * bh) * h))
    return x1, y1, x2, y2


def _fold_8_to_5(counts_8: dict[str, int]) -> dict[str, float]:
    """Map RepVGG's 8 classes to the 5-class distribution scoring.py expects."""
    total = sum(counts_8.values()) or 1
    folded = {
        "neutral": counts_8.get("neutral", 0) + counts_8.get("contempt", 0),
        "sad": counts_8.get("sad", 0),
        "fear": counts_8.get("fear", 0) + counts_8.get("disgust", 0),
        "anger": counts_8.get("anger", 0),
        "happy": counts_8.get("happy", 0) + counts_8.get("surprise", 0),
    }
    return {k: round(v / total, 4) for k, v in folded.items()}


def analyze_video(frames_dir: Optional[str], fps: int = DEFAULT_FPS) -> dict:
    """Per-frame MediaPipe EAR/blink + periodic RepVGG emotion classification."""
    if frames_dir is None:
        raise ValueError("frames_dir is required")

    import cv2
    import mediapipe as mp

    from . import model_loader

    frames = sorted(Path(frames_dir).glob("frame_*.jpg"))
    if not frames:
        raise RuntimeError(f"no frames found in {frames_dir}")

    landmarker = model_loader.get_mediapipe_landmarker()
    emotion_pkg = model_loader.get_repvgg()

    ear_buf: deque = deque(maxlen=SMOOTH_WINDOW)
    ear_values: list[float] = []
    ear_closed_flags: list[bool] = []
    consec_closed = 0
    blink_count = 0
    blink_durations: list[float] = []
    _blink_start_idx: Optional[int] = None
    frame_interval = 1.0 / fps

    emotion_counts_8: dict[str, int] = {label: 0 for label in REPVGG_LABELS}
    face_crops_batch: list = []
    batch_flush_every = 8

    try:
        for idx, frame_path in enumerate(frames):
            bgr = cv2.imread(frame_path.as_posix())
            if bgr is None:
                continue
            h, w = bgr.shape[:2]
            rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
            mp_img = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
            ts_ms = int((idx * frame_interval) * 1000)

            try:
                detection = landmarker.detect_for_video(mp_img, ts_ms)
            except Exception:
                logger.exception("mediapipe detect failed on frame %d", idx)
                continue

            if not detection.face_landmarks:
                continue

            lm = detection.face_landmarks[0]
            ear_l = _compute_ear(lm, LEFT_EYE_IDX)
            ear_r = _compute_ear(lm, RIGHT_EYE_IDX)
            raw_ear = (ear_l + ear_r) / 2.0
            ear_buf.append(raw_ear)
            ear_sm = sum(ear_buf) / len(ear_buf)
            closed = ear_sm < EAR_THRESHOLD

            ear_values.append(float(ear_sm))
            ear_closed_flags.append(bool(closed))

            if closed:
                if consec_closed == 0:
                    _blink_start_idx = idx
                consec_closed += 1
            else:
                if consec_closed >= BLINK_CONSEC and _blink_start_idx is not None:
                    blink_count += 1
                    blink_durations.append((idx - _blink_start_idx) * frame_interval)
                consec_closed = 0
                _blink_start_idx = None

            if idx % EMOTION_EVERY_N_FRAMES == 0:
                x1, y1, x2, y2 = _face_bbox(lm, h, w)
                if x2 > x1 and y2 > y1:
                    face_crops_batch.append(bgr[y1:y2, x1:x2].copy())

            if len(face_crops_batch) >= batch_flush_every:
                for label, _idx in emotion_pkg.detect_emotion(face_crops_batch, conf=False):
                    emotion_counts_8[label] = emotion_counts_8.get(label, 0) + 1
                face_crops_batch.clear()

        if face_crops_batch:
            for label, _idx in emotion_pkg.detect_emotion(face_crops_batch, conf=False):
                emotion_counts_8[label] = emotion_counts_8.get(label, 0) + 1
            face_crops_batch.clear()
    finally:
        try:
            landmarker.close()
        except Exception:
            logger.exception("mediapipe landmarker close failed")

    if not ear_values:
        raise RuntimeError("no face detected in any frame")

    duration_s = max(len(frames) * frame_interval, 1e-6)
    perclos = sum(ear_closed_flags) / len(ear_closed_flags)
    blink_rate = (blink_count / duration_s) * 60.0

    emotion_distribution_5 = _fold_8_to_5(emotion_counts_8)
    total_8 = sum(emotion_counts_8.values()) or 1
    emotion_distribution_8 = {k: round(v / total_8, 4) for k, v in emotion_counts_8.items()}

    ear_mean = sum(ear_values) / len(ear_values) if ear_values else 0.0
    blink_duration_mean = (
        sum(blink_durations) / len(blink_durations) if blink_durations else 0.0
    )

    return {
        "perclos": round(float(perclos), 4),
        "blink_rate": round(float(blink_rate), 2),
        "ear_mean": round(float(ear_mean), 4),
        "blink_duration_mean": round(float(blink_duration_mean), 4),
        "emotion_distribution": emotion_distribution_5,
        "emotion_distribution_8": emotion_distribution_8,
        "_aux": {
            "emotion_distribution_8": emotion_distribution_8,
            "emotion_counts_8": emotion_counts_8,
            "ear_values": ear_values,
            "blink_count": blink_count,
            "blink_durations": blink_durations,
            "duration_s": float(duration_s),
        },
    }
