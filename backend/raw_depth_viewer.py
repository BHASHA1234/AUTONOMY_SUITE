import struct


def extract_raw_depths(filename):
    """
    Bruteforce scan for float / int depth-like values.
    Ping1D usually reports mm or meters.
    We'll accept anything between 0.05m and 10m.
    """

    depths = []

    with open(filename, "rb") as f:
        data = f.read()

    N = len(data)

    # scan every byte for possible floats + ints
    for i in range(0, N - 4):

        # try float32
        try:
            val = struct.unpack_from("<f", data, i)[0]
            if 0.05 < val < 10:
                depths.append(float(val))
        except:
            pass

        # try uint32 mm
        try:
            mm = struct.unpack_from("<I", data, i)[0]
            m = mm / 1000.0
            if 0.05 < m < 10:
                depths.append(m)
        except:
            pass

    # remove near-duplicates
    cleaned = []
    for d in depths:
        if not cleaned or abs(cleaned[-1] - d) > 0.002:
            cleaned.append(d)

    if not cleaned:
        raise RuntimeError("No depth-like values found")

    return cleaned
