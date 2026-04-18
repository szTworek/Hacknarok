"""
mediapipe_stream.py — EAR / PERCLOS / Blink rate POC
=====================================================
Wymagania:
    pip install mediapipe opencv-python numpy

Uruchomienie:
    python mediapipe_stream.py

Sterowanie:
    SPACJA  — start / stop nagrania
    Q / ESC — wyjście (zapisuje wyniki jeśli nagranie trwało)

Wynikowy plik JSON (eye_data_YYYYMMDD_HHMMSS.json):
{
  "session_duration_s": 30.0,
  "perclos": 0.12,
  "blink_count": 8,
  "blink_rate_per_minute_buckets_10s": [10.0, 8.0, 6.0],
  "avg_ear": 0.287,
  "ear_history": [
    {"t": 0.033, "ear": 0.291, "closed": false},
    ...
  ]
}
"""

import json
import math
import os
import time
import urllib.request
from collections import deque
from datetime import datetime

import cv2
import mediapipe as mp
import numpy as np
from mediapipe.tasks import python as mp_tasks
from mediapipe.tasks.python.vision import FaceLandmarker, FaceLandmarkerOptions, RunningMode

# ──────────────────────────────────────────────
#  CONFIG
# ──────────────────────────────────────────────
EAR_THRESHOLD  = 0.20   # poniżej → oko zamknięte
SMOOTH_WINDOW  = 5      # moving average (klatki)
BLINK_CONSEC   = 2      # min klatek zamknięcia = mrugnięcie
BUCKET_SECS    = 10     # szerokość kubełka blink-rate (sekundy)

# Landmark indices (MediaPipe 478-point)
LEFT_EYE_IDX  = [362, 385, 387, 263, 373, 380]
RIGHT_EYE_IDX = [33,  160, 158, 133, 153, 144]

# ──────────────────────────────────────────────
#  MediaPipe model auto-download
# ──────────────────────────────────────────────
MODEL_PATH = "face_landmarker.task"
MODEL_URL  = (
    "https://storage.googleapis.com/mediapipe-models/"
    "face_landmarker/face_landmarker/float16/1/face_landmarker.task"
)

def ensure_model():
    if os.path.exists(MODEL_PATH):
        print(f"[model] {MODEL_PATH} ({os.path.getsize(MODEL_PATH)//1024} KB) OK")
        return
    print(f"[model] Pobieram model MediaPipe…")
    urllib.request.urlretrieve(MODEL_URL, MODEL_PATH)
    print(f"[model] Pobrano {os.path.getsize(MODEL_PATH)//1024} KB OK")

ensure_model()

_base = mp_tasks.BaseOptions(model_asset_path=MODEL_PATH,
                              delegate=mp_tasks.BaseOptions.Delegate.CPU)
_opts = FaceLandmarkerOptions(
    base_options=_base,
    running_mode=RunningMode.VIDEO,
    num_faces=1,
    min_face_detection_confidence=0.5,
    min_face_presence_confidence=0.5,
    min_tracking_confidence=0.5,
    output_face_blendshapes=False,
    output_facial_transformation_matrixes=False,
)
landmarker = FaceLandmarker.create_from_options(_opts)
print("[mediapipe] FaceLandmarker gotowy OK")

# ──────────────────────────────────────────────
#  EAR helpers
# ──────────────────────────────────────────────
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

# ──────────────────────────────────────────────
#  Drawing helpers
# ──────────────────────────────────────────────
FONT     = cv2.FONT_HERSHEY_SIMPLEX
GREEN    = (0, 220, 90)
RED      = (0, 60, 230)
YELLOW   = (0, 200, 230)
WHITE    = (240, 240, 240)
DARK     = (20, 20, 20)
PANEL_BG = (30, 30, 30)

def draw_eye_mask(frame, lm, indices, color, h, w):
    pts = np.array([[int(lm[i].x * w), int(lm[i].y * h)] for i in indices], np.int32)
    hull = cv2.convexHull(pts)
    overlay = frame.copy()
    cv2.fillConvexPoly(overlay, hull, color)
    cv2.addWeighted(overlay, 0.35, frame, 0.65, 0, frame)
    cv2.polylines(frame, [hull], True, color, 1, cv2.LINE_AA)

def draw_panel(frame, lines, x=10, y=10, line_h=26):
    """Draw semi-transparent HUD panel."""
    pad = 10
    tw  = max(cv2.getTextSize(l, FONT, 0.55, 1)[0][0] for l in lines) + pad*2
    th  = len(lines) * line_h + pad*2
    overlay = frame.copy()
    cv2.rectangle(overlay, (x, y), (x + tw, y + th), PANEL_BG, -1)
    cv2.addWeighted(overlay, 0.65, frame, 0.35, 0, frame)
    for i, line in enumerate(lines):
        col = WHITE
        if line.startswith("●"):
            col = RED
        elif line.startswith("○"):
            col = GREEN
        cv2.putText(frame, line, (x + pad, y + pad + (i + 1) * line_h - 6),
                    FONT, 0.52, col, 1, cv2.LINE_AA)

def draw_ear_graph(frame, history, x=10, gw=180, gh=60):
    """Mini EAR waveform in bottom-left corner."""
    fy = frame.shape[0]
    gy = fy - gh - 10
    overlay = frame.copy()
    cv2.rectangle(overlay, (x, gy), (x + gw, gy + gh), PANEL_BG, -1)
    cv2.addWeighted(overlay, 0.6, frame, 0.4, 0, frame)
    cv2.line(frame,
             (x, int(gy + gh * (1 - EAR_THRESHOLD / 0.4))),
             (x + gw, int(gy + gh * (1 - EAR_THRESHOLD / 0.4))),
             (80, 80, 200), 1)
    cv2.putText(frame, "EAR", (x + 4, gy + 14), FONT, 0.38, WHITE, 1)
    N = min(len(history), gw)
    if N < 2:
        return
    recent = history[-N:]
    pts = []
    for j, entry in enumerate(recent):
        ex = x + int(j * gw / max(N - 1, 1))
        ey = gy + gh - int(min(entry["ear"] / 0.4, 1.0) * gh)
        pts.append((ex, ey))
    for j in range(1, len(pts)):
        col = RED if recent[j]["closed"] else GREEN
        cv2.line(frame, pts[j-1], pts[j], col, 1, cv2.LINE_AA)

# ──────────────────────────────────────────────
#  Blink-rate buckets helper
# ──────────────────────────────────────────────
class BucketBlinks:
    def __init__(self, bucket_secs=BUCKET_SECS):
        self.bsecs   = bucket_secs
        self.buckets = []          # (bucket_start, count)
        self._cur_start = None
        self._cur_count = 0

    def tick(self, elapsed: float, blink: bool):
        if self._cur_start is None:
            self._cur_start = 0.0
        if elapsed - self._cur_start >= self.bsecs:
            bpm = round(self._cur_count * (60.0 / self.bsecs), 2)
            self.buckets.append(bpm)
            self._cur_start = elapsed
            self._cur_count = 0
        if blink:
            self._cur_count += 1

    def flush(self, elapsed: float):
        """Save partial last bucket."""
        dur = elapsed - (self._cur_start or 0)
        if dur > 1.0:
            bpm = round(self._cur_count * (60.0 / dur), 2)
            self.buckets.append(bpm)

    def rate_list(self):
        return self.buckets

# ──────────────────────────────────────────────
#  Main loop
# ──────────────────────────────────────────────
def save_results(ear_history, blink_count, bucket_blinks, blink_durations, start_time, elapsed):
    if not ear_history:
        print("[save] Brak danych do zapisu.")
        return
    bucket_blinks.flush(elapsed)
    perclos = sum(1 for e in ear_history if e["closed"]) / len(ear_history)
    avg_ear = sum(e["ear"] for e in ear_history) / len(ear_history)
    data = {
        "session_duration_s": round(elapsed, 2),

        "perclos":                         round(perclos, 4),
        "blink_rate_per_minute(each 10s)": bucket_blinks.rate_list(),
        "blink_duration":                  blink_durations,

        "blink_count": blink_count,
        "avg_ear":     round(avg_ear, 4),
    }
    fname = f"eye_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(fname, "w") as f:
        json.dump(data, f, indent=2)
    print(f"[save] Zapisano: {fname}")
    print(f"       PERCLOS={perclos*100:.1f}%  mrugnięcia={blink_count}  śr.EAR={avg_ear:.3f}")
    if blink_durations:
        avg_dur = sum(blink_durations) / len(blink_durations)
        print(f"       śr. czas mrugnięcia={avg_dur*1000:.1f}ms  max={max(blink_durations)*1000:.1f}ms")

def main():
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        raise RuntimeError("Nie mogę otworzyć kamery!")

    recording     = False
    start_time    = None
    ear_buf       = deque(maxlen=SMOOTH_WINDOW)
    ear_history   = []
    blink_count   = 0
    consec_closed = 0
    frame_ts_ms   = 0
    bucket_blinks = BucketBlinks()
    blink_durations  = []   # list of float (seconds per blink)
    _blink_close_t   = None # monotonic time when eye closed

    print("\n  SPACJA = start/stop  |  Q lub ESC = wyjście\n")

    while True:
        ok, frame = cap.read()
        if not ok:
            break
        frame = cv2.flip(frame, 1)
        h, w  = frame.shape[:2]
        rgb   = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        frame_ts_ms += 33
        mp_img    = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
        detection = landmarker.detect_for_video(mp_img, frame_ts_ms)

        ear_sm = 0.0
        closed = False

        if detection.face_landmarks:
            lm = detection.face_landmarks[0]
            ear_l = compute_ear(lm, LEFT_EYE_IDX)
            ear_r = compute_ear(lm, RIGHT_EYE_IDX)
            ear_sm = moving_avg(ear_buf, (ear_l + ear_r) / 2.0)
            closed = ear_sm < EAR_THRESHOLD

            # Draw eye masks
            eye_col = RED if closed else GREEN
            draw_eye_mask(frame, lm, LEFT_EYE_IDX,  eye_col, h, w)
            draw_eye_mask(frame, lm, RIGHT_EYE_IDX, eye_col, h, w)

            # Recording logic
            if recording:
                elapsed  = time.monotonic() - start_time
                blink_ev = False
                if closed:
                    if consec_closed == 0:
                        _blink_close_t = time.monotonic()  # eye just closed
                    consec_closed += 1
                else:
                    if consec_closed >= BLINK_CONSEC:
                        blink_count += 1
                        blink_ev = True
                        if _blink_close_t is not None:
                            dur = time.monotonic() - _blink_close_t
                            blink_durations.append(round(dur, 4))
                        _blink_close_t = None
                    consec_closed = 0
                bucket_blinks.tick(elapsed, blink_ev)
                ear_history.append({"t": round(elapsed, 3),
                                    "ear": round(ear_sm, 4),
                                    "closed": closed})

        # HUD
        elapsed_now = (time.monotonic() - start_time) if recording else 0.0
        perclos_now = 0.0
        if ear_history:
            perclos_now = sum(1 for e in ear_history if e["closed"]) / len(ear_history)

        status = "● REC" if recording else "○ GOTOWY"
        last_dur_ms = f"{blink_durations[-1]*1000:.0f}ms" if blink_durations else "—"
        lines  = [
            status,
            f"EAR: {ear_sm:.3f}  {'ZAMK' if closed else 'otw'}",
            f"PERCLOS: {perclos_now*100:.1f}%",
            f"Mrugnięcia: {blink_count}",
            f"Ost. mrugn.: {last_dur_ms}",
            f"Czas: {elapsed_now:.1f}s",
            "",
            "SPACJA: start/stop",
            "Q/ESC: wyjście",
        ]
        draw_panel(frame, lines)
        draw_ear_graph(frame, ear_history)

        cv2.imshow("MediaPipe Eye Stream", frame)

        key = cv2.waitKey(1) & 0xFF
        if key == ord(' '):
            if not recording:
                recording     = True
                start_time    = time.monotonic()
                ear_history   = []
                blink_count   = 0
                consec_closed = 0
                bucket_blinks = BucketBlinks()
                blink_durations  = []
                _blink_close_t   = None
                print("[rec] START")
            else:
                recording = False
                save_results(ear_history, blink_count, bucket_blinks,
                             blink_durations, start_time, time.monotonic() - start_time)
                print("[rec] STOP")
        elif key in (ord('q'), 27):
            if recording:
                save_results(ear_history, blink_count, bucket_blinks,
                             blink_durations, start_time, time.monotonic() - start_time)
            break

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()