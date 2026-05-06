# Project 3 — Delivery Drone Simulation

A multi-stop delivery route with simulated payload pickup and
release at each waypoint.

## Files

| File | Purpose |
|------|---------|
| `config.py`    | Delivery list, altitudes, speeds |
| `route.py`     | Total-distance helper for budget planning |
| `payload.py`   | Simulated payload mechanism (replace on hardware) |
| `logger.py`    | CSV log of pickup/release events |
| `delivery.py`  | Main script |

## Run

```bash
python -m projects.ch24_delivery.delivery
```

Delivery events are written to `deliveries.csv`.

## Customization

* Edit `DELIVERIES` in `config.py` to change destinations
* Replace `SimulatedPayload` with real servo / electromagnet code
  for hardware. The interface (`pickup`, `release`) stays the same.

## Replacing the simulated payload with real hardware

The `SimulatedPayload` class's methods are coroutines that can
be drop-in replaced. For a Pixhawk auxiliary servo:

```python
class ServoPayload:
    def __init__(self, drone, channel=0):
        self.drone = drone
        self.channel = channel

    async def pickup(self, package_id):
        await self.drone.servo.set_actuator(self.channel, 1.0)

    async def release(self):
        await self.drone.servo.set_actuator(self.channel, -1.0)
```
