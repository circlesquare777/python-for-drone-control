"""
Chapter 12 — Fail-safe demonstration.

Wraps a simple takeoff-and-hover with the SafetyMonitor from
shared/safety.py. Demonstrates how to detect low battery, lost
connection, and operator stop signals, and react with a controlled
landing.

Run with the simulator running:

    python -m chapter12_failsafes.failsafe_demo

Press Ctrl+C while it's hovering to test the operator-stop path.
"""

import asyncio
from mavsdk import System
from mavsdk.action import ActionError

from shared.safety import SafetyMonitor, install_signal_handlers


async def main():
    drone = System()
    await drone.connect(system_address='udp://:14540')

    async for state in drone.core.connection_state():
        if state.is_connected:
            break

    async for health in drone.telemetry.health():
        if health.is_global_position_ok and health.is_home_position_ok:
            break

    monitor = SafetyMonitor(drone, low_battery_threshold=0.30)
    install_signal_handlers(monitor.shutdown_event)

    monitor_task = asyncio.create_task(monitor.run())

    try:
        await drone.action.arm()
        await drone.action.set_takeoff_altitude(5.0)
        await drone.action.takeoff()
    except ActionError as e:
        print(f'Pre-flight failed: {e}')
        return

    async for position in drone.telemetry.position():
        if position.relative_altitude_m >= 4.5:
            break

    # Hover until either timeout (60 s) or safety event
    print('Hovering. Ctrl+C to test operator-stop.')
    try:
        await asyncio.wait_for(
            monitor.shutdown_event.wait(),
            timeout=60.0,
        )
    except asyncio.TimeoutError:
        print('Hover timeout reached. Landing normally.')

    # Whatever caused us to stop, land safely
    print('Initiating landing...')
    try:
        await drone.action.land()
        async for in_air in drone.telemetry.in_air():
            if not in_air:
                break
    except ActionError as e:
        print(f'Landing failed: {e}')

    monitor_task.cancel()
    try:
        await monitor_task
    except asyncio.CancelledError:
        pass


if __name__ == '__main__':
    asyncio.run(main())
