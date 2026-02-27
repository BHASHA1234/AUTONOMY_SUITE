import struct
import time

PING1D_DISTANCE_MSG = 1300


def read_ping1d_packets(filename):

    with open(filename, "rb") as f:
        data = f.read()

    i = 0
    N = len(data)

    results = []
    ping_index = 0

    while i < N - 8:

        # look for "BR"
        if data[i] != 66 or data[i + 1] != 82:
            i += 1
            continue

        try:
            payload_len = struct.unpack_from("<H", data, i + 2)[0]
            msg_id = struct.unpack_from("<H", data, i + 4)[0]

            payload_start = i + 8
            payload_end = payload_start + payload_len

            payload = data[payload_start:payload_end]

            i = payload_end + 2

            if msg_id != PING1D_DISTANCE_MSG:
                continue

            if len(payload) < 12:
                continue

            # Ping1D layout
            distance_mm, confidence, tx, ping_num = struct.unpack_from("<IHHI", payload, 0)

            depth_m = distance_mm / 1000.0

            if 0.05 < depth_m < 10:

                results.append({
                    "t": ping_index * 0.1,   
                    "depth": depth_m,
                    "confidence": confidence
                })

                ping_index += 1

        except:
            i += 1

    return results
