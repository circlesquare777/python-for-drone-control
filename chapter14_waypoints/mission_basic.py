"""
Chapter 14 — Multi-waypoint mission with the Mission API.

Uploads a 4-waypoint mission relative to the takeoff point and
runs it autonomously. The drone returns to home automatically when
the mission completes.

Run with the simulator running:

    python -m chapter14_waypoints.mission_basic
"""

import asyncio
from mavsdk import System
from mavsdk.mission import MissionItem, MissionPlan
from mavsdk.action import ActionError

from shared.geo import offset_position


async def main():
    drone = System()
    await drone.connect(system_address='udp://:14540')

    async for state in drone.core.connection_state():
        if state.is_connected:
            break

    async for health in drone.telemetry.health():
        if health.is_global_position_ok and health.is_home_position_ok:
            break

    # Get the home position so we can build a relative mission
    async for home in drone.telemetry.home():
        home_lat = home.latitude_deg
        home_lon = home.longitude_deg
        break

    # Generate a 50 m square mission centered on home
    mission_items = []
    for distance, bearing_deg in [
        (50.0, 0.0),    # 50 m north
        (50.0, 90.0),   # 50 m east of that
        (50.0, 180.0),  # 50 m south
        (50.0, 270.0),  # 50 m west — back to start
    ]:
        lat, lon = offset_position(home_lat, home_lon, distance, bearing_deg)
        mission_items.append(MissionItem(
            latitude_deg=lat,
            longitude_deg=lon,
            relative_altitude_m=20.0,
            speed_m_s=5.0,
            is_fly_through=True,
            gimbal_pitch_deg=float('nan'),
            gimbal_yaw_deg=float('nan'),
            camera_action=MissionItem.CameraAction.NONE,
            loiter_time_s=float('nan'),
            camera_photo_interval_s=float('nan'),
            acceptance_radius_m=2.0,
            yaw_deg=float('nan'),
            camera_photo_distance_m=float('nan'),
            vehicle_action=MissionItem.VehicleAction.NONE,
        ))

    print(f'Uploading {len(mission_items)} waypoints...')
    await drone.mission.upload_mission(MissionPlan(mission_items))

    # Set return-to-home as the action after the last waypoint
    await drone.mission.set_return_to_launch_after_mission(True)

    try:
        await drone.action.arm()
    except ActionError as e:
        print(f'Arming failed: {e}')
        return

    print('Starting mission...')
    await drone.mission.start_mission()

    # Wait for the mission to complete
    async for mission_progress in drone.mission.mission_progress():
        print(
            f'  waypoint {mission_progress.current}/{mission_progress.total}'
        )
        if mission_progress.current == mission_progress.total:
            print('Mission complete. Returning to launch.')
            break

    # Wait for landing
    async for in_air in drone.telemetry.in_air():
        if not in_air:
            print('Drone has landed.')
            break


if __name__ == '__main__':
    asyncio.run(main())
