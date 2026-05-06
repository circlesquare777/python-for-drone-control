"""
Chapter 21 — Context object holding shared state across all
state-machine handlers.
"""

import time
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class Context:
    # Sensors
    obstacle_distance_m: float = 100.0
    target_visible: bool = False
    last_target_seen_at: float = 0.0
    battery_remaining: float = 1.0
    operator_stop: bool = False

    # State tracking
    current_state: str = 'PATROL'
    state_entered_at: float = field(default_factory=time.time)

    # Logging
    transitions: list = field(default_factory=list)

    def transition(self, new_state: str, reason: str = ''):
        now = time.time()
        self.transitions.append({
            'from': self.current_state,
            'to': new_state,
            'reason': reason,
            'at': now,
        })
        print(f'[{now:.1f}] {self.current_state} → {new_state}  ({reason})')
        self.current_state = new_state
        self.state_entered_at = now

    def time_in_state(self) -> float:
        return time.time() - self.state_entered_at
