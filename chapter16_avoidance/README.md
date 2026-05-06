# Chapter 16 — Obstacle Avoidance Basics

A three-state machine: CRUISE → STOP → REROUTE. Demonstrates the
state-machine pattern that Chapter 21 expands to six states.

The script simulates rangefinder readings since stock PX4 SITL
doesn't include a forward-facing distance sensor. On real
hardware, replace `simulate_distance_m()` with telemetry from a
real sensor (e.g. `drone.telemetry.distance_sensor()`).

## Run

```bash
python -m chapter16_avoidance.avoidance_demo
```

Runs for 30 seconds. Watch the terminal for state transitions.
