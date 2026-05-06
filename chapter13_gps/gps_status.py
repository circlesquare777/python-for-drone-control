"""
Chapter 13 — GPS status and quality.

Reads GPS info from the autopilot and prints satellite count and
fix quality. Use this before any mission to confirm the drone has
acquired enough satellites for safe autonomous flight.

Run with the simulator running:

    python -m chapter13_gps.gps_status
"""

import asyncio
from mavsdk import System


async def main():
    drone = System()
    await drone.connect(system_address='udp://:14540')

    async for state in drone.core.connection_state():
        if state.is_connected:
            break

    print('Reading GPS info (Ctrl+C to stop)...\n')
    async for gps_info in drone.telemetry.gps_info():
        print(
            f'satellites={gps_info.num_satellites:2d}  '
            f'fix_type={gps_info.fix_type}'
        )


if __name__ == '__main__':
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print('\nStopped.')
