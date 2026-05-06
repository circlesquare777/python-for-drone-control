# Chapter 12 — Fail-safes

Demonstrates the `SafetyMonitor` and signal handlers from
`shared/safety.py`. Detects low battery, lost connection, and
operator-stop signals; reacts with a controlled landing.

## Run

```bash
python -m chapter12_failsafes.failsafe_demo
```

Press Ctrl+C while the drone is hovering to test the operator-
stop path. Instead of killing the script, the signal handler sets
a shutdown event and the drone lands cleanly.
