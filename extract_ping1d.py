from brping import PingParser
import struct
from collections import Counter


def extract_pingviewer_serial_bytes(filename):
    with open(filename, "rb") as f:
        data = f.read()

    idx = 0
    while idx < len(data) - 8:
        try:
            s = data[idx:idx+8].decode("ascii")
            if s[2] == ":" and s[5] == ":":
                break
        except:
            pass
        idx += 1

    if idx >= len(data):
        raise RuntimeError("No timestamp found")

    pos = idx

    while pos < len(data) - 12:
        pos += 8
        size = struct.unpack_from(">I", data, pos)[0]
        pos += 4
        chunk = data[pos:pos+size]
        pos += size
        yield chunk


parser = PingParser()
ids = Counter()

for chunk in extract_pingviewer_serial_bytes("bucket.bin"):
    for b in chunk:
        mid = parser.parse_byte(bytes([b]))
        if mid:
            ids[mid] += 1

print("Found message IDs:")
for k, v in ids.items():
    print(k, v)
