import time

class SurveyRunner:
    def __init__(self, path, sonar_reader):
        self.path = path
        self.sonar = sonar_reader
        self.index = 0

    def step(self):
        if self.index >= len(self.path):
            return None

        lat, lon = self.path[self.index]
        sonar_data = self.sonar.read_frame()

        record = {
            "t": time.time(),
            "lat": lat,
            "lon": lon,
            "depth": sonar_data["depth_m"],
            "confidence": sonar_data["confidence"]
        }

        self.index += 1
        return record
