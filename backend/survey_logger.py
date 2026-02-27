import struct
import time

class SurveyLogger:
    """
    Binary format per record:
    double timestamp
    double latitude
    double longitude
    float  depth
    uint8  confidence
    """

    def __init__(self, bin_path="survey_data.bin", csv_path="survey_data.csv"):
        self.bin = open(bin_path, "wb")
        self.csv = open(csv_path, "w")

        self.csv.write("timestamp,lat,lon,depth,confidence\n")

    def log(self, record):
        self.bin.write(struct.pack(
            "<ddd f B",
            record["t"],
            record["lat"],
            record["lon"],
            record["depth"],
            record["confidence"]
        ))

        self.csv.write(
            f'{record["t"]},{record["lat"]},{record["lon"]},'
            f'{record["depth"]},{record["confidence"]}\n'
        )

    def close(self):
        self.bin.close()
        self.csv.close()
