import time
import struct

from backend.raw_depth_viewer import extract_raw_depths
from backend.geojson_utils import load_boundary_from_geojson
from backend.path_planner import generate_lawnmower_path


class SurveyRunner:

    def __init__(self, boundary_file, output_file, ping_log_file):
        self.boundary_file = boundary_file
        self.output_file = output_file
        self.ping_log_file = ping_log_file

    def run(self):

        print("Survey started (bucket replay mode)")

        boundary = load_boundary_from_geojson(self.boundary_file)

        path = generate_lawnmower_path(boundary, spacing_m=5.0)
        print(f" Path points: {len(path)}")

        depths = extract_raw_depths(self.ping_log_file)

        if not depths:
            raise RuntimeError("No bucket depths found")

        print(f" Bucket samples: {len(depths)}")

        depth_idx = 0

        with open(self.output_file, "wb") as f:
            for lat, lon in path:
                depth = depths[depth_idx % len(depths)]
                depth_idx += 1

                record = struct.pack(
                    "<ddd f",
                    time.time(),
                    lat,
                    lon,
                    float(depth)
                )

                f.write(record)

        print(" survey_data.bin generated from bucket.bin")
