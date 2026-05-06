# Project 2 — Search-and-Rescue Grid Scanner

Generates a serpentine search pattern from two corner GPS
coordinates and flies it autonomously, logging every detection
at a deliberately permissive confidence threshold.

## Files

| File | Purpose |
|------|---------|
| `config.py`   | Search area, altitude, speed, thresholds |
| `pattern.py`  | Serpentine grid generator (testable in isolation) |
| `search.py`   | Main script |

## Run

```bash
# First, see the pattern that will be flown
python -m projects.ch23_search_rescue.pattern

# Then run the actual search
python -m projects.ch23_search_rescue.search
```

Detections are written to `detections_sar.csv`.

## Why a lower confidence threshold than patrol?

In SAR, false positives are cheap (a human reviewer checks the
log) but false negatives are expensive (you might miss the
person you're searching for). Set `DETECTION_CONFIDENCE` low.
