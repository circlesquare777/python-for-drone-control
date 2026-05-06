# Chapter 13 — GPS and Positioning

Two scripts for working with GPS coordinates and the `shared.geo`
helpers.

| Script | What it does |
|--------|--------------|
| `gps_status.py`        | Streams satellite count and fix quality |
| `distance_to_target.py`| Computes haversine distance + bearing to a target coord |

## Run

```bash
python -m chapter13_gps.gps_status
python -m chapter13_gps.distance_to_target
```

Edit `TARGET_LAT` / `TARGET_LON` in `distance_to_target.py` for
your simulator location.
