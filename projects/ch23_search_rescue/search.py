"""
Project 2 — Search-and-Rescue grid scanner.

Generates a serpentine search pattern from two corner coordinates,
flies it autonomously, and logs every detection (at a deliberately
permissive confidence threshold — in SAR you want false positives
in the log rather than false negatives).

Run with the simulator running:

    python -m projects.ch23_search_rescue.search
"""

import asyncio
import math
import time
import cv2

from mavsdk import System
from mavsdk.mission import MissionItem, MissionPlan
from mavsdk.action import ActionError

from shared.geo import EARTH_RADIUS_M
from shared.safety import SafetyMonitor, install_signal_handlers

from projects.ch23_search_rescue.config import (
    SEARCH_CORNER_A_M, SEARCH_CORNER_B_M, TRACK_SPACING_M,
    SEARCH_ALTITUDE_M, SEARCH_SPEED_M_S,
    TARGET_CLASS, DETECTION_CONFIDENCE,
    LOW_BATTERY_RTL, MAX_FLIGHT_TIME_S, DETECTION_LOG,
)
from projects.ch23_search_rescue.pattern import generate_grid
from projects.ch22_patrol.detector import Detector
from projects.ch22_patrol.logger import DetectionLogger


VIDEO_SOURCE = 0


def ne_to_global(north_m, east_m, home_lat, home_lon):
    dlat = math.degrees(north_m / EARTH_RADIUS_M)
    dlon = math.degrees(
        east_m / (EARTH_RADIUS_M * math.cos(math.radians(home_lat)))
    )
    return (home_lat + dlat, home_lon + dlon)


def build_mission_items(home_lat, home_lon, ne_pairs):
    items = []
    for north, east in ne_pairs:
        lat, lon = ne_to_global(north, east, home_lat, home_lon)
        items.append(MissionItem(
            latitude_deg=lat,
            longitude_deg=lon,
            relative_altitude_m=SEARCH_ALTITUDE_M,
            speed_m_s=SEARCH_SPEED_M_S,
            is_fly_through=True,
            gimbal_pitch_deg=-90.0,         # camera straight down
            gimbal_yaw_deg=float('nan'),
            camera_action=MissionItem.CameraAction.NONE,
            loiter_time_s=float('nan'),
            camera_photo_interval_s=float('nan'),
            acceptance_radius_m=3.0,
            yaw_deg=float('nan'),
            camera_photo_distance_m=float('nan'),
            vehicle_action=MissionItem.VehicleAction.NONE,
        ))
    return items


async def detection_loop(drone, detector, det_logger, stop_event):
    cap = cv2.VideoCapture(VIDEO_SOURCE)
    if not cap.isOpened():
        print('[SAR] no camera; detection disabled')
        await stop_event.wait()
        return

    last_pos = {'lat': 0.0, 'lon': 0.0, 'alt': 0.0}

    async def track_pos():
        async for pos in drone.telemetry.position():
            last_pos['lat'] = pos.latitude_deg
            last_pos['lon'] = pos.longitude_deg
            last_pos['alt'] = pos.relative_altitude_m
            if stop_event.is_set():
                return

    pos_task = asyncio.create_task(track_pos())
    try:
        while not stop_event.is_set():
            ok, frame = cap.read()
            if not ok:
                await asyncio.sleep(0.1)
                continue
            for t in detector.find_targets(frame):
                det_logger.log(
                    last_pos['lat'], last_pos['lon'], last_pos['alt'],
                    t['class'], t['confidence'], t['area'],
                )
                print(
                    f'  [SAR DETECT] {t["class"]} '
                    f'conf={t["confidence"]:.2f} '
                    f'at {last_pos["lat"]:.5f}, {last_pos["lon"]:.5f}'
                )
            await asyncio.sleep(0.4)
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

    pattern = generate_grid(
        SEARCH_CORNER_A_M, SEARCH_CORNER_B_M, TRACK_SPACING_M
    )
    print(f'[SAR] generated {len(pattern)}-point pattern')

    items = build_mission_items(home_lat, home_lon, pattern)
    await drone.mission.upload_mission(MissionPlan(items))
    await drone.mission.set_return_to_launch_after_mission(True)

    monitor = SafetyMonitor(drone, low_battery_threshold=LOW_BATTERY_RTL)
    install_signal_handlers(monitor.shutdown_event)
    monitor_task = asyncio.create_task(monitor.run())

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

    print('[SAR] starting search...')
    await drone.mission.start_mission()

    start = time.time()
    async for prog in drone.mission.mission_progress():
        if monitor.shutdown_event.is_set():
            print('[SAR] safety event — aborting')
            await drone.action.return_to_launch()
            break
        if time.time() - start > MAX_FLIGHT_TIME_S:
            print('[SAR] time budget exceeded')
            await drone.action.return_to_launch()
            break
        if prog.current % 10 == 0:
            print(f'  waypoint {prog.current}/{prog.total}')
        if prog.current == prog.total:
            print('[SAR] search complete; RTL')
            break

    async for in_air in drone.telemetry.in_air():
        if not in_air:
            print('[SAR] landed')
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
