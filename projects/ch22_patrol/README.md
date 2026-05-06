# Project 1 — Autonomous Patrol Drone

A complete production-shaped patrol application:

* Configurable mission via `config.py`
* YOLO11 detection running in parallel with patrol flight
* Every detection logged to CSV with GPS + timestamp
* Safety monitor running concurrently
* Graceful shutdown on Ctrl+C

## Files

| File | Purpose |
|------|---------|
| `config.py`   | Tunables (waypoints, altitude, thresholds) |
| `detector.py` | YOLO11 wrapper |
| `logger.py`   | CSV writer with rolling header |
| `patrol.py`   | Main script |

## Run

```bash
python -m projects.ch22_patrol.patrol
```

Detections are written to `detections_patrol.csv` in the working
directory. Open it in a spreadsheet to review after the flight.

## Customization

* Edit `PATROL_WAYPOINTS_M` in `config.py` to change the route
* Edit `TARGET_CLASS` to detect something other than `person`
* Edit `DETECTION_CONFIDENCE` to control false-positive rate
