"""
Chapter 11 — Velocity control in body frame.

Sends velocity setpoints relative to the drone's body (forward,
right, down, yaw rate). This is the form follow-me uses in
Chapter 19.
"""

import asyncio
from mavsdk import System
from mavsdk.offboard import VelocityBodyYawspeed, OffboardError
from mavsdk.action import ActionError


async def main():
    drone = System()
    await drone.connect(system_address='udp://:14540')

    async for state in drone.core.connection_state():
        if state.is_connected:
            break

    async for health in drone.telemetry.health():
        if health.is_global_position_ok and health.is_home_position_ok:
            break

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

    # Hold position briefly with zero velocity setpoint
    await drone.offboard.set_velocity_body(
        VelocityBodyYawspeed(0.0, 0.0, 0.0, 0.0)
    )

    try:
        await drone.offboard.start()
    except OffboardError as e:
        print(f'Could not enter offboard: {e}')
        await drone.action.land()
        return

    # Move forward 5 m/s for 4 seconds
    print('Forward...')
    await drone.offboard.set_velocity_body(
        VelocityBodyYawspeed(5.0, 0.0, 0.0, 0.0)
    )
    await asyncio.sleep(4)

    # Stop
    await drone.offboard.set_velocity_body(
        VelocityBodyYawspeed(0.0, 0.0, 0.0, 0.0)
    )
    await asyncio.sleep(2)

    # Yaw right (clockwise viewed from above) at 30 deg/sec
    print('Yaw right...')
    await drone.offboard.set_velocity_body(
        VelocityBodyYawspeed(0.0, 0.0, 0.0, 30.0)
    )
    await asyncio.sleep(3)

    # Stop and land
    await drone.offboard.set_velocity_body(
        VelocityBodyYawspeed(0.0, 0.0, 0.0, 0.0)
    )
    await drone.offboard.stop()
    await drone.action.land()


if __name__ == '__main__':
    asyncio.run(main())
