"""Configuration for the autonomous patrol drone."""

# Mission area (overwrite for your simulator location).
# Default: PX4 SITL home in Zurich-Irchel.
PATROL_WAYPOINTS_M = [
    (0.0, 0.0),       # north, east in meters relative to home
    (50.0, 0.0),
    (50.0, 50.0),
    (0.0, 50.0),
]

PATROL_ALTITUDE_M = 15.0
PATROL_SPEED_M_S = 4.0

# Detection
TARGET_CLASS = 'person'
DETECTION_CONFIDENCE = 0.55     # higher than follow-me; patrol logs only

# Safety
LOW_BATTERY_RTL = 0.30
MAX_FLIGHT_TIME_S = 600          # 10 minutes max

# Logging
DETECTION_LOG = 'detections_patrol.csv'
