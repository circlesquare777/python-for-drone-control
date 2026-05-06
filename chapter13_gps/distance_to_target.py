"""
Chapter 13 — Distance and bearing to a target GPS coordinate.

Streams the drone's position and prints distance + bearing to a
hard-coded target. Uses shared.geo for the math.

Edit TARGET_LAT / TARGET_LON below for your simulator location.
"""

import asyncio
from mavsdk import System

from shared.geo import haversine_distance, bearing


# Default PX4 SITL home (Zurich-Irchel). Edit if your sim is elsewhere.
TARGET_LAT = 47.397800
TARGET_LON = 8.546000


async def main():
    drone = System()
    await drone.connect(system_address='udp://:14540')

    async for state in drone.core.connection_state():
        if state.is_connected:
            break

    print(f'Target: {TARGET_LAT:.6f}, {TARGET_LON:.6f}\n')
    async for position in drone.telemetry.position():
        d = haversine_distance(
            position.latitude_deg, position.longitude_deg,
            TARGET_LAT, TARGET_LON,
        )
        b = bearing(
            position.latitude_deg, position.longitude_deg,
            TARGET_LAT, TARGET_LON,
        )
        print(f'distance={d:7.1f} m  bearing={b:6.1f}°')


if __name__ == '__main__':
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print('\nStopped.')
