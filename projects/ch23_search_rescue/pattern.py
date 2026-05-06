"""Serpentine grid pattern generator for SAR coverage."""

from typing import List, Tuple


def generate_grid(
    corner_a: Tuple[float, float],
    corner_b: Tuple[float, float],
    spacing_m: float,
) -> List[Tuple[float, float]]:
    """Generate a serpentine search pattern between two corners.

    Returns a list of (north_m, east_m) tuples to fly through.
    The pattern alternates direction on each pass to avoid wasted
    transit time.
    """
    n_min, e_min = (
        min(corner_a[0], corner_b[0]),
        min(corner_a[1], corner_b[1]),
    )
    n_max, e_max = (
        max(corner_a[0], corner_b[0]),
        max(corner_a[1], corner_b[1]),
    )

    waypoints = []
    n = n_min
    going_east = True
    while n <= n_max + 1e-6:
        if going_east:
            waypoints.append((n, e_min))
            waypoints.append((n, e_max))
        else:
            waypoints.append((n, e_max))
            waypoints.append((n, e_min))
        going_east = not going_east
        n += spacing_m
    return waypoints


if __name__ == '__main__':
    pts = generate_grid((0, 0), (100, 100), 25.0)
    print(f'{len(pts)} waypoints:')
    for p in pts:
        print(f'  N={p[0]:6.1f}  E={p[1]:6.1f}')
