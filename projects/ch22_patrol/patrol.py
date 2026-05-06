"""
Project 1 — Autonomous Patrol Drone.

Flies a configurable patrol route at a fixed altitude. Periodically
checks for targets via YOLO detection. Every confirmed detection is
logged to CSV with GPS coordinates and timestamp.

Run with the simulator running:

    python -m projects.ch22_patrol.patrol

This script is structured for production use: every flight phase
has explicit failure handling, the safety monitor runs in the
background, and detections are written immediately so they survive
a crash.
"""

import asyncio
import time
import cv2

from mavsdk import System
from mavsdk.mission import MissionItem, MissionPlan
from mavsdk.action import ActionError

from shared.geo import offset_position
from shared.safety import SafetyMonitor, install_signal_handlers

from projects.ch22_patrol.config import (
    PATROL_WAYPOINTS_M, PATROL_ALTITUDE_M, PATROL_SPEED_M_S,
    TARGET_CLASS, DETECTION_CONFIDENCE,
    LOW_BATTERY_RTL, MAX_FLIGHT_TIME_S, DETECTION_LOG,
)
from projects.ch22_patrol.detector import Detector
from projects.ch22_patrol.logger import DetectionLogger


VIDEO_SOURCE = 0  # default camera; replace for your setup


def waypoints_to_mission_items(home_lat: float, home_lon: float,
                                ne_pairs: list[tuple[float, float]]
                                ) -> list[MissionItem]:
    items = []
    for north, east in ne_pairs:
        # Convert NED offset to GPS coord
        import math
        from shared.geo import EARTH_RADIUS_M
        dlat = math.degrees(north / EARTH_RADIUS_M)
        dlon = math.degrees(
            east / (EARTH_RADIUS_M * math.cos(math.radians(home_lat)))
        )
        lat = home_lat + dlat
        lon = home_lon + dlon

        items.append(MissionItem(
            latitude_deg=lat,
            longitude_deg=lon,
            relative_altitude_m=PATROL_ALTITUDE_M,
            speed_m_s=PATROL_SPEED_M_S,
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
    return items


async def detection_loop(drone, detector, det_logger, stop_event):
    """Run YOLO detection on the camera stream while patrol runs."""
    cap = cv2.VideoCapture(VIDEO_SOURCE)
    if not cap.isOpened():
        print('[PATROL] no camera available; detection disabled')
        await stop_event.wait()
        return

    last_pos = {'lat': 0.0, 'lon': 0.0, 'alt': 0.0}

    async def track_position():
        async for pos in drone.telemetry.position():
            last_pos['lat'] = pos.latitude_deg
            last_pos['lon'] = pos.longitude_deg
            last_pos['alt'] = pos.relative_altitude_m
            if stop_event.is_set():
                return

    pos_task = asyncio.create_task(track_position())

    try:
        while not stop_event.is_set():
            ok, frame = cap.read()
            if not ok:
                await asyncio.sleep(0.1)
                continue
            targets = detector.find_targets(frame)
            for t in targets:
                det_logger.log(
                    last_pos['lat'], last_pos['lon'], last_pos['alt'],
                    t['class'], t['confidence'], t['area'],
                )
                print(
                    f'  [DETECT] {t["class"]} conf={t["confidence"]:.2f} '
                    f'at {last_pos["lat"]:.5f}, {last_pos["lon"]:.5f}'
                )
            await asyncio.sleep(0.5)
    finally:
        cap.release()
        pos_task.cancel()
        try:
            await pos_task
        except asyncio.CancelledError:
            pass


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
        break

    # Build mission relative to home
    items = waypoints_to_mission_items(home_lat, home_lon, PATROL_WAYPOINTS_M)
    print(f'Uploading {len(items)} waypoints...')
    await drone.mission.upload_mission(MissionPlan(items))
    await drone.mission.set_return_to_launch_after_mission(True)

    # Safety monitor
    monitor = SafetyMonitor(drone, low_battery_threshold=LOW_BATTERY_RTL)
    install_signal_handlers(monitor.shutdown_event)
    monitor_task = asyncio.create_task(monitor.run())

    # Detection
    detector = Detector(
        target_class=TARGET_CLASS,
        min_confidence=DETECTION_CONFIDENCE,
    )
    det_logger = DetectionLogger(DETECTION_LOG)
    stop_detection = asyncio.Event()
    det_task = asyncio.create_task(
        detection_loop(drone, detector, det_logger, stop_detection)
    )

    try:
        await drone.action.arm()
    except ActionError as e:
        print(f'Arming failed: {e}')
        return

    print('Starting patrol...')
    await drone.mission.start_mission()

    # Wait for either: mission complete, safety event, or timeout
    start = time.time()
    async for prog in drone.mission.mission_progress():
        if monitor.shutdown_event.is_set():
            print('[PATROL] safety event — aborting')
            await drone.action.return_to_launch()
            break
        if time.time() - start > MAX_FLIGHT_TIME_S:
            print('[PATROL] max flight time reached')
            await drone.action.return_to_launch()
            break
        print(f'  waypoint {prog.current}/{prog.total}')
        if prog.current == prog.total:
            print('[PATROL] mission complete; RTL')
            break

    # Wait for landing
    async for in_air in drone.telemetry.in_air():
        if not in_air:
            print('[PATROL] landed')
            break

    stop_detection.set()
    monitor_task.cancel()
    det_task.cancel()
    for t in (monitor_task, det_task):
        try:
            await t
        except asyncio.CancelledError:
            pass

    print(f'Detections written to {DETECTION_LOG}')


if __name__ == '__main__':
    asyncio.run(main())
