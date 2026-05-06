"""
Chapter 21 — Six-state patrol behavior.

States:
    PATROL       — fly the patrol route
    STOP         — obstacle detected, hold position
    REROUTE      — obstacle persistent, yaw and find new path
    INVESTIGATE  — target detected, break off patrol to follow
    HOVER       — confirmed target, hover near it
    RETURN      — abort and head home (low battery / operator stop)

Drives the patrol behavior described in Figure 21.1.

This script is structured to be runnable against the simulator
with mocked sensor readings (since stock SITL has no rangefinder
or camera). Replace the simulate_*() functions with real telemetry
on hardware.
"""

import asyncio
import random
import time
from mavsdk import System
from mavsdk.offboard import VelocityBodyYawspeed, OffboardError
from mavsdk.action import ActionError

from chapter21_state_machine.context import Context


# Tunables
OBSTACLE_THRESHOLD_M = 5.0
STOP_PERSISTENCE_S = 4.0
INVESTIGATE_LOST_S = 5.0
HOVER_LOST_S = 8.0
LOW_BATTERY = 0.30


def update_sensors(ctx: Context):
    """Stand-in for real sensor reads. Replace on hardware."""
    # Random obstacle detections (rare)
    ctx.obstacle_distance_m = 3.0 if random.random() < 0.005 else 30.0
    # Random target sightings (rare)
    if random.random() < 0.004:
        ctx.target_visible = True
        ctx.last_target_seen_at = time.time()
    else:
        ctx.target_visible = False
    # Battery slowly drains
    ctx.battery_remaining = max(0.0, ctx.battery_remaining - 0.0008)


async def patrol_step(drone, ctx):
    await drone.offboard.set_velocity_body(
        VelocityBodyYawspeed(2.0, 0.0, 0.0, 0.0)
    )
    if ctx.obstacle_distance_m < OBSTACLE_THRESHOLD_M:
        ctx.transition('STOP', 'obstacle close')
    elif ctx.target_visible:
        ctx.transition('INVESTIGATE', 'target spotted')


async def stop_step(drone, ctx):
    await drone.offboard.set_velocity_body(
        VelocityBodyYawspeed(0.0, 0.0, 0.0, 0.0)
    )
    if ctx.obstacle_distance_m >= OBSTACLE_THRESHOLD_M:
        ctx.transition('PATROL', 'path clear')
    elif ctx.time_in_state() > STOP_PERSISTENCE_S:
        ctx.transition('REROUTE', 'obstacle persists')


async def reroute_step(drone, ctx):
    await drone.offboard.set_velocity_body(
        VelocityBodyYawspeed(0.0, 0.0, 0.0, 30.0)
    )
    if ctx.obstacle_distance_m >= OBSTACLE_THRESHOLD_M:
        ctx.transition('PATROL', 'path clear')


async def investigate_step(drone, ctx):
    # Move toward target. Stand-in: just hover and watch
    await drone.offboard.set_velocity_body(
        VelocityBodyYawspeed(1.0, 0.0, 0.0, 0.0)
    )
    if ctx.target_visible:
        # Reset the lose-timer on each sighting
        if ctx.time_in_state() > 3.0:
            ctx.transition('HOVER', 'target stays in sight')
    elif time.time() - ctx.last_target_seen_at > INVESTIGATE_LOST_S:
        ctx.transition('PATROL', 'target lost')


async def hover_step(drone, ctx):
    await drone.offboard.set_velocity_body(
        VelocityBodyYawspeed(0.0, 0.0, 0.0, 0.0)
    )
    if not ctx.target_visible \
       and time.time() - ctx.last_target_seen_at > HOVER_LOST_S:
        ctx.transition('PATROL', 'target gone')


async def return_step(drone, ctx):
    # Issue RTL and exit the loop
    await drone.action.return_to_launch()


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

    ctx = Context()
    ctx.transition('PATROL', 'mission start')

    handlers = {
        'PATROL': patrol_step,
        'STOP': stop_step,
        'REROUTE': reroute_step,
        'INVESTIGATE': investigate_step,
        'HOVER': hover_step,
        'RETURN': return_step,
    }

    end_at = time.time() + 60.0  # 60-second demo
    while time.time() < end_at and ctx.current_state != 'RETURN':
        update_sensors(ctx)

        # Global override: low battery or operator stop → RETURN
        if (ctx.battery_remaining < LOW_BATTERY
                or ctx.operator_stop):
            ctx.transition('RETURN', 'low battery / operator command')
            await return_step(drone, ctx)
            break

        handler = handlers[ctx.current_state]
        await handler(drone, ctx)
        await asyncio.sleep(0.1)

    print(f'\nFinal state: {ctx.current_state}')
    print(f'Transitions: {len(ctx.transitions)}')
    if ctx.current_state != 'RETURN':
        await drone.offboard.set_velocity_body(
            VelocityBodyYawspeed(0.0, 0.0, 0.0, 0.0)
        )
        await drone.offboard.stop()
        await drone.action.land()


if __name__ == '__main__':
    asyncio.run(main())
