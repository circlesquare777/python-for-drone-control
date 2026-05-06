"""
Chapter 11 — Position-based offboard control: fly a square.

Uses MAVSDK's offboard mode with PositionNedYaw setpoints to fly a
50 m square at 5 m altitude.

CRITICAL: NED has Z pointing DOWN. To fly at 5 m above takeoff,
Z must be -5.0, not +5.0. See Chapter 11's NED diagram.

Run with the simulator running:

    python -m chapter11_movement.square_offboard
"""

import asyncio
from mavsdk import System
from mavsdk.offboard import PositionNedYaw, OffboardError
from mavsdk.action import ActionError


async def main():
    drone = System()
    print('Connecting...')
    await drone.connect(system_address='udp://:14540')

    async for state in drone.core.connection_state():
        if state.is_connected:
            break

    async for health in drone.telemetry.health():
        if (health.is_global_position_ok
                and health.is_home_position_ok):
            break

    # Arm and takeoff
    try:
        await drone.action.arm()
        await drone.action.set_takeoff_altitude(5.0)
        await drone.action.takeoff()
    except ActionError as e:
        print(f'Pre-flight failed: {e}')
        return

    # Wait to reach altitude
    async for position in drone.telemetry.position():
        if position.relative_altitude_m >= 4.5:
            break

    # Send an initial setpoint BEFORE entering offboard mode.
    # PX4 refuses offboard if no setpoint stream exists.
    await drone.offboard.set_position_ned(
        PositionNedYaw(0.0, 0.0, -5.0, 0.0)
    )

    try:
        await drone.offboard.start()
        print('Offboard mode active.')
    except OffboardError as e:
        print(f'Could not enter offboard mode: {e}')
        await drone.action.land()
        return

    # Fly a 50 m square. Z = -5.0 means 5 m up.
    corners = [
        (0.0, 0.0),    # start
        (50.0, 0.0),   # north 50 m
        (50.0, 50.0),  # east 50 m
        (0.0, 50.0),   # south 50 m
        (0.0, 0.0),    # back to start
    ]

    for north, east in corners:
        print(f'  fly to N={north:.0f}, E={east:.0f}')
        await drone.offboard.set_position_ned(
            PositionNedYaw(north, east, -5.0, 0.0)
        )
        await asyncio.sleep(8)

    # Stop offboard, land
    await drone.offboard.stop()
    print('Offboard stopped. Landing...')
    await drone.action.land()

    async for in_air in drone.telemetry.in_air():
        if not in_air:
            print('Landed.')
            break


if __name__ == '__main__':
    asyncio.run(main())
