# Chapter 18 — Object Detection with YOLO

YOLO11 detection on still images and live video.

| Script | What it does |
|--------|--------------|
| `yolo_image.py`  | Run detection on a single image |
| `yolo_track.py`  | Detection with stable IDs across frames (used by Ch 19) |

## Run

```bash
# Detection on the built-in test image (downloads yolo11n.pt on first run)
python -m chapter18_yolo.yolo_image

# Detection on a custom image
python -m chapter18_yolo.yolo_image path/to/image.jpg

# Tracking on default camera
python -m chapter18_yolo.yolo_track 0

# Tracking on a video file
python -m chapter18_yolo.yolo_track path/to/video.mp4
```

The YOLO11 nano weights file (`yolo11n.pt`, ~5 MB) is downloaded
automatically on first run and cached.
