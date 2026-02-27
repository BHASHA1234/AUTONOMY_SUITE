import struct

# Ping1D distance message ID (from your logs)
PING_DISTANCE_MSG_ID = 1213


class PingLogReplay:
    def __init__(self, filepath):
        self.filepath = filepath
        self._open_file()

    def _open_file(self):
        self.file = open(self.filepath, "rb")
        self._skip_header()

    def _read_string(self):
        size_bytes = self.file.read(4)
        if not size_bytes:
            raise EOFError
        size = struct.unpack(">I", size_bytes)[0]
        return self.file.read(size)

    def _skip_header(self):
        # Ping Viewer log header (documented format)
        self._read_string()   # magic
        self.file.read(4)     # version
        self._read_string()   # commit
        self._read_string()   # build date
        self._read_string()   # tag
        self._read_string()   # os name
        self._read_string()   # os version
        self.file.read(8)     # sensor family + type

    def get_next_frame(self):
        """
        Returns:
          dict with keys: depth_m, confidence
        This function blocks until a real distance packet is found.
        """
        while True:
            hdr = self.file.read(4)
            if not hdr:
                # Loop log forever
                self.file.close()
                self._open_file()
                continue

            # Timestamp string
            ts_len = struct.unpack(">I", hdr)[0]
            self.file.read(ts_len)

            # Serial buffer chunk
            data_len = struct.unpack(">I", self.file.read(4))[0]
            data = self.file.read(data_len)

            i = 0
            while i + 12 <= len(data):
                if data[i:i+2] != b"BR":
                    i += 1
                    continue

                payload_len = struct.unpack("<H", data[i+2:i+4])[0]
                msg_id = struct.unpack("<H", data[i+4:i+6])[0]

                total_len = 8 + payload_len
                if i + total_len > len(data):
                    break

                payload = data[i+8:i+8+payload_len]

                if msg_id == PING_DISTANCE_MSG_ID and len(payload) >= 5:
                    distance_mm = struct.unpack("<I", payload[0:4])[0]
                    confidence = payload[4]

                    return {
                        "depth_m": distance_mm / 1000.0,
                        "confidence": confidence
                    }

                i += total_len
