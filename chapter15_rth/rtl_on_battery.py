"""
Chapter 15 — Return to launch on low battery.

Hovers at altitude. When the battery drops below a configurable
threshold, automatically issues return-to-launch.

Run with the simulator running:

    python -m chapter15_rth.rtl_on_battery
"""

import asyncio
from mavsdk import System
from mavsdk.action import ActionError


# Trigger RTL when battery drops below this fraction
BATTERY_RTL_THRESHOLD = 0.30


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
        await drone.action.set_takeoff_altitude(20.0)
        await drone.action.takeoff()
    except ActionError as e:
        print(f'Pre-flight failed: {e}')
        return

    async for position in drone.telemetry.position():
        if position.relative_altitude_m >= 18.0:
            break

    print('Hovering. Watching battery...')
    rtl_triggered = False
    async for battery in drone.telemetry.battery():
        pct = battery.remaining_percent
        print(f'  battery: {pct:.0%}')
        if pct < BATTERY_RTL_THRESHOLD and not rtl_triggered:
            print('Battery low. Returning to launch.')
            await drone.action.return_to_launch()
            rtl_triggered = True

        if rtl_triggered:
            # Wait for landing
            async for in_air in drone.telemetry.in_air():
                if not in_air:
                    print('Landed safely.')
                    return


if __name__ == '__main__':
    asyncio.run(main())
