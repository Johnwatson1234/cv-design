import time
import cv2
import numpy as np
from datetime import datetime

from PyQt6.QtCore import QThread, pyqtSignal
from PyQt6.QtGui import QImage

from ultralytics import YOLO

import config


class PreloaderThread(QThread):
    def run(self):
        # Preload Teacher Model
        if config.TEACHER_MODEL_PATH not in config.PRELOADED_MODELS:
            try:
                model = YOLO(config.TEACHER_MODEL_PATH)
                config.PRELOADED_MODELS[config.TEACHER_MODEL_PATH] = model
            except Exception as e:
                print(f"Failed to preload teacher model: {e}")

        # Preload Student Model
        if config.STUDENT_MODEL_PATH not in config.PRELOADED_MODELS:
            try:
                model = YOLO(config.STUDENT_MODEL_PATH)
                config.PRELOADED_MODELS[config.STUDENT_MODEL_PATH] = model
            except Exception as e:
                print(f"Failed to preload student model: {e}")


class VideoThread(QThread):
    change_display_signal = pyqtSignal(QImage)
    change_heatmap_signal = pyqtSignal(QImage)
    stats_signal = pyqtSignal(dict)

    def __init__(self, model_path, action_map, video_source):
        super().__init__()
        self._run_flag = True
        self.model_path = model_path
        self.action_map = action_map
        self.video_source = video_source
        self.pending_source = None
        self.id_counter = 0
        self.heatmap_accumulator = None
        self.model = None

    def update_source(self, source):
        self.pending_source = source

    def run(self):
        # Load model in thread (prefer preloaded)
        if self.model is None:
            if self.model_path in config.PRELOADED_MODELS:
                self.model = config.PRELOADED_MODELS[self.model_path]
            else:
                try:
                    self.model = YOLO(self.model_path)
                except Exception as e:
                    print(f"Error loading model {self.model_path}: {e}")
                    self.model = YOLO("yolov8n.pt")

        self._run_flag = True
        cap = cv2.VideoCapture(self.video_source)

        while self._run_flag:
            if self.pending_source is not None:
                cap.release()
                self.video_source = self.pending_source
                cap = cv2.VideoCapture(self.video_source)
                self.pending_source = None
                self.heatmap_accumulator = None

            ret, frame = cap.read()
            if not ret:
                if self.pending_source is None:
                    cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                    time.sleep(0.1)
                continue

            results = self.model(frame, verbose=False)[0]

            detections = []
            stats = {k: 0 for k in self.action_map.keys()}
            stats["total"] = 0

            annotated_frame = frame.copy()

            # Heatmap compute on small frame
            small_frame = cv2.resize(frame, (320, 180))
            h_hm, w_hm = small_frame.shape[:2]

            if self.heatmap_accumulator is None:
                self.heatmap_accumulator = np.zeros((h_hm, w_hm), dtype=np.float32)

            self.heatmap_accumulator *= 0.92

            if results.boxes:
                for box in results.boxes:
                    x1, y1, x2, y2 = map(int, box.xyxy[0])
                    conf = float(box.conf[0])
                    cls_id = int(box.cls[0])
                    cls_name = results.names[cls_id]
                    name_lower = cls_name.lower()

                    action_label = cls_name
                    color = (100, 100, 100)

                    matched_key = None
                    for key, display_name in self.action_map.items():
                        if key in name_lower:
                            matched_key = key
                            action_label = display_name
                            break

                    if matched_key:
                        stats[matched_key] += 1
                        if "hand" in matched_key:
                            color = (0, 255, 0)
                        elif "read" in matched_key:
                            color = (255, 0, 0)
                        elif "writ" in matched_key:
                            color = (0, 165, 255)
                        elif "interact" in matched_key:
                            color = (255, 255, 0)
                        elif "guide" in matched_key:
                            color = (255, 0, 255)
                        else:
                            color = (200, 200, 200)

                    detections.append({
                        "id": self.id_counter,
                        "cls": cls_name,
                        "conf": conf,
                        "action": action_label,
                        "bbox": [x1, y1, x2, y2],
                        "center": ((x1 + x2) / 2, (y1 + y2) / 2),
                        "color": color
                    })
                    self.id_counter = (self.id_counter + 1) % 10000

                    # Draw bbox
                    cv2.rectangle(annotated_frame, (x1, y1), (x2, y2), color, 2)
                    label_text = f"{action_label} {conf:.2f}"
                    (w_text, _h_text), _ = cv2.getTextSize(label_text, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 1)
                    cv2.rectangle(annotated_frame, (x1, y1 - 20), (x1 + w_text, y1), color, -1)
                    cv2.putText(
                        annotated_frame, label_text, (x1, y1 - 5),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1
                    )

                    # Heatmap point (exclude static objects)
                    if "screen" not in name_lower and "board" not in name_lower:
                        cx = (x1 + x2) / 2
                        cy = (y1 + y2) / 2
                        orig_h, orig_w = frame.shape[:2]

                        jx = int(cx * (w_hm / orig_w))
                        jy = int(cy * (h_hm / orig_h))
                        if 0 <= jx < w_hm and 0 <= jy < h_hm:
                            cv2.circle(self.heatmap_accumulator, (jx, jy), 8, (25.0), -1)

            stats["total"] = len(detections)

            np.clip(self.heatmap_accumulator, 0, 255, out=self.heatmap_accumulator)

            display_map = self.heatmap_accumulator.copy()
            display_map = cv2.GaussianBlur(display_map, (31, 31), 0)
            heatmap_norm = cv2.normalize(display_map, None, 0, 255, cv2.NORM_MINMAX)
            heatmap_norm = np.uint8(heatmap_norm)
            heatmap_color = cv2.applyColorMap(heatmap_norm, cv2.COLORMAP_JET)

            dark_frame = cv2.addWeighted(small_frame, 0.4, np.zeros_like(small_frame), 0, 0)
            mask = heatmap_norm > 10
            blended = cv2.addWeighted(dark_frame, 0.5, heatmap_color, 0.5, 0)
            combined = dark_frame.copy()
            combined[mask] = blended[mask]

            rgb_hm = cv2.cvtColor(combined, cv2.COLOR_BGR2RGB)
            qt_hm = QImage(rgb_hm.data, w_hm, h_hm, w_hm * 3, QImage.Format.Format_RGB888).copy()
            self.change_heatmap_signal.emit(qt_hm)

            # Main display
            disp_h, disp_w = annotated_frame.shape[:2]
            if disp_w > 1280:
                annotated_frame = cv2.resize(annotated_frame, (1280, 720))

            rgb_main = cv2.cvtColor(annotated_frame, cv2.COLOR_BGR2RGB)
            h_main, w_main, _ch = rgb_main.shape
            qt_main = QImage(rgb_main.data, w_main, h_main, w_main * 3, QImage.Format.Format_RGB888).copy()
            self.change_display_signal.emit(qt_main)

            self.stats_signal.emit({
                "stats": stats,
                "detections": detections,
                "timestamp": datetime.now().strftime("%H:%M:%S")
            })

            time.sleep(0.03)

        cap.release()

    def stop(self):
        self._run_flag = False
        self.wait()