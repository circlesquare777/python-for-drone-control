"""CSV log of delivery events."""

import csv
import os
from datetime import datetime, timezone


class DeliveryLogger:
    def __init__(self, path):
        self.path = path
        self._needs_header = not os.path.exists(path)

    def log(self, package_id, event, lat, lon, alt_m):
        ts = datetime.now(timezone.utc).isoformat(timespec='seconds')
        with open(self.path, 'a', newline='') as f:
            w = csv.writer(f)
            if self._needs_header:
                w.writerow([
                    'utc_timestamp', 'package_id', 'event',
                    'latitude', 'longitude', 'altitude_m',
                ])
                self._needs_header = False
            w.writerow([
                ts, package_id, event,
                f'{lat:.6f}', f'{lon:.6f}', f'{alt_m:.2f}',
            ])
