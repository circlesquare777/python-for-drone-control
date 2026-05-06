"""YOLO11-based detector wrapped to fit the patrol pipeline."""

from typing import Optional
from ultralytics import YOLO


class Detector:
    def __init__(self, target_class: str = 'person',
                 min_confidence: float = 0.55):
        self.model = YOLO('yolo11n.pt')
        self.target_class = target_class
        self.min_confidence = min_confidence

    def find_targets(self, frame) -> list[dict]:
        """Returns a list of dicts with class, confidence, bbox, area."""
        results = self.model(frame, classes=[0], verbose=False)
        out = []
        for r in results:
            for box in r.boxes:
                conf = float(box.conf[0])
                if conf < self.min_confidence:
                    continue
                cls_id = int(box.cls[0])
                cls_name = r.names[cls_id]
                if cls_name != self.target_class:
                    continue
                x1, y1, x2, y2 = (float(v) for v in box.xyxy[0])
                out.append({
                    'class': cls_name,
                    'confidence': conf,
                    'bbox': (x1, y1, x2, y2),
                    'area': (x2 - x1) * (y2 - y1),
                })
        return out
