import serial
import struct

PING_DISTANCE_MSG_ID = 1213


class SonarUARTReader:
    def __init__(self, port, baud=115200):
        print("🔌 Opening sonar UART on", port)
        self.ser = serial.Serial(port, baud, timeout=1)
        self.buffer = bytearray()

    def read_frame(self):
        while True:
            b = self.ser.read(1)
            if not b:
                continue

            self.buffer += b

            # Look for Ping packet start
            while len(self.buffer) >= 8:
                if self.buffer[0:2] != b"BR":
                    self.buffer.pop(0)
                    continue

                payload_len = struct.unpack("<H", self.buffer[2:4])[0]
                msg_id = struct.unpack("<H", self.buffer[4:6])[0]

                total_len = 8 + payload_len + 2  # header + payload + checksum

                if len(self.buffer) < total_len:
                    break  # wait for more bytes

                packet = self.buffer[:total_len]
                self.buffer = self.buffer[total_len:]

                if msg_id == PING_DISTANCE_MSG_ID and payload_len == 5:
                    payload = packet[8:13]

                    distance_mm = struct.unpack("<I", payload[0:4])[0]
                    confidence = payload[4]

                    return {
                        "depth_m": distance_mm / 1000.0,
                        "confidence": confidence
                    }
