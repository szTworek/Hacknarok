import os
import sys
import json
import time
import cv2
import torch
import math
import numpy as np
import sounddevice as sd
import mediapipe as mp
from pathlib import Path
from datetime import datetime, timezone
from threading import Thread, Event
from collections import deque

# --- SETUP PATHS ---
BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR / "model_poc"))
sys.path.insert(0, str(BASE_DIR / "emotion"))

import audio_poc
from emotion import detect_emotion, init as init_emotion_model
from models.experimental import attempt_load
from utils.general import check_img_size, non_max_suppression, scale_coords, set_logging
from utils.torch_utils import select_device

# --- CONFIG (Synchronized with working snippet) ---
SR = 16000
EAR_THRESHOLD  = 0.20   
SMOOTH_WINDOW  = 5      
BLINK_CONSEC   = 2      
AUDIO_WINDOW_SEC = 2.0
AUDIO_HOP_SEC = 1.0
FPS_LIMIT = 0.033 # 30 FPS
EAR_HISTORY_LEN = 100

LEFT_EYE_IDX  = [362, 385, 387, 263, 373, 380]
RIGHT_EYE_IDX = [33,  160, 158, 133, 153, 144]

# --- HELPERS FROM WORKING SNIPPET ---
def euclidean(p1, p2) -> float:
    return math.sqrt((p1.x - p2.x)**2 + (p1.y - p2.y)**2)

def compute_ear(lm, indices) -> float:
    p = [lm[i] for i in indices]
    va = euclidean(p[1], p[5])
    vb = euclidean(p[2], p[4])
    h  = euclidean(p[0], p[3])
    return (va + vb) / (2.0 * h) if h > 1e-8 else 0.0

def moving_avg(buf: deque, val: float) -> float:
    buf.append(val)
    return sum(buf) / len(buf)

def draw_eye_mask(frame, lm, indices, color, h, w):
    pts = np.array([[int(lm[i].x * w), int(lm[i].y * h)] for i in indices], np.int32)
    hull = cv2.convexHull(pts)
    overlay = frame.copy()
    cv2.fillConvexPoly(overlay, hull, color)
    cv2.addWeighted(overlay, 0.35, frame, 0.65, 0, frame)
    cv2.polylines(frame, [hull], True, color, 1, cv2.LINE_AA)

# --- UNIFIED LOGGER ---
class UnifiedLogger:
    def __init__(self, filename="combined_results.json"):
        self.filename = filename
        self.logs = []

    def add_entry(self, modality, data):
        entry = {
            "timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ"),
            "modality": modality,
            **data
        }
        self.logs.append(entry)

    def save(self):
        with open(self.filename, "w") as f:
            json.dump({"session": self.logs}, f, indent=2)
        print(f"[System] Zapisano do {self.filename}")

# --- AUDIO THREAD ---
class AudioThread(Thread):
    def __init__(self, logger, stop_event, recording_event):
        super().__init__()
        self.logger = logger
        self.stop_event = stop_event
        self.recording_event = recording_event
        model_path = audio_poc._get_emotion_model_path()
        self.processor = audio_poc.Wav2Vec2Processor.from_pretrained(model_path, local_files_only=True)
        self.model = audio_poc.EmotionModel.from_pretrained(model_path, local_files_only=True)
        self.model.eval()
        self.arousal_idx, self.valence_idx = audio_poc._get_emotion_indices(self.model)

    def run(self):
        buffer = np.zeros(0, dtype='float32')
        def callback(indata, frames, time, status):
            nonlocal buffer
            buffer = np.append(buffer, indata.flatten())

        with sd.InputStream(samplerate=SR, channels=1, callback=callback):
            while not self.stop_event.is_set():
                if len(buffer) >= int(AUDIO_WINDOW_SEC * SR):
                    segment = buffer[:int(AUDIO_WINDOW_SEC * SR)].copy()
                    buffer = buffer[int(AUDIO_HOP_SEC * SR):]

                    if self.recording_event.is_set():
                        try:
                            acoustic = audio_poc.extract_acoustic_features(segment, SR)
                            speech_rate = audio_poc.estimate_speech_rate(segment, SR)
                            with torch.no_grad():
                                inputs = self.processor(segment, sampling_rate=SR, return_tensors="pt").input_values
                                _, logits = self.model(inputs)
                                preds = logits.squeeze(0).cpu().numpy()

                            self.logger.add_entry("audio", {
                                "arousal": round(audio_poc._normalize_arousal(float(preds[self.arousal_idx])), 4),
                                "valence": round(audio_poc._normalize_valence(float(preds[self.valence_idx])), 4),
                                "jitter": round(acoustic.get("jitter", 0), 6),
                                "shimmer": round(acoustic.get("shimmer", 0), 6),
                                "f0_variance": round(acoustic.get("f0_variance", 0), 6),
                                "speech_rate_wpm": round(speech_rate, 2)
                            })
                        except: pass
                    torch.cuda.empty_cache()
                time.sleep(0.1)

# --- VISION THREAD ---
class VisionThread(Thread):
    def __init__(self, logger, stop_event, recording_event):
        super().__init__()
        self.logger = logger
        self.stop_event = stop_event
        self.recording_event = recording_event
        self.device = select_device('')
        init_emotion_model(self.device)
        self.yolo = attempt_load("weights/yolov7-tiny.pt", map_location=self.device)
        self.imgsz = check_img_size(512, s=int(self.yolo.stride.max()))
        self.half = self.device.type != 'cpu'
        if self.half: self.yolo.half()

        from mediapipe.tasks.python.vision import FaceLandmarker, FaceLandmarkerOptions, RunningMode
        mp_opts = FaceLandmarkerOptions(
            base_options=mp.tasks.BaseOptions(model_asset_path='face_landmarker.task'),
            running_mode=RunningMode.VIDEO, num_faces=1
        )
        self.landmarker = FaceLandmarker.create_from_options(mp_opts)
        self.ear_buf = deque(maxlen=SMOOTH_WINDOW)

    def run(self):
        cap = cv2.VideoCapture(0)
        blink_count, consec_closed, frame_ts = 0, 0, 0
        blink_durations = []
        _blink_close_t = None
        dominant_emotion = "N/A"
        frame_counter = 0

        while not self.stop_event.is_set():
            start_loop = time.perf_counter()
            ret, frame = cap.read()
            if not ret: break
            h, w = frame.shape[:2]
            frame_counter += 1

            # 1. Dokładna analiza oczu (MediaPipe)
            frame_ts += 33
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            mp_img = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
            eye_res = self.landmarker.detect_for_video(mp_img, frame_ts)
            
            ear_sm = 0.0
            closed = False
            if eye_res.face_landmarks:
                lm = eye_res.face_landmarks[0]
                ear_l = compute_ear(lm, LEFT_EYE_IDX)
                ear_r = compute_ear(lm, RIGHT_EYE_IDX)
                ear_sm = moving_avg(self.ear_buf, (ear_l + ear_r) / 2.0)
                closed = ear_sm < EAR_THRESHOLD

                eye_col = (0, 0, 255) if closed else (0, 255, 0)
                draw_eye_mask(frame, lm, LEFT_EYE_IDX, eye_col, h, w)
                draw_eye_mask(frame, lm, RIGHT_EYE_IDX, eye_col, h, w)

                if self.recording_event.is_set():
                    if closed:
                        if consec_closed == 0: _blink_close_t = time.monotonic()
                        consec_closed += 1
                    else:
                        if consec_closed >= BLINK_CONSEC:
                            blink_count += 1
                            if _blink_close_t:
                                dur = time.monotonic() - _blink_close_t
                                blink_durations.append(round(dur, 3))
                        consec_closed = 0

            # 2. Emocje (YOLO) - co 3 klatki dla 30 FPS
            if frame_counter % 3 == 0:
                yolo_img = cv2.resize(frame, (self.imgsz, self.imgsz))
                yolo_img = torch.from_numpy(yolo_img.transpose(2, 0, 1)).to(self.device)
                yolo_img = yolo_img.half() if self.half else yolo_img.float()
                yolo_img /= 255.0
                if yolo_img.ndimension() == 3: yolo_img = yolo_img.unsqueeze(0)

                with torch.no_grad():
                    pred = self.yolo(yolo_img, augment=False)[0]
                    pred = non_max_suppression(pred, 0.5, 0.45)
                
                if len(pred) > 0 and len(pred[0]) > 0:
                    det = pred[0]
                    det[:, :4] = scale_coords(yolo_img.shape[2:], det[:, :4], frame.shape).round()
                    face_crops = []
                    H, W = frame.shape[:2]
                    for *xyxy, conf, cls in reversed(det):
                        x1, y1, x2, y2 = map(int, [xyxy[0], xyxy[1], xyxy[2], xyxy[3]])
                        x1, y1 = max(0, x1), max(0, y1)
                        x2, y2 = min(W, x2), min(H, y2)
                        if x2 - x1 < 2 or y2 - y1 < 2:
                            continue
                        face_crops.append(frame[y1:y2, x1:x2])
                    if face_crops:
                        emos = detect_emotion(face_crops, False)
                        if emos: dominant_emotion = emos[0][0].split(" ")[0]

            # 3. Logowanie i HUD
            if self.recording_event.is_set():
                self.logger.add_entry("vision", {
                    "emotion": dominant_emotion, 
                    "ear": round(ear_sm, 3), 
                    "blink_count": blink_count,
                    "last_blink_duration": blink_durations[-1] if blink_durations else 0
                })

            status = "● REC" if self.recording_event.is_set() else "○ READY"
            cv2.putText(frame, f"{status} | EMO: {dominant_emotion} | EAR: {ear_sm:.2f}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0,255,0), 2)
            cv2.imshow("Multi-Modal Analyzer", frame)
            
            key = cv2.waitKey(1) & 0xFF
            if key == ord(' '):
                if self.recording_event.is_set():
                    self.recording_event.clear()
                    self.logger.save()
                else: self.recording_event.set()
            elif key == ord('q'): self.stop_event.set()

            if frame_counter % 30 == 0: torch.cuda.empty_cache()
            
            elapsed = time.perf_counter() - start_loop
            sleep_t = max(0.001, FPS_LIMIT - elapsed)
            time.sleep(sleep_t)

        cap.release()
        cv2.destroyAllWindows()

if __name__ == "__main__":
    logger = UnifiedLogger(f"hacknarok_{datetime.now().strftime('%H%M%S')}.json")
    stop_signal, recording_signal = Event(), Event()
    audio = AudioThread(logger, stop_signal, recording_signal)
    vision = VisionThread(logger, stop_signal, recording_signal)
    audio.start()
    vision.start()
    try:
        while not stop_signal.is_set(): time.sleep(0.1)
    except KeyboardInterrupt: stop_signal.set()
    audio.join(); vision.join(); logger.save()