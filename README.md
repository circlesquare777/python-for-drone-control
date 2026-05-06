# Python for Drone Control — Code Repository

This is the companion code repository for the book **_Python for Drone Control: Build and Code Autonomous Drones_** by Jose Valladares.

> **No drone required.** Every script in this repository runs against [PX4 SITL](https://docs.px4.io/main/en/simulation/) — the same flight-control software used in real commercial drones, simulated on your laptop. When you're ready for real hardware, the same code transfers directly.

---

## Quick start

```bash
git clone https://github.com/circlesquarebooks/python-for-drone-control.git
cd python-for-drone-control
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

Then verify your environment:

```bash
python -m chapter09_connection.connect
```

You should see:

```
Waiting for drone to connect...
Connected!
Connection check complete.
```

If that fails, work through Chapter 8 of the book (PX4 SITL setup) before running anything else.

---

## Repository structure

Each top-level directory matches a chapter in the book. Open a chapter's directory, read its `README.md`, and run the scripts from the **repository root** with `python -m`:

```
python-for-drone-control/
├── README.md                  ← you are here
├── requirements.txt           ← pinned dependencies (Appendix C)
├── shared/                    ← utilities reused across chapters
│   ├── geo.py                 ← haversine, bearing, NED conversions (Ch 13)
│   ├── safety.py              ← SafetyMonitor + signal handlers (Ch 12)
│   └── target_picker.py       ← stable target locking (Ch 19)
│
├── chapter06_toolchain/       ← environment setup verification
├── chapter08_simulation/      ← simulator launch and verification
│
├── chapter09_connection/      ← MAVSDK connection and telemetry
├── chapter10_takeoff/         ← arm, take off, hover, land
├── chapter11_movement/        ← offboard position and velocity control
├── chapter12_failsafes/       ← safety monitor, signal handling
│
├── chapter13_gps/             ← GPS, distance, bearing, NED conversion
├── chapter14_waypoints/       ← Mission API (multi-waypoint flights)
├── chapter15_rth/             ← return-to-home strategies
├── chapter16_avoidance/       ← obstacle avoidance state machine
│
├── chapter17_vision_basics/   ← OpenCV, GStreamer, color detection
├── chapter18_yolo/            ← YOLO11 detection and tracking
├── chapter19_follow_me/       ← perception-to-control loop
│
├── chapter21_state_machine/   ← rule-based AI patrol behavior
│
└── projects/                  ← Part VII complete applications
    ├── ch22_patrol/           ← Project 1: autonomous patrol drone
    ├── ch23_search_rescue/    ← Project 2: SAR grid scanner
    └── ch24_delivery/         ← Project 3: delivery drone simulation
```

---

## Required versions

Every script is tested against the exact versions in `requirements.txt`. See **Appendix C** of the book for full discussion of why versions are pinned.

| Component | Version |
|-----------|---------|
| Python | 3.12 (3.11 minimum) |
| PX4-Autopilot | v1.16 (Jazzy-stable) |
| Gazebo | Harmonic (gz-sim 8.x) |
| MAVSDK-Python | 2.6.0 |
| OpenCV | 4.10.0.84 |
| Ultralytics | 8.3.0 |
| NumPy | 1.26.4 (avoid 2.x) |

Operating systems supported: **Ubuntu 24.04 LTS** (primary), **macOS 13+**, **Windows 11 with WSL2**.

---

## Running scripts

All scripts assume:

1. PX4 SITL is running locally on UDP port `14540`. From the PX4 source tree:
   ```bash
   make px4_sitl gz_x500
   ```
2. Your virtual environment is activated.
3. You're running from the **repository root**, not from inside a chapter folder. Use `python -m chapter10_takeoff.first_flight`, not `python first_flight.py`. The `-m` form is what makes `from shared.geo import ...` work everywhere.

---

## Safety reminder

These scripts work in simulation by default. **Before flying any of them on real hardware**, read **Chapters 4 (Safety) and 5 (Regulations)** of the book and run **Chapter 25 (Simulation to Hardware)** end to end. Drones can hurt people. The simulator forgives mistakes; physics does not.

---

## License

The code in this repository is released under the **MIT License** (see `LICENSE`). The book text itself is © 2026 Jose Valladares — all rights reserved.

---

## Issues and feedback

Bug reports and corrections welcome via the GitHub issue tracker. For book questions, please contact the publisher (CircleSquare Books).
