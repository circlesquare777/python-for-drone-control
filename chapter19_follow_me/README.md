# Chapter 19 — Follow-Me

Brings together perception (Ch 17–18) and flight control (Ch 11)
into a working follow-me drone.

| Script | What it does |
|--------|--------------|
| `controller.py`  | P-controller for pixel offset → flight commands (no drone) |
| `follow_me.py`   | Full perception-to-control loop with simulator |

## Run

```bash
# Test the controller in isolation
python -c "from chapter19_follow_me.controller import FollowController; \
           c = FollowController(); print(c.compute(40, -20))"

# Full follow-me with simulator + camera
python -m chapter19_follow_me.follow_me
```

Requires a webcam (default index 0). The drone arms in the
simulator while the script processes the camera stream — point
the camera at a person to see follow behavior.
