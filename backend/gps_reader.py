import time
import math

class GPSReader:
    """
    Fake GPS reader for boundary acquisition.
    This will be replaced by real GPS (NMEA) later.
    """

    def __init__(self):
        # Starting location (example pond)
        self.center_lat = 12.9716
        self.center_lon = 77.5946

        self.radius = 0.00005   # ~5–6 meters
        self.angle = 0.0

    def read(self):
        """
        Simulate manual boundary traversal (rough circle).
        """
        self.angle += 0.05

        lat = self.center_lat + self.radius * math.cos(self.angle)
        lon = self.center_lon + self.radius * math.sin(self.angle)

        return {
            "lat": lat,
            "lon": lon,
            "gps_time": time.time()
        }
