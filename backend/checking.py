import struct

PING1D_DISTANCE_MSG = 1300


def read_packets(filename):
    with open(filename, "rb") as f:
        data = f.read()

    i = 0
    N = len(data)

    while i < N - 8:

        # Look for "BR"
        if data[i] != 66 or data[i+1] != 82:
            i += 1
            continue

        try:
            payload_len = struct.unpack_from("<H", data, i+2)[0]
            msg_id = struct.unpack_from("<H", data, i+4)[0]
            src = data[i+6]
            dst = data[i+7]

            payload_start = i + 8
            payload_end = payload_start + payload_len

            payload = data[payload_start:payload_end]

            checksum = struct.unpack_from("<H", data, payload_end)[0]

            yield {
                "msg_id": msg_id,
                "payload": payload,
                "checksum": checksum
            }

            i = payload_end + 2

        except:
            i += 1


def decode_ping1d(payload):
    """
    Ping1D distance payload layout (little endian):

    uint32 distance_mm
    uint16 confidence
    uint16 transmit_duration
    uint32 ping_number
    """

    if len(payload) < 12:
        return None

    distance_mm, confidence, tx, ping_num = struct.unpack_from("<IHHI", payload, 0)

    return {
        "distance_m": distance_mm / 1000.0,
        "confidence": confidence,
        "ping_number": ping_num
    }


if __name__ == "__main__":

    filename = "/Users/bhashatyagi/Documents/usv_autonomy/logs/sonar/20190915-164429253.bin"   # CHANGE THIS

    for pkt in read_packets(filename):

        if pkt["msg_id"] == PING1D_DISTANCE_MSG:

            d = decode_ping1d(pkt["payload"])
            if not d:
                continue

            print("\nHeader:")
            print(" message_id:", pkt["msg_id"])

            print("Payload:")
            print(" distance:", d["distance_m"], "m")
            print(" confidence:", d["confidence"])
            print(" ping_number:", d["ping_number"])

            print("Checksum:", pkt["checksum"])
