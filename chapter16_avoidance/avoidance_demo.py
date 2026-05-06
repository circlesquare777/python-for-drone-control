"""
Chapter 16 — Three-state obstacle avoidance.

A simple state machine that flies forward, stops when an obstacle
is detected within a threshold distance, and reroutes around it
once the obstacle persists long enough to confirm it isn't a
sensor glitch.

States:
    CRUISE   — fly forward at cruise speed
    STOP     — hold position; check whether obstacle is real
    REROUTE  — yaw 30° and resume cruise

For demonstration, this script simulates distance-sensor readings
since stock SITL does not include a forward-facing rangefinder.
Replace simulate_distance_m() with real telemetry on hardware.
"""

import asyncio
import random
from enum import Enum
from mavsdk import System
from mavsdk.offboard import VelocityBodyYawspeed, OffboardError
from mavsdk.action import ActionError


CRUISE_SPEED_M_S = 3.0
OBSTACLE_THRESHOLD_M = 5.0
PERSISTENCE_S = 1.5
REROUTE_YAW_DEG_S = 30.0


class State(Enum):
    CRUISE = 'CRUISE'
    STOP = 'STOP'
    REROUTE = 'REROUTE'


def simulate_distance_m() -> float:
    """Pretend distance reading. Periodically reports a near obstacle."""
    if random.random() < 0.02:
        return 3.5  # close obstacle
    return 20.0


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
        await drone.action.set_takeoff_altitude(8.0)
        await drone.action.takeoff()
    except ActionError as e:
        print(f'Pre-flight failed: {e}')
        return

    async for position in drone.telemetry.position():
        if position.relative_altitude_m >= 7.0:
            break

    await drone.offboard.set_velocity_body(
        VelocityBodyYawspeed(0.0, 0.0, 0.0, 0.0)
    )
    try:
        await drone.offboard.start()
    except OffboardError as e:
        print(f'Offboard failed: {e}')
        await drone.action.land()
        return

    # State machine loop
    state = State.CRUISE
    stop_began_at = 0.0
    reroute_began_at = 0.0
    loop_start = asyncio.get_event_loop().time()
    end_at = loop_start + 30.0  # demo runs 30 seconds

    while asyncio.get_event_loop().time() < end_at:
        now = asyncio.get_event_loop().time()
        distance = simulate_distance_m()

        if state == State.CRUISE:
            if distance < OBSTACLE_THRESHOLD_M:
                print(f'[{now-loop_start:5.1f}s] obstacle at {distance:.1f}m → STOP')
                state = State.STOP
                stop_began_at = now
                await drone.offboard.set_velocity_body(
                    VelocityBodyYawspeed(0.0, 0.0, 0.0, 0.0)
                )
            else:
                await drone.offboard.set_velocity_body(
                    VelocityBodyYawspeed(CRUISE_SPEED_M_S, 0.0, 0.0, 0.0)
                )

        elif state == State.STOP:
            if distance >= OBSTACLE_THRESHOLD_M:
                print(f'[{now-loop_start:5.1f}s] path clear → CRUISE')
                state = State.CRUISE
            elif now - stop_began_at > PERSISTENCE_S:
                print(f'[{now-loop_start:5.1f}s] obstacle persists → REROUTE')
                state = State.REROUTE
                reroute_began_at = now

        elif state == State.REROUTE:
            await drone.offboard.set_velocity_body(
                VelocityBodyYawspeed(0.0, 0.0, 0.0, REROUTE_YAW_DEG_S)
            )
            if now - reroute_began_at > 1.0:
                print(f'[{now-loop_start:5.1f}s] rerouted → CRUISE')
                state = State.CRUISE
                await drone.offboard.set_velocity_body(
                    VelocityBodyYawspeed(0.0, 0.0, 0.0, 0.0)
                )

        await asyncio.sleep(0.1)

    await drone.offboard.set_velocity_body(
        VelocityBodyYawspeed(0.0, 0.0, 0.0, 0.0)
    )
    await drone.offboard.stop()
    await drone.action.land()


if __name__ == '__main__':
    asyncio.run(main())
