# Chapter 9 — MAVSDK Connection

Two scripts: a minimal connection check, and a multi-stream
telemetry monitor.

## Run

```bash
# Just confirm the link works
python -m chapter09_connection.connect

# Stream position, battery, and flight mode in real time
python -m chapter09_connection.monitor
```

Press Ctrl+C to stop the monitor.
