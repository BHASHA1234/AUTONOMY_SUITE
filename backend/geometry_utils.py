import math

def grid_cell_area(lat, step_deg):
    """
    Approximate area of one lat/lon grid cell in m²
    """
    meters_per_deg_lat = 111_000
    meters_per_deg_lon = 111_000 * math.cos(math.radians(lat))

    dx = step_deg * meters_per_deg_lon
    dy = step_deg * meters_per_deg_lat

    return dx * dy
