from backend.time_sync import interpolate_depth

def fuse_gps_sonar(gps, sonar):
    """
    gps  : [{t, lat, lon}]
    sonar: [{t, depth, confidence}]
    """

    fused = []

    t0_gps = gps[0]["t"]
    t0_sonar = sonar[0]["t"]

    for g in gps:
        # convert GPS time to sonar-relative time
        t_rel = g["t"] - t0_gps + t0_sonar

        depth = interpolate_depth(t_rel, sonar)

        if depth is not None:
            fused.append({
                "time": g["t"],
                "lat": g["lat"],
                "lon": g["lon"],
                "depth": depth
            })

    return fused
import csv

def write_survey_csv(fused, filename):
    """
    Writes:
    time,lat,lon,depth
    """

    with open(filename, "w", newline="") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=["time", "lat", "lon", "depth"]
        )
        writer.writeheader()
        writer.writerows(fused)