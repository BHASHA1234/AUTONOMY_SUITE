import json
from shapely.geometry import Polygon

def load_boundary_from_geojson(path):
    with open(path, "r") as f:
        geojson = json.load(f)

    coords = geojson["features"][0]["geometry"]["coordinates"][0]

    # GeoJSON order = [lon, lat]
    polygon = Polygon([(lon, lat) for lon, lat in coords])

    if not polygon.is_valid:
        polygon = polygon.buffer(0)

    return polygon
