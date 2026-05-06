# Chapter 8 — Simulation Setup

Verifies that PX4 SITL is running and reachable.

## Prerequisites

Launch the simulator first (in a separate terminal):

```bash
cd ~/PX4-Autopilot
make px4_sitl gz_x500
```

You should see the `pxh>` prompt when SITL is ready.

## Run

From the repository root:

```bash
python -m chapter08_simulation.verify_simulator
```

Expected output: a green check on UDP port 14540.
