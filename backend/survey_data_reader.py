import struct
import os

RECORD_SIZE = struct.calcsize("<ddd f")  # 28 bytes


def read_survey_bin(filename):
    """
    Reads survey_data.bin written by SurveyRunner (bucket replay mode).

    Record format:
      double time
      double lat
      double lon
      float depth
    """

    if not os.path.exists(filename):
        return []

    samples = []

    with open(filename, "rb") as f:
        while True:
            buf = f.read(RECORD_SIZE)
            if len(buf) != RECORD_SIZE:
                break

            t, lat, lon, depth = struct.unpack("<ddd f", buf)

            samples.append({
                "time": t,
                "lat": lat,
                "lon": lon,
                "depth": depth
            })

    return samples
