import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR / "emotion"))

from pathlib import Path
import numpy as np
import argparse
import time
import os
import json
from datetime import datetime, timezone

import torch.backends.cudnn as cudnn
import torch
import cv2

from emotion import detect_emotion, init

from models.experimental import attempt_load
from utils.datasets import LoadStreams, LoadImages
from utils.general import check_img_size, check_requirements, check_imshow, non_max_suppression, \
    scale_coords, set_logging, create_folder
from utils.plots import plot_one_box
from utils.torch_utils import select_device, time_synchronized


class EmotionLogger:
    """
    Logs emotion changes per face to a JSON file as a list of event objects.
    """

    def __init__(self, log_path: str = "emotion_log.json", stable_frames: int = 5):
        self.log_path = log_path
        self.stable_frames = stable_frames
        self.session_start: float = time.time()

        # Track the currently "active" emotion to detect changes
        self._current_state: dict[str, str] = {}

        # Candidate being evaluated: face_id -> {"emotion": str, "count": int, "first_seen": float}
        self._candidate: dict[str, dict] = {}

        # The actual log: A flat list of event objects
        self.history_log: list[dict] = []

    def update(self, face_id: str, emotion: str) -> None:
        """
        Call once per frame for each detected face.
        """
        now = time.time()
        confirmed_emotion = self._current_state.get(face_id)

        # If the emotion is the same as the current confirmed one, ignore
        if emotion == confirmed_emotion:
            self._candidate.pop(face_id, None)
            return

        # Handle candidate logic (debounce/stability)
        cand = self._candidate.get(face_id)
        if cand and cand["emotion"] == emotion:
            cand["count"] += 1
        else:
            self._candidate[face_id] = {"emotion": emotion, "count": 1, "first_seen": now}
            cand = self._candidate[face_id]

        # If stable enough, commit to the array
        if cand["count"] >= self.stable_frames:
            elapsed = int(cand["first_seen"] - self.session_start)
            timestamp_iso = datetime.fromtimestamp(
                cand["first_seen"], tz=timezone.utc
            ).strftime("%Y-%m-%dT%H:%M:%SZ")

            # Create a clean entry object
            entry = {
                "face_id": face_id,
                "emotion": emotion,
                "time_offset_seconds": max(0, elapsed),
                "timestamp": timestamp_iso
            }

            self.history_log.append(entry)
            self._current_state[face_id] = emotion  # Update state
            self._candidate.pop(face_id, None)      # Clear candidate
            self._write()

    def flush(self) -> None:
        self._write()

    def _write(self) -> None:
        """Writes the entire history list to a JSON file."""
        tmp = self.log_path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            # This saves as a standard JSON array: [ {...}, {...} ]
            json.dump(self.history_log, f, indent=2, ensure_ascii=False)
        os.replace(tmp, self.log_path)


# ---------------------------------------------------------------------------
# Detection loop
# ---------------------------------------------------------------------------

def detect(opt):
    source        = opt.source
    view_img      = not opt.hide_img
    imgsz         = opt.img_size
    nosave        = opt.no_save
    show_conf     = not opt.hide_conf
    save_path     = opt.output_path
    show_fps      = opt.show_fps
    log_path      = opt.log_path

    webcam = source.isnumeric() or source.endswith('.txt') or source.lower().startswith(
        ('rtsp://', 'rtmp://', 'http://', 'https://'))

    create_folder(save_path)

    set_logging()
    device = select_device(opt.device)
    init(device)
    half = device.type != 'cpu'

    model = attempt_load("weights/yolov7-tiny.pt", map_location=device)
    stride = int(model.stride.max())
    imgsz = check_img_size(imgsz, s=stride)
    if half:
        model.half()

    vid_path, vid_writer = None, None
    if webcam:
        view_img = check_imshow()
        cudnn.benchmark = True
        dataset = LoadStreams(source, img_size=imgsz, stride=stride)
    else:
        dataset = LoadImages(source, img_size=imgsz, stride=stride)

    names  = model.module.names if hasattr(model, 'module') else model.names
    colors = (
        (0,52,255),(121,3,195),(176,34,118),(87,217,255),
        (69,199,79),(233,219,155),(203,139,77),(214,246,255)
    )

    logger = EmotionLogger(log_path=log_path, stable_frames=opt.stable_frames)
    print(f"[INFO] Emotion log → {log_path}  (stable_frames={opt.stable_frames})")

    if device.type != 'cpu':
        model(torch.zeros(1, 3, imgsz, imgsz).to(device).type_as(next(model.parameters())))

    t0 = time.time()

    for path, img, im0s, vid_cap in dataset:
        img = torch.from_numpy(img).to(device)
        img = img.half() if half else img.float()
        img /= 255.0
        if img.ndimension() == 3:
            img = img.unsqueeze(0)

        t1 = time_synchronized()
        pred = model(img, augment=opt.augment)[0]
        pred = non_max_suppression(pred, opt.conf_thres, opt.iou_thres, agnostic=opt.agnostic_nms)
        t2 = time_synchronized()

        for i, det in enumerate(pred):
            if webcam:
                p, s, im0, frame = path[i], '%g: ' % i, im0s[i].copy(), dataset.count
            else:
                p, s, im0, frame = path, '', im0s.copy(), getattr(dataset, 'frame', 0)

            p = Path(p)
            s += '%gx%g ' % img.shape[2:]
            gn = torch.tensor(im0.shape)[[1, 0, 1, 0]]

            if len(det):
                det[:, :4] = scale_coords(img.shape[2:], det[:, :4], im0.shape).round()

                for c in det[:, -1].unique():
                    n = (det[:, -1] == c).sum()
                    s += f"{n} {names[int(c)]}{'s' * (n > 1)}, "

                images = []
                for *xyxy, conf, cls in reversed(det):
                    x1, y1, x2, y2 = xyxy[0], xyxy[1], xyxy[2], xyxy[3]
                    images.append(im0.astype(np.uint8)[int(y1):int(y2), int(x1):int(x2)])

                if images:
                    emotions = detect_emotion(images, show_conf)

                idx = 0
                for *xyxy, conf, cls in reversed(det):
                    if view_img or not nosave:
                        label  = emotions[idx][0]
                        colour = colors[emotions[idx][1]]

                        # --- LOG: stable face id based on position in frame ---
                        face_id = f"face_{idx}"
                        # emotion name without confidence suffix for clean logging
                        emotion_name = label.split(" ")[0] if label else "unknown"
                        logger.update(face_id, emotion_name)

                        idx += 1
                        plot_one_box(xyxy, im0, label=label, color=colour,
                                     line_thickness=opt.line_thickness)

            if view_img:
                display_img = cv2.resize(im0, (im0.shape[1]*2, im0.shape[0]*2))
                cv2.imshow("Emotion Detection", display_img)
                cv2.waitKey(1)

            if not nosave:
                ext = save_path.split(".")[-1]
                if ext in ["mp4", "avi"]:
                    if vid_path != save_path:
                        vid_path = save_path
                        if isinstance(vid_writer, cv2.VideoWriter):
                            vid_writer.release()
                        if vid_cap:
                            fps = vid_cap.get(cv2.CAP_PROP_FPS)
                            w   = int(vid_cap.get(cv2.CAP_PROP_FRAME_WIDTH))
                            h   = int(vid_cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
                        else:
                            fps, w, h = 30, im0.shape[1], im0.shape[0]
                        vid_writer = cv2.VideoWriter(
                            save_path, cv2.VideoWriter_fourcc(*'mp4v'), fps, (w, h))
                    vid_writer.write(im0)
                elif ext in ["bmp","pbm","pgm","ppm","sr","ras",
                             "jpeg","jpg","jpe","jp2","tiff","tif","png"]:
                    cv2.imwrite(save_path, im0)
                else:
                    output_path = os.path.join(save_path, os.path.split(path)[1])
                    create_folder(output_path)
                    cv2.imwrite(output_path, im0)

        if show_fps:
            print(f"FPS: {1/(time.time()-t0):.2f}" + " "*5, end="\r")
            t0 = time.time()

    logger.flush()
    print(f"\n[INFO] Session finished. Log saved to: {log_path}")


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--source',         type=str,   default='0',            help='source (file/folder/stream, 0=webcam)')
    parser.add_argument('--img-size',       type=int,   default=512,            help='inference size (pixels)')
    parser.add_argument('--conf-thres',     type=float, default=0.5,            help='face confidence threshold')
    parser.add_argument('--iou-thres',      type=float, default=0.45,           help='IOU threshold for NMS')
    parser.add_argument('--device',         default='',                         help='cuda device or cpu')
    parser.add_argument('--hide-img',       action='store_true',                help='hide live preview')
    save = parser.add_mutually_exclusive_group()
    save.add_argument('--output-path',      default='output.mp4',               help='save location')
    save.add_argument('--no-save',          action='store_true',                help='do not save output')
    parser.add_argument('--agnostic-nms',   action='store_true',                help='class-agnostic NMS')
    parser.add_argument('--augment',        action='store_true',                help='augmented inference')
    parser.add_argument('--line-thickness', default=2,  type=int,               help='bbox thickness (pixels)')
    parser.add_argument('--hide-conf',      default=False, action='store_true', help='hide confidences')
    parser.add_argument('--show-fps',       default=False, action='store_true', help='print fps to console')
    parser.add_argument('--log-path',       default='emotion_log.json',         help='path for JSON emotion log')
    parser.add_argument('--stable-frames',  default=5,  type=int,               help='frames an emotion must persist before being logged (debounce)')
    opt = parser.parse_args()

    with torch.no_grad():
        detect(opt=opt)