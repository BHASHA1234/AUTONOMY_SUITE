from shapely.geometry import LineString
from shapely.ops import transform
import pyproj


def generate_lawnmower_path(polygon, spacing_m=5.0):
    """
    Generate lawnmower path inside polygon.
    polygon: Shapely Polygon in lat/lon
    spacing_m: spacing between tracks in meters
    """

    # --- Projection setup ---
    lon0, lat0 = polygon.centroid.x, polygon.centroid.y

    wgs84 = pyproj.CRS("EPSG:4326")
    utm = pyproj.CRS.from_proj4(
        f"+proj=utm +zone={int((lon0 + 180) / 6) + 1} +datum=WGS84 +units=m +no_defs"
    )

    to_utm = pyproj.Transformer.from_crs(wgs84, utm, always_xy=True).transform
    to_wgs = pyproj.Transformer.from_crs(utm, wgs84, always_xy=True).transform

    poly_m = transform(to_utm, polygon)

    # --- Generate sweep lines ---
    minx, miny, maxx, maxy = poly_m.bounds

    y = miny
    direction = 1
    path_m = []

    while y <= maxy:
        sweep = LineString([(minx, y), (maxx, y)])
        clipped = sweep.intersection(poly_m)

        if clipped.is_empty:
            y += spacing_m
            continue

        segments = []
        if clipped.geom_type == "LineString":
            segments = [clipped]
        elif clipped.geom_type == "MultiLineString":
            segments = list(clipped.geoms)

        for seg in segments:
            coords = list(seg.coords)
            if direction == -1:
                coords.reverse()
            path_m.extend(coords)

        direction *= -1
        y += spacing_m

    # --- Convert back to lat/lon (CORRECT WAY) ---
    path_latlon = [to_wgs(x, y) for x, y in path_m]

    # Return as (lat, lon)
    return [(lat, lon) for lon, lat in path_latlon]
