"""
Chapter 19 — Vision-based follow-me.

Connects to the simulator, takes off, runs YOLO tracking on a video
source, and uses the perception-to-control loop described in
Figure 19.1 to follow the locked target.

Run with the simulator running and a video source available
(default camera index 0):

    python -m chapter19_follow_me.follow_me

NOTE: PX4 SITL doesn't stream a camera by default. For end-to-end
testing, you can use a webcam pointed at a person, or substitute
a video file by editing VIDEO_SOURCE below.
"""

import asyncio
import cv2
from ultralytics import YOLO
from mavsdk import System
from mavsdk.offboard import VelocityBodyYawspeed, OffboardError
from mavsdk.action import ActionError

from shared.target_picker import TargetPicker, Track
from chapter19_follow_me.controller import FollowController


VIDEO_SOURCE = 0  # default camera; replace with file path or RTSP URL
FRAME_WIDTH = 640
FRAME_HEIGHT = 480


async def main():
    drone = System()
    print('Connecting to drone...')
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

    await drone.offboard.set_velocity_body(
        VelocityBodyYawspeed(0.0, 0.0, 0.0, 0.0)
    )
    try:
        await drone.offboard.start()
    except OffboardError as e:
        print(f'Offboard failed: {e}')
        await drone.action.land()
        return

    # Set up vision
    model = YOLO('yolo11n.pt')
    picker = TargetPicker(target_class='person', min_confidence=0.45)
    controller = FollowController()

    cap = cv2.VideoCapture(VIDEO_SOURCE)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, FRAME_WIDTH)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, FRAME_HEIGHT)

    if not cap.isOpened():
        print(f'Could not open video source: {VIDEO_SOURCE}')
        await drone.action.land()
        return

    cx_ref = FRAME_WIDTH / 2
    cy_ref = FRAME_HEIGHT / 2

    print('Following targets. Press Ctrl+C to stop.\n')
    try:
        while True:
            ok, frame = cap.read()
            if not ok:
                break

            results = model.track(
                frame, persist=True, classes=[0], verbose=False,
            )
            tracks = []
            if results[0].boxes is not None and results[0].boxes.id is not None:
                for box, tid in zip(results[0].boxes, results[0].boxes.id):
                    bbox = tuple(float(v) for v in box.xyxy[0].tolist())
                    tracks.append(Track(
                        track_id=int(tid),
                        cls_name=results[0].names[int(box.cls[0])],
                        confidence=float(box.conf[0]),
                        bbox=bbox,
                    ))

            target = picker.update(tracks)
            if target is not None:
                tx, ty = target.center
                cmd = controller.compute(tx - cx_ref, ty - cy_ref)
                await drone.offboard.set_velocity_body(VelocityBodyYawspeed(
                    cmd.forward_m_s, 0.0, cmd.down_m_s, cmd.yaw_rate_deg_s,
                ))
            else:
                await drone.offboard.set_velocity_body(
                    VelocityBodyYawspeed(0.0, 0.0, 0.0, 0.0)
                )

            await asyncio.sleep(0.05)
    except asyncio.CancelledError:
        pass
    finally:
        cap.release()
        await drone.offboard.set_velocity_body(
            VelocityBodyYawspeed(0.0, 0.0, 0.0, 0.0)
        )
        await drone.offboard.stop()
        await drone.action.land()


if __name__ == '__main__':
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print('\nStopped.')
