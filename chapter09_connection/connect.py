"""
Chapter 9 — Your first MAVSDK connection.

The simplest possible script that talks to PX4 SITL. Connects,
waits for the simulator to confirm the link, and exits.

Run with PX4 SITL running on UDP 14540:

    python -m chapter09_connection.connect

Expected output:
    Waiting for drone to connect...
    Connected!
    Connection check complete.

If this script hangs or fails, see Appendix B's "MAVSDK
Connection Issues" section before moving on.
"""

import asyncio
from mavsdk import System


async def main():
    drone = System()
    print('Waiting for drone to connect...')
    await drone.connect(system_address='udp://:14540')

    async for state in drone.core.connection_state():
        if state.is_connected:
            print('Connected!')
            break

    print('Connection check complete.')


if __name__ == '__main__':
    asyncio.run(main())
