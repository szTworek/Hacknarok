"""Eager singletons for every ML model used by the pipeline.

Usage:
    preload_all()              # call from FastAPI `lifespan` at startup
    get_whisper()              # returns the cached Whisper model
    get_repvgg()               # returns torch model + device
    get_mediapipe_landmarker() # returns MediaPipe FaceLandmarker
    get_wav2vec2()             # triggers local download of audEERING model
    get_mental_roberta()       # returns (tokenizer, model); None if HF_TOKEN missing
"""

from __future__ import annotations

import logging
import os
import sys
from functools import lru_cache
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)

BACKEND_ROOT = Path(__file__).resolve().parent.parent.parent  # backend/
EMOTION_DIR = BACKEND_ROOT / "emotion"
FACE_LANDMARKER_PATH = EMOTION_DIR / "face_landmarker.task"

if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))


@lru_cache(maxsize=1)
def _torch_device():
    import torch

    return "cuda" if torch.cuda.is_available() else "cpu"


@lru_cache(maxsize=1)
def get_repvgg():
    """Initialise RepVGG facial-emotion classifier once."""
    import emotion as emotion_pkg

    device = _torch_device()
    logger.info("[model_loader] RepVGG loading on %s", device)
    emotion_pkg.init(device)
    logger.info("[model_loader] RepVGG ready")
    return emotion_pkg


@lru_cache(maxsize=1)
def _ensure_face_landmarker_model() -> str:
    """Download face_landmarker.task once; return its path."""
    import urllib.request

    model_url = (
        "https://storage.googleapis.com/mediapipe-models/"
        "face_landmarker/face_landmarker/float16/1/face_landmarker.task"
    )
    if not FACE_LANDMARKER_PATH.exists():
        logger.info("[model_loader] downloading face_landmarker.task...")
        FACE_LANDMARKER_PATH.parent.mkdir(parents=True, exist_ok=True)
        urllib.request.urlretrieve(model_url, FACE_LANDMARKER_PATH.as_posix())
    return FACE_LANDMARKER_PATH.as_posix()


def get_mediapipe_landmarker():
    """Return a fresh MediaPipe FaceLandmarker in VIDEO mode.

    Not cached: VIDEO mode stores the last timestamp internally and rejects
    non-monotonic input, so reusing one instance across videos fails. Callers
    must close() the returned landmarker when done.
    """
    from mediapipe.tasks import python as mp_tasks
    from mediapipe.tasks.python.vision import (
        FaceLandmarker,
        FaceLandmarkerOptions,
        RunningMode,
    )

    model_path = _ensure_face_landmarker_model()

    base = mp_tasks.BaseOptions(
        model_asset_path=model_path,
        delegate=mp_tasks.BaseOptions.Delegate.CPU,
    )
    opts = FaceLandmarkerOptions(
        base_options=base,
        running_mode=RunningMode.VIDEO,
        num_faces=1,
        min_face_detection_confidence=0.5,
        min_face_presence_confidence=0.5,
        min_tracking_confidence=0.5,
        output_face_blendshapes=False,
        output_facial_transformation_matrixes=False,
    )
    landmarker = FaceLandmarker.create_from_options(opts)
    logger.info("[model_loader] MediaPipe FaceLandmarker ready")
    return landmarker


@lru_cache(maxsize=1)
def get_wav2vec2():
    """Trigger audEERING checkpoint download and cache (processor, model)."""
    import torch
    from transformers import Wav2Vec2Processor

    sys.path.insert(0, str(BACKEND_ROOT / "model_poc"))
    import audio_poc  # type: ignore

    path = audio_poc._get_emotion_model_path()
    processor = Wav2Vec2Processor.from_pretrained(path, local_files_only=True)
    model = audio_poc.EmotionModel.from_pretrained(path, local_files_only=True)
    model.eval()
    device = _torch_device()
    model.to(device)
    logger.info("[model_loader] Wav2Vec2 emotion model ready on %s", device)
    return processor, model, device


@lru_cache(maxsize=1)
def get_whisper():
    """Cache Whisper (small on CPU, large-v3 on GPU)."""
    sys.path.insert(0, str(BACKEND_ROOT / "model_poc"))
    import transcript_poc  # type: ignore

    model = transcript_poc.load_whisper_model()
    logger.info("[model_loader] Whisper ready")
    return model


@lru_cache(maxsize=1)
def get_mental_roberta() -> Optional[tuple]:
    """Load mental/mental-roberta-base (returns None if HF_TOKEN missing)."""
    token = os.getenv("HF_TOKEN")
    if not token:
        logger.warning(
            "[model_loader] HF_TOKEN not set; MentalRoBERTa disabled. "
            "Set HF_TOKEN to enable text-sentiment analysis."
        )
        return None

    from transformers import AutoModelForSequenceClassification, AutoTokenizer

    model_name = "mental/mental-roberta-base"
    tokenizer = AutoTokenizer.from_pretrained(model_name, token=token)
    model = AutoModelForSequenceClassification.from_pretrained(model_name, token=token)
    model.eval()
    logger.info("[model_loader] MentalRoBERTa ready")
    return tokenizer, model


def preload_all() -> None:
    """Warm up every model once; called at FastAPI startup."""
    logger.info("=== preloading ML models ===")
    try:
        get_repvgg()
    except Exception:
        logger.exception("RepVGG preload failed")
    try:
        _ensure_face_landmarker_model()
    except Exception:
        logger.exception("MediaPipe preload failed")
    try:
        get_whisper()
    except Exception:
        logger.exception("Whisper preload failed")
    try:
        get_wav2vec2()
    except Exception:
        logger.exception("Wav2Vec2 preload failed")
    try:
        get_mental_roberta()
    except Exception:
        logger.exception("MentalRoBERTa preload failed")
    logger.info("=== preload done ===")
