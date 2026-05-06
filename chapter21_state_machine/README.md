# Chapter 21 — Practical AI: Rule-Based State Machine

The six-state patrol behavior: PATROL, STOP, REROUTE,
INVESTIGATE, HOVER, RETURN. Visualized in Figure 21.1 of the book.

| File | What it does |
|------|--------------|
| `context.py`              | Shared state object + transition logging |
| `patrol_with_avoidance.py`| Full state-machine driven flight loop |

## Run

```bash
python -m chapter21_state_machine.patrol_with_avoidance
```

Runs for 60 seconds. Sensor readings are simulated — replace
`update_sensors()` with real telemetry on hardware.

Every transition is printed and logged. After the run, you can
inspect `ctx.transitions` for the full history.
