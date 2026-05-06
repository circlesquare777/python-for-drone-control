"""Configuration for the delivery drone simulation."""

# Each delivery: (latitude, longitude, payload_id)
# Coordinates default to test points near the PX4 SITL home.
# Replace with real targets for your simulator location.
DELIVERIES = [
    (47.397800, 8.546100, 'PKG-001'),
    (47.398200, 8.545700, 'PKG-002'),
    (47.398000, 8.546400, 'PKG-003'),
]

CRUISE_ALTITUDE_M = 30.0
CRUISE_SPEED_M_S = 8.0
DROP_ALTITUDE_M = 5.0             # altitude over the drop point
HOVER_AT_DROP_S = 4.0             # time to "release payload"

LOW_BATTERY_RTL = 0.35
MAX_FLIGHT_TIME_S = 1200          # 20 minutes for full route

DELIVERY_LOG = 'deliveries.csv'
