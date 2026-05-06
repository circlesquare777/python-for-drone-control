# Chapter 15 — Return to Home

Demonstrates triggering RTL programmatically based on battery
state. The drone hovers at 20 m and returns automatically when
battery drops below 30%.

## Run

```bash
python -m chapter15_rth.rtl_on_battery
```

In simulation, you can speed up battery drain via the PX4
parameter `BAT1_CAPACITY` if you don't want to wait.
