import struct
import re


TIME_REGEX = re.compile(rb"\d\d:\d\d:\d\d\.\d\d\d")


def ts_to_seconds(ts_bytes):
    """
    b'00:01:23.456' -> seconds float
    """
    s = ts_bytes.decode()
    h, m, rest = s.split(":")
    sec, ms = rest.split(".")
    return int(h) * 3600 + int(m) * 60 + int(sec) + int(ms) / 1000.0


def extract_depth_time_series(filename):
    """
    Bruteforce PingViewer log:
    - find ASCII timestamps
    - find nearby float / uint32 depth values
    - pair them together

    Returns list of (time_seconds, depth_m)
    """

    with open(filename, "rb") as f:
        data = f.read()

    N = len(data)

    # ---------------------------------------------------
    # 1) Find all timestamps and their byte positions
    # ---------------------------------------------------

    timestamps = []

    for m in TIME_REGEX.finditer(data):
        ts = ts_to_seconds(m.group())
        pos = m.start()
        timestamps.append((pos, ts))

    if not timestamps:
        raise RuntimeError("No timestamps found in log")

    # ---------------------------------------------------
    # 2) Find depth-like values with their positions
    # ---------------------------------------------------

    depth_hits = []

    for i in range(0, N - 4):

        # float32 meters
        try:
            v = struct.unpack_from("<f", data, i)[0]
            if 0.05 < v < 10:
                depth_hits.append((i, float(v)))
        except:
            pass

        # uint32 millimeters
        try:
            mm = struct.unpack_from("<I", data, i)[0]
            m = mm / 1000.0
            if 0.05 < m < 10:
                depth_hits.append((i, m))
        except:
            pass

    if not depth_hits:
        raise RuntimeError("No depth values found")

    # ---------------------------------------------------
    # 3) Associate each depth with nearest earlier timestamp
    # ---------------------------------------------------

    depth_hits.sort()
    timestamps.sort()

    samples = []

    ti = 0

    for dpos, depth in depth_hits:

        # advance timestamp pointer
        while ti + 1 < len(timestamps) and timestamps[ti + 1][0] < dpos:
            ti += 1

        ts = timestamps[ti][1]

        samples.append((ts, depth))

    # ---------------------------------------------------
    # 4) Remove near-duplicate depths
    # ---------------------------------------------------

    cleaned = []
    last_d = None

    for t, d in samples:
        if last_d is None or abs(last_d - d) > 0.002:
            cleaned.append((t, d))
            last_d = d

    if not cleaned:
        raise RuntimeError("No usable samples")

    return cleaned
