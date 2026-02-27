import struct

PING_DISTANCE_MSG_ID = 1300  # Ping1D distance message

def extract_ping1d_series(filename, assumed_hz=20.0):
    """
    Returns:
    [
      { "t": seconds, "depth": meters, "confidence": int }
    ]
    """

    samples = []
    ping_idx = 0

    with open(filename, "rb") as f:
        data = f.read()

    i = 0
    while i < len(data) - 8:
        if data[i:i+2] == b"BR":
            payload_len = struct.unpack_from("<H", data, i+2)[0]
            msg_id = struct.unpack_from("<H", data, i+4)[0]

            if msg_id == PING_DISTANCE_MSG_ID:
                payload = data[i+8:i+8+payload_len]

                distance_mm = struct.unpack_from("<H", payload, 0)[0]
                confidence = payload[2]

                depth_m = distance_mm / 1000.0
                t = ping_idx / assumed_hz

                samples.append({
                    "t": t,
                    "depth": depth_m,
                    "confidence": confidence
                })

                ping_idx += 1

            i += 8 + payload_len
        else:
            i += 1

    return samples