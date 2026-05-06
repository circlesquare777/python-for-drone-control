"""
Safety primitives for drone scripts.

Introduced in Chapter 12. Provides:

  - SafetyMonitor: watches battery, connection, and operator-stop
    signals concurrently. Triggers a controlled landing on any
    failure condition.
  - install_signal_handlers: translates Ctrl+C and SIGTERM into a
    graceful shutdown event instead of a hard kill that leaves
    the drone hovering.

Use these in every script that commands real flight. The simulator
forgives mistakes; physics does not.
"""

from __future__ import annotations
import asyncio
import signal
from dataclasses import dataclass


@dataclass
class SafetyEvent:
    """A single safety event reported by the monitor."""
    kind: str       # 'battery_low', 'disconnected', 'operator_stop'
    detail: str     # human-readable description


class SafetyMonitor:
    """Coroutine-based monitor that watches multiple safety signals
    concurrently and exposes a single shutdown event.

    Usage:

        monitor = SafetyMonitor(drone, low_battery_threshold=0.30)
        monitor_task = asyncio.create_task(monitor.run())

        # ... fly the mission ...
        if monitor.shutdown_event.is_set():
            await drone.action.return_to_launch()
    """

    def __init__(
        self,
        drone,
        low_battery_threshold: float = 0.30,
    ):
        self.drone = drone
        self.low_battery_threshold = low_battery_threshold
        self.shutdown_event = asyncio.Event()
        self.last_event: SafetyEvent | None = None

    async def run(self) -> None:
        """Run all monitor coroutines concurrently. Exits when the
        shutdown event fires."""
        await asyncio.gather(
            self._watch_battery(),
            self._watch_connection(),
            self._watch_shutdown(),
        )

    async def _watch_battery(self) -> None:
        async for battery in self.drone.telemetry.battery():
            if self.shutdown_event.is_set():
                return
            if battery.remaining_percent < self.low_battery_threshold:
                self._trigger(SafetyEvent(
                    kind='battery_low',
                    detail=f'battery at {battery.remaining_percent:.0%}',
                ))
                return

    async def _watch_connection(self) -> None:
        async for connected in self.drone.core.connection_state():
            if self.shutdown_event.is_set():
                return
            if not connected.is_connected:
                self._trigger(SafetyEvent(
                    kind='disconnected',
                    detail='connection to autopilot lost',
                ))
                return

    async def _watch_shutdown(self) -> None:
        # Just waits; shutdown_event is set externally by the signal
        # handler installed via install_signal_handlers.
        await self.shutdown_event.wait()

    def _trigger(self, event: SafetyEvent) -> None:
        if self.last_event is None:
            self.last_event = event
            print(f'[SAFETY] {event.kind}: {event.detail}')
            self.shutdown_event.set()


def install_signal_handlers(shutdown_event: asyncio.Event) -> None:
    """Install handlers so Ctrl+C and SIGTERM set the shutdown event
    instead of killing the process. The script can then trigger a
    controlled landing.
    """
    loop = asyncio.get_event_loop()

    def handler(signum):
        signame = signal.Signals(signum).name
        print(f'\n[SAFETY] received {signame}, requesting shutdown')
        shutdown_event.set()

    for sig in (signal.SIGINT, signal.SIGTERM):
        try:
            loop.add_signal_handler(sig, handler, sig)
        except NotImplementedError:
            # add_signal_handler is not implemented on Windows.
            # Fall back to the default signal module — works for
            # SIGINT, raises KeyboardInterrupt which scripts must
            # then catch.
            signal.signal(sig, lambda s, f: handler(s))
