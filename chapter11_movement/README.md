# Chapter 11 — Movement Control

Two scripts demonstrating MAVSDK's offboard mode.

| Script | What it does |
|--------|--------------|
| `square_offboard.py` | Flies a 50 m square at 5 m altitude using `set_position_ned` |
| `velocity_body.py`   | Moves with body-frame velocity setpoints (forward, yaw rate) |

## NED reminder

Z points DOWN in NED. To fly at 5 m altitude, set Z to **−5.0**,
not +5.0. See Figure 11.1 in the book.

## Run

```bash
python -m chapter11_movement.square_offboard
python -m chapter11_movement.velocity_body
```
