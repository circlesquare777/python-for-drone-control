"""
Geographic utilities for drone navigation.

Introduced in Chapter 13. Reused throughout the rest of the book
(waypoint navigation, search patterns, delivery routing, etc.).

The functions are flat-Earth approximations accurate to within ~0.1%
for typical drone flight areas (a few kilometers). For continental
or longer distances, use a proper projection library like pyproj.
"""

from __future__ import annotations
import math
from typing import Tuple

# Earth radius in meters (WGS-84 mean)
EARTH_RADIUS_M = 6_371_000.0


def haversine_distance(
    lat1: float, lon1: float, lat2: float, lon2: float
) -> float:
    """Great-circle distance between two GPS points, in meters.

    Accurate to within centimeters for typical drone ranges.
    """
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)

    a = (math.sin(dphi / 2) ** 2
         + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2)
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return EARTH_RADIUS_M * c


def bearing(
    lat1: float, lon1: float, lat2: float, lon2: float
) -> float:
    """Initial bearing from point 1 to point 2, in degrees clockwise
    from north (0 = north, 90 = east, 180 = south, 270 = west).
    """
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    dlambda = math.radians(lon2 - lon1)

    x = math.sin(dlambda) * math.cos(phi2)
    y = (math.cos(phi1) * math.sin(phi2)
         - math.sin(phi1) * math.cos(phi2) * math.cos(dlambda))
    theta = math.atan2(x, y)
    return (math.degrees(theta) + 360.0) % 360.0


def global_to_ned(
    lat: float, lon: float,
    home_lat: float, home_lon: float,
) -> Tuple[float, float]:
    """Convert a GPS coordinate to local NED (North, East) offsets
    in meters, relative to a home position.

    Flat-Earth approximation. Accuracy degrades over hundreds of km;
    fine for any single drone flight.

    Returns (north_m, east_m). Z (down) is computed elsewhere from
    altitude difference.
    """
    dlat = math.radians(lat - home_lat)
    dlon = math.radians(lon - home_lon)
    home_lat_rad = math.radians(home_lat)

    north_m = dlat * EARTH_RADIUS_M
    east_m = dlon * EARTH_RADIUS_M * math.cos(home_lat_rad)
    return north_m, east_m


def ned_to_global(
    north_m: float, east_m: float,
    home_lat: float, home_lon: float,
) -> Tuple[float, float]:
    """Inverse of global_to_ned. Returns (lat, lon)."""
    home_lat_rad = math.radians(home_lat)
    dlat = north_m / EARTH_RADIUS_M
    dlon = east_m / (EARTH_RADIUS_M * math.cos(home_lat_rad))
    return (
        home_lat + math.degrees(dlat),
        home_lon + math.degrees(dlon),
    )


def offset_position(
    lat: float, lon: float,
    distance_m: float, bearing_deg: float,
) -> Tuple[float, float]:
    """Compute a new GPS coordinate by moving `distance_m` meters
    along `bearing_deg` from the starting position.

    Useful for generating search patterns and delivery destinations.
    """
    bearing_rad = math.radians(bearing_deg)
    lat_rad = math.radians(lat)
    lon_rad = math.radians(lon)
    angular_distance = distance_m / EARTH_RADIUS_M

    new_lat_rad = math.asin(
        math.sin(lat_rad) * math.cos(angular_distance)
        + math.cos(lat_rad) * math.sin(angular_distance)
        * math.cos(bearing_rad)
    )
    new_lon_rad = lon_rad + math.atan2(
        math.sin(bearing_rad) * math.sin(angular_distance)
        * math.cos(lat_rad),
        math.cos(angular_distance)
        - math.sin(lat_rad) * math.sin(new_lat_rad),
    )
    return (math.degrees(new_lat_rad), math.degrees(new_lon_rad))


if __name__ == "__main__":
    # Quick sanity check: distance from San Francisco to Los Angeles
    sf = (37.7749, -122.4194)
    la = (34.0522, -118.2437)
    d_km = haversine_distance(*sf, *la) / 1000
    bearing_deg = bearing(*sf, *la)
    print(f"SF to LA: {d_km:.1f} km, bearing {bearing_deg:.1f}°")
    # Expected: ~559 km, bearing ~136° (roughly south-southeast)
