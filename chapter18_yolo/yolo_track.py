"""
Chapter 18 — Run YOLO11 with tracking on a video stream.

Tracking gives each detection a stable ID across frames, which is
what shared.target_picker uses in Chapter 19's follow-me.

Pass a video file or use 0 for default camera:

    python -m chapter18_yolo.yolo_track 0
    python -m chapter18_yolo.yolo_track path/to/video.mp4
"""

import sys
import cv2
from ultralytics import YOLO


def main():
    model = YOLO('yolo11n.pt')

    source = sys.argv[1] if len(sys.argv) > 1 else 0
    try:
        source = int(source)
    except (ValueError, TypeError):
        pass

    cap = cv2.VideoCapture(source)
    if not cap.isOpened():
        print(f'Could not open source: {source}')
        return

    while True:
        ok, frame = cap.read()
        if not ok:
            break

        results = model.track(frame, persist=True, classes=[0], verbose=False)
        annotated = results[0].plot()

        cv2.imshow('YOLO tracking', annotated)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()


if __name__ == '__main__':
    main()
