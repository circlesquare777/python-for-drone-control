# Chapter 14 — Waypoint Navigation

Uses MAVSDK's Mission API to upload and execute a multi-waypoint
flight. Demonstrates `MissionItem`, `MissionPlan`, and the
`mission_progress` telemetry stream.

## Run

```bash
python -m chapter14_waypoints.mission_basic
```

The drone arms, flies a 50 m square at 20 m altitude, and returns
to launch automatically.
