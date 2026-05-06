"""
Stable target locking for vision-based follow-me.

Introduced in Chapter 19. The naive approach to "follow whichever
person YOLO sees" causes the drone to switch subjects constantly
when multiple people appear. The TargetPicker solves this by
locking onto a track ID on first sighting and then following only
that track until it disappears for a configurable timeout.

Used by Chapter 19's follow-me script and Chapter 22's patrol
drone investigation behavior.
"""

from __future__ import annotations
import time
from dataclasses import dataclass
from typing import Optional


@dataclass
class Track:
    """One detection from YOLO's tracker."""
    track_id: int
    cls_name: str
    confidence: float
    bbox: tuple  # (x1, y1, x2, y2) in image pixels

    @property
    def center(self) -> tuple:
        x1, y1, x2, y2 = self.bbox
        return ((x1 + x2) / 2, (y1 + y2) / 2)

    @property
    def area(self) -> float:
        x1, y1, x2, y2 = self.bbox
        return (x2 - x1) * (y2 - y1)


class TargetPicker:
    """Locks onto the largest detection on first sight, then follows
    that specific track ID until it disappears for `lose_timeout`
    seconds. Then reacquires.
    """

    def __init__(
        self,
        target_class: str = 'person',
        min_confidence: float = 0.45,
        lose_timeout: float = 2.0,
    ):
        self.target_class = target_class
        self.min_confidence = min_confidence
        self.lose_timeout = lose_timeout
        self._locked_id: Optional[int] = None
        self._last_seen: float = 0.0

    def update(self, tracks: list[Track]) -> Optional[Track]:
        """Given the current frame's tracks, return the track we
        should follow (or None if no valid target).
        """
        # Filter to valid tracks of the target class
        valid = [
            t for t in tracks
            if t.cls_name == self.target_class
            and t.confidence >= self.min_confidence
        ]

        # If we have a lock, prefer the locked track
        if self._locked_id is not None:
            for t in valid:
                if t.track_id == self._locked_id:
                    self._last_seen = time.time()
                    return t

            # Lost — has timeout passed?
            if time.time() - self._last_seen > self.lose_timeout:
                self._locked_id = None
                # Fall through to reacquire
            else:
                # Still within grace period; report no target
                return None

        # No lock; pick the largest valid track
        if valid:
            best = max(valid, key=lambda t: t.area)
            self._locked_id = best.track_id
            self._last_seen = time.time()
            return best

        return None

    @property
    def locked_id(self) -> Optional[int]:
        return self._locked_id

    def release(self) -> None:
        """Force the picker to forget its current target."""
        self._locked_id = None
        self._last_seen = 0.0
