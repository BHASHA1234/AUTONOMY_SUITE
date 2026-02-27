import struct
import time

class PingViewerLogger:
    def __init__(self, filepath):
        self.file = open(filepath, "wb")
        self._write_header()

    def _write_string(self, s: str):
        data = s.encode("utf-8")
        self.file.write(struct.pack(">I", len(data)))
        self.file.write(data)

    def _write_header(self):
        # Magic
        self._write_string("PingViewer sensor log file")

        # Version
        self.file.write(struct.pack(">I", 1))

        # Build info (fake but valid)
        self._write_string("fakehash123")
        self._write_string("2026-01-01T00:00:00")
        self._write_string("development")

        # OS info
        self._write_string("Linux")
        self._write_string("simulated")

        # Sensor info
        self.file.write(struct.pack(">II", 1, 1))  # family, type

    def log_bytes(self, raw_bytes: bytes):
        timestamp = time.strftime("%H:%M:%S.") + f"{int(time.time()*1000)%1000:03d}"
        ts_bytes = timestamp.encode("utf-8")

        self.file.write(struct.pack(">I", len(ts_bytes)))
        self.file.write(ts_bytes)

        self.file.write(struct.pack(">I", len(raw_bytes)))
        self.file.write(raw_bytes)

        self.file.flush()
