import time
import math

def haversine(lat1, lon1, lat2, lon2):
    R = 6371000  # meters
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)

    a = math.sin(dphi / 2)**2 + \
        math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2)**2

    return 2 * R * math.atan2(math.sqrt(a), math.sqrt(1 - a))


class BoundaryRecorder:
    def __init__(self, min_distance_m=1.5):
        self.min_distance = min_distance_m
        self.points = []
        self.last_point = None

    def add_gps(self, lat, lon):
        now = time.time()

        if self.last_point is None:
            self._add(lat, lon, now)
            return True

        d = haversine(
            self.last_point["lat"],
            self.last_point["lon"],
            lat,
            lon
        )

        if d >= self.min_distance:
            self._add(lat, lon, now)
            return True

        return False

    def _add(self, lat, lon, t):
        p = {"lat": lat, "lon": lon, "t": t}
        self.points.append(p)
        self.last_point = p

        #PRINT EACH POINT (DEBUG)
        print(f"📍 BoundaryRecorder: lat={lat:.7f}, lon={lon:.7f}, t={t:.2f}")

    def close_boundary(self):
        if len(self.points) > 2:
            self.points.append(self.points[0])

    def get_boundary(self):
        return self.points

    def to_geojson(self):
        coords = [[p["lon"], p["lat"]] for p in self.points]

        return {
            "type": "FeatureCollection",
            "features": [
                {
                    "type": "Feature",
                    "properties": {},
                    "geometry": {
                        "type": "Polygon",
                        "coordinates": [coords]
                    }
                }
            ]
        }

    def save_points_txt(self, filename="boundary_points.txt"):
        with open(filename, "w") as f:
            for i, p in enumerate(self.points):
                f.write(f"{i+1}, {p['lat']}, {p['lon']}, {p['t']}\n")

        print(f"Boundary points written to {filename}")