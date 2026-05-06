"""Configuration for the search-and-rescue grid scanner."""

# Search area defined by two opposite corners (NE offsets in meters
# from the takeoff point). Generates a serpentine pattern.
SEARCH_CORNER_A_M = (0.0, 0.0)
SEARCH_CORNER_B_M = (200.0, 100.0)
TRACK_SPACING_M = 25.0           # distance between adjacent search lines

SEARCH_ALTITUDE_M = 25.0
SEARCH_SPEED_M_S = 5.0

# Detection — in SAR we want to log even faint sightings
TARGET_CLASS = 'person'
DETECTION_CONFIDENCE = 0.40

LOW_BATTERY_RTL = 0.35
MAX_FLIGHT_TIME_S = 900           # 15 min budget

DETECTION_LOG = 'detections_sar.csv'
