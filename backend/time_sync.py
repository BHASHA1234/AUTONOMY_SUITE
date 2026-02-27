def interpolate_depth(gps_time, sonar):
    """
    sonar = list of {t, depth}
    """
    for i in range(len(sonar) - 1):
        t0, t1 = sonar[i]["t"], sonar[i+1]["t"]
        if t0 <= gps_time <= t1:
            d0, d1 = sonar[i]["depth"], sonar[i+1]["depth"]
            alpha = (gps_time - t0) / (t1 - t0)
            return d0 + alpha * (d1 - d0)
    return None