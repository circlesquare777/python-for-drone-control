"""
Chapter 9 — Live telemetry monitor.

Connects to PX4 SITL and prints position, battery, and flight mode
in real time. The first script that confirms your full toolchain is
working end-to-end.

Run with the simulator running:

    python -m chapter09_connection.monitor

Press Ctrl+C to stop.
"""

import asyncio
from mavsdk import System


async def print_position(drone):
    async for position in drone.telemetry.position():
        print(
            f'[POSITION] '
            f'lat={position.latitude_deg:.6f}, '
            f'lon={position.longitude_deg:.6f}, '
            f'alt={position.relative_altitude_m:.2f} m'
        )


async def print_battery(drone):
    async for battery in drone.telemetry.battery():
        print(
            f'[BATTERY]  '
            f'voltage={battery.voltage_v:.2f} V, '
            f'remaining={battery.remaining_percent:.0%}'
        )


async def print_flight_mode(drone):
    async for flight_mode in drone.telemetry.flight_mode():
        print(f'[MODE]     {flight_mode}')


async def main():
    drone = System()
    print('Connecting...')
    await drone.connect(system_address='udp://:14540')

    async for state in drone.core.connection_state():
        if state.is_connected:
            print('Connected.\n')
            break

    # Run all three telemetry streams concurrently
    try:
        await asyncio.gather(
            print_position(drone),
            print_battery(drone),
            print_flight_mode(drone),
        )
    except asyncio.CancelledError:
        pass


if __name__ == '__main__':
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print('\nStopped.')
