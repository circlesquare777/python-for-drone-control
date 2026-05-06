"""Route planning helpers for delivery missions."""

from shared.geo import haversine_distance


def total_route_distance(home_lat, home_lon, deliveries):
    """Sum of haversine distances along home → d1 → d2 → ... → home."""
    total = 0.0
    prev_lat, prev_lon = home_lat, home_lon
    for lat, lon, _ in deliveries:
        total += haversine_distance(prev_lat, prev_lon, lat, lon)
        prev_lat, prev_lon = lat, lon
    total += haversine_distance(prev_lat, prev_lon, home_lat, home_lon)
    return total
