# backend/bucket_log_reader.py

import struct

PING_DISTANCE_MSG = 1211  # Ping1D distance


def extract_bucket_depths(filename):
    depths = []

    with open(filename, "rb") as f:
        data = f.read()

    i = 0
    N = len(data)

    while i < N - 12:

        # Look for 'BR' header
        if data[i:i+2] != b"BR":
            i += 1
            continue

        try:
            # PingViewer framing:
            # BR | version(1) | msg_id(uint16) | payload_len(uint16) | src | dst
            header = struct.unpack_from("<2sBHHBB", data, i)

            _, version, msg_id, payload_len, src, dst = header

            payload_start = i + 8
            payload_end = payload_start + payload_len

            if payload_end > N:
                break

            payload = data[payload_start:payload_end]

            # ✅ Only care about Ping1D distance
            if msg_id == PING_DISTANCE_MSG and len(payload) >= 6:
                dist_mm, confidence = struct.unpack_from("<IH", payload, 0)

                # basic sanity
                if 10 < dist_mm < 5000:
                    depths.append(dist_mm / 1000.0)  # meters

            i = payload_end

        except Exception:
            i += 1

    if not depths:
        raise RuntimeError("No Ping1D distance packets found")

    return depths
