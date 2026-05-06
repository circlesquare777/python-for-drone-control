"""
Chapter 10 — Your first flight with code.

Arms the drone, takes off to 5 meters, hovers for 5 seconds, lands.
The "Wow Moment" of the book — the first script that produces a
physical effect (or a visible simulator effect) from your code.

Run with PX4 SITL running:

    python -m chapter10_takeoff.first_flight
"""

import asyncio
from mavsdk import System
from mavsdk.action import ActionError


async def main():
    drone = System()
    print('Connecting...')
    await drone.connect(system_address='udp://:14540')

    async for state in drone.core.connection_state():
        if state.is_connected:
            print('Connected.')
            break

    # Wait for global position estimate and home position to be valid
    print('Waiting for GPS and home position...')
    async for health in drone.telemetry.health():
        if (health.is_global_position_ok
                and health.is_home_position_ok):
            print('Position OK. Ready to fly.')
            break

    # Arm — this is the moment the drone becomes "live"
    try:
        print('Arming...')
        await drone.action.arm()
        print('Drone armed.')
    except ActionError as e:
        print(f'Arming failed: {e}')
        return

    # Takeoff
    print('Setting takeoff altitude to 5 m...')
    await drone.action.set_takeoff_altitude(5.0)

    print('Taking off...')
    await drone.action.takeoff()

    # Wait until we reach altitude (use 4.5 not 5.0 — settling)
    print('Climbing to target altitude...')
    async for position in drone.telemetry.position():
        print(f'  Altitude: {position.relative_altitude_m:.1f} m')
        if position.relative_altitude_m >= 4.5:
            print('Reached target altitude. Hovering.')
            break

    # Hover briefly
    print('Hovering for 5 seconds...')
    await asyncio.sleep(5)

    # Land
    print('Landing...')
    await drone.action.land()

    # Wait for touchdown
    print('Waiting for touchdown...')
    async for in_air in drone.telemetry.in_air():
        if not in_air:
            print('Drone has landed.')
            break

    print('Flight complete.')


if __name__ == '__main__':
    asyncio.run(main())
