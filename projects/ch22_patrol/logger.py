"""CSV logger for detections during patrol missions."""

import csv
import os
import time
from datetime import datetime, timezone


class DetectionLogger:
    """Append-only CSV log of every confirmed detection.

    Columns:
        utc_timestamp, latitude, longitude, altitude_m,
        class, confidence, bbox_area_px
    """

    def __init__(self, path: str):
        self.path = path
        self._needs_header = not os.path.exists(path)

    def log(self, lat: float, lon: float, alt_m: float,
            cls_name: str, confidence: float, area_px: float):
        with open(self.path, 'a', newline='') as f:
            w = csv.writer(f)
            if self._needs_header:
                w.writerow([
                    'utc_timestamp', 'latitude', 'longitude',
                    'altitude_m', 'class', 'confidence', 'bbox_area_px',
                ])
                self._needs_header = False
            ts = datetime.now(timezone.utc).isoformat(timespec='seconds')
            w.writerow([
                ts, f'{lat:.6f}', f'{lon:.6f}', f'{alt_m:.2f}',
                cls_name, f'{confidence:.3f}', f'{area_px:.0f}',
            ])
