"""
Project 3 — Delivery Drone Simulation.

Flies a multi-stop delivery route. At each delivery point:
  1. Descend to drop altitude
  2. Release the simulated payload
  3. Climb back to cruise altitude
  4. Continue to next stop

Returns home automatically after the last delivery.

Run with the simulator running:

    python -m projects.ch24_delivery.delivery
"""

import asyncio
import time
from mavsdk import System
from mavsdk.action import ActionError

from shared.safety import SafetyMonitor, install_signal_handlers

from projects.ch24_delivery.config import (
    DELIVERIES, CRUISE_ALTITUDE_M, CRUISE_SPEED_M_S,
    DROP_ALTITUDE_M, HOVER_AT_DROP_S,
    LOW_BATTERY_RTL, MAX_FLIGHT_TIME_S, DELIVERY_LOG,
)
from projects.ch24_delivery.payload import SimulatedPayload
from projects.ch24_delivery.logger import DeliveryLogger


async def goto_and_wait(drone, lat, lon, alt_m, speed=CRUISE_SPEED_M_S):
    """Fly to a global position and wait until within 2 meters."""
    from shared.geo import haversine_distance
    await drone.action.set_maximum_speed(speed)
    await drone.action.goto_location(lat, lon, alt_m, float('nan'))
    while True:
        async for pos in drone.telemetry.position():
            d = haversine_distance(
                pos.latitude_deg, pos.longitude_deg, lat, lon
            )
            if d < 2.0:
                return
            break
        await asyncio.sleep(0.5)


async def main():
    drone = System()
    print('Connecting...')
    await drone.connect(system_address='udp://:14540')

    async for state in drone.core.connection_state():
        if state.is_connected:
            break

    async for health in drone.telemetry.health():
        if health.is_global_position_ok and health.is_home_position_ok:
            break

    async for home in drone.telemetry.home():
        home_lat = home.latitude_deg
        home_lon = home.longitude_deg
        home_alt = home.absolute_altitude_m
        break

    monitor = SafetyMonitor(drone, low_battery_threshold=LOW_BATTERY_RTL)
    install_signal_handlers(monitor.shutdown_event)
    monitor_task = asyncio.create_task(monitor.run())

    payload = SimulatedPayload()
    log = DeliveryLogger(DELIVERY_LOG)

    try:
        await drone.action.arm()
        await drone.action.set_takeoff_altitude(CRUISE_ALTITUDE_M)
        await drone.action.takeoff()
    except ActionError as e:
        print(f'Pre-flight failed: {e}')
        return

    async for pos in drone.telemetry.position():
        if pos.relative_altitude_m >= CRUISE_ALTITUDE_M - 1.0:
            break

    start = time.time()
    cruise_abs = home_alt + CRUISE_ALTITUDE_M
    drop_abs = home_alt + DROP_ALTITUDE_M

    for lat, lon, package_id in DELIVERIES:
        if monitor.shutdown_event.is_set():
            print('[DELIVERY] safety abort')
            break
        if time.time() - start > MAX_FLIGHT_TIME_S:
            print('[DELIVERY] time budget exceeded')
            break

        # Pickup is virtual — just record it
        await payload.pickup(package_id)
        log.log(package_id, 'pickup', home_lat, home_lon, CRUISE_ALTITUDE_M)

        # Cruise to delivery point
        print(f'[DELIVERY] cruising to {package_id} '
              f'({lat:.5f}, {lon:.5f})')
        await goto_and_wait(drone, lat, lon, cruise_abs)

        # Descend to drop altitude
        print(f'[DELIVERY] descending to drop altitude')
        await goto_and_wait(drone, lat, lon, drop_abs, speed=2.0)

        # Hover and release
        await asyncio.sleep(1.0)
        await payload.release()
        log.log(package_id, 'release', lat, lon, DROP_ALTITUDE_M)
        await asyncio.sleep(HOVER_AT_DROP_S)

        # Climb back to cruise altitude
        print(f'[DELIVERY] climbing back to cruise')
        await goto_and_wait(drone, lat, lon, cruise_abs, speed=4.0)

    # Return to home and land
    print('[DELIVERY] all deliveries complete; RTL')
    await drone.action.return_to_launch()
    async for in_air in drone.telemetry.in_air():
        if not in_air:
            print('[DELIVERY] landed')
            break

    monitor_task.cancel()
    try:
        await monitor_task
    except asyncio.CancelledError:
        pass

    print(f'Delivery log written to {DELIVERY_LOG}')


if __name__ == '__main__':
    asyncio.run(main())
