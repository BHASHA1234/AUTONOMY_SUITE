from backend.geometry_utils import grid_cell_area

def compute_pond_volume(grid_points, step_deg):
    volume = 0.0

    for p in grid_points:
        # p MUST be {lat, lon, depth}
        cell_area = grid_cell_area(p["lat"], step_deg)
        volume += p["depth"] * cell_area

    return volume
