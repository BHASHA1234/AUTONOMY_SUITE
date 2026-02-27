import math
from backend.ping1d_reader import read_ping1d_packets


def compute_bucket_volume(logfile, diameter_cm):

    samples = read_ping1d_packets(logfile)

    if not samples:
        raise RuntimeError("No Ping1D packets found")

    depths = [s["depth"] for s in samples]

    avg_depth = sum(depths) / len(depths)

    radius_m = (diameter_cm / 100.0) / 2.0

    volume_m3 = math.pi * radius_m * radius_m * avg_depth

    return {
        "avg_depth_m": round(avg_depth, 3),
        "volume_liters": round(volume_m3 * 1000, 2),
        "samples": len(depths)
    }
