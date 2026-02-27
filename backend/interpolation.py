import math
from shapely.geometry import Point

def interpolate_idw(grid_point, samples, power=2):
    """
    Inverse Distance Weighting (IDW)
    """
    gx, gy = grid_point
    num, den = 0.0, 0.0

    for s in samples:
        dx = gx - s["lon"]
        dy = gy - s["lat"]
        d = math.sqrt(dx*dx + dy*dy)

        if d < 1e-9:
            return s["depth"]

        w = 1.0 / (d ** power)
        num += w * s["depth"]
        den += w

    return num / den if den else None


def generate_depth_grid(polygon, samples, step_deg=0.00002):
    """
    Returns interpolated depth points INSIDE polygon
    """
    minx, miny, maxx, maxy = polygon.bounds
    grid_points = []

    y = miny
    while y <= maxy:
        x = minx
        while x <= maxx:
            p = Point(x, y)
            if polygon.contains(p):
                depth = interpolate_idw((x, y), samples)
                if depth is not None:
                    grid_points.append({
                        "lat": y,
                        "lon": x,
                        "depth": depth
                    })
            x += step_deg
        y += step_deg

    return grid_points
