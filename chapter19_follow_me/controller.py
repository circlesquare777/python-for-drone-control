"""
Chapter 19 — Proportional controller for vision-based follow-me.

Converts pixel offsets (dx, dy) from frame center into yaw rate and
vertical velocity setpoints. Conservative gains; tune up for
responsiveness, down for stability.
"""

from dataclasses import dataclass


@dataclass
class FollowCommand:
    forward_m_s: float
    yaw_rate_deg_s: float
    down_m_s: float


class FollowController:
    """Pure-logic controller. No drone, no async. Easy to test."""

    def __init__(
        self,
        cruise_forward: float = 1.5,
        yaw_gain: float = 0.06,
        z_gain: float = 0.005,
        deadzone_px: int = 30,
    ):
        self.cruise_forward = cruise_forward
        self.yaw_gain = yaw_gain
        self.z_gain = z_gain
        self.deadzone_px = deadzone_px

    def compute(
        self,
        dx_px: float, dy_px: float,
    ) -> FollowCommand:
        # Yaw: positive dx (target right of center) → yaw right (positive)
        if abs(dx_px) < self.deadzone_px:
            yaw_rate = 0.0
        else:
            yaw_rate = self.yaw_gain * dx_px

        # Vertical: positive dy (target below center in image coords)
        # → drone should descend (positive down velocity)
        if abs(dy_px) < self.deadzone_px:
            down = 0.0
        else:
            down = self.z_gain * dy_px

        return FollowCommand(
            forward_m_s=self.cruise_forward,
            yaw_rate_deg_s=yaw_rate,
            down_m_s=down,
        )
