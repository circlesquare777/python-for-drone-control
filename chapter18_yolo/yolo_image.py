"""
Chapter 18 — Run YOLO11 on a single image.

Downloads yolo11n.pt on first run (~5 MB) and detects objects in an
image. Pass an image path on the command line:

    python -m chapter18_yolo.yolo_image path/to/image.jpg

Or with no arguments, it uses Ultralytics' built-in test image.
"""

import sys
from ultralytics import YOLO


def main():
    model = YOLO('yolo11n.pt')

    if len(sys.argv) > 1:
        source = sys.argv[1]
    else:
        source = 'https://ultralytics.com/images/bus.jpg'

    results = model(source)
    for r in results:
        print(f'\n{len(r.boxes)} detections in {r.path}:')
        for box in r.boxes:
            cls_id = int(box.cls[0])
            conf = float(box.conf[0])
            cls_name = r.names[cls_id]
            print(f'  {cls_name:12s}  conf={conf:.2f}')


if __name__ == '__main__':
    main()
