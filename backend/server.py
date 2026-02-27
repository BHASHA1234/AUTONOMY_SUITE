from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware

import asyncio
import json
import os

# ===============================
# Internal modules
# ===============================
from backend.gps_reader import GPSReader
from backend.boundary_recorder import BoundaryRecorder
from backend.geojson_utils import load_boundary_from_geojson
from backend.path_planner import generate_lawnmower_path
from backend.survey_data_reader import read_survey_bin
from backend.survey_runner import SurveyRunner
from backend.interpolation import generate_depth_grid
from backend.volume_calculator import compute_pond_volume

# Ping1D bucket
from backend.ping1d_reader import read_ping1d_packets
from backend.bucket_volume import compute_bucket_volume

# ===============================
# Paths
# ===============================
BOUNDARY_FILE = "boundary.geojson"
SURVEY_BIN_FILE = "survey_data.bin"

BUCKET_FILE = "/Users/bhashatyagi/Documents/usv_autonomy/bucket.bin"

# ===============================
# App setup
# ===============================
app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ===============================
# Global objects
# ===============================
gps = GPSReader()
boundary_recorder = BoundaryRecorder(min_distance_m=1.5)

# ===============================
#  GPS LIVE STREAM
# ===============================
@app.websocket("/gps")
async def gps_stream(ws: WebSocket):
    await ws.accept()
    print("🛰️ GPS WebSocket connected")

    try:
        while True:
            g = gps.read()

            boundary_recorder.add_gps(g["lat"], g["lon"])

            await ws.send_json({
                "lat": g["lat"],
                "lon": g["lon"],
                "boundary": boundary_recorder.get_boundary()
            })

            await asyncio.sleep(1)

    except WebSocketDisconnect:
        print("⚠️ GPS WebSocket disconnected")


# ===============================
#  SAVE BOUNDARY
# ===============================
@app.post("/boundary/save")
async def save_boundary(req: Request):

    points = await req.json()
    if not points:
        return JSONResponse({"error": "No boundary points"}, status_code=400)

    geojson = {
        "type": "FeatureCollection",
        "features": [{
            "type": "Feature",
            "geometry": {
                "type": "Polygon",
                "coordinates": [[
                    [p["lon"], p["lat"]] for p in points + [points[0]]
                ]]
            },
            "properties": {}
        }]
    }

    with open(BOUNDARY_FILE, "w") as f:
        json.dump(geojson, f, indent=2)

    if os.path.exists(SURVEY_BIN_FILE):
        os.remove(SURVEY_BIN_FILE)

    return {"status": "saved", "points": len(points)}


# ===============================
# LOAD BOUNDARY
# ===============================
@app.get("/boundary")
def get_boundary():

    if not os.path.exists(BOUNDARY_FILE):
        return JSONResponse({"error": "Boundary not found"}, status_code=404)

    with open(BOUNDARY_FILE, "r") as f:
        return JSONResponse(json.load(f))


# ===============================
# GENERATE SURVEY PATH
# ===============================
@app.get("/survey/path")
def get_survey_path():

    if not os.path.exists(BOUNDARY_FILE):
        return JSONResponse({"error": "Boundary not found"}, status_code=404)

    boundary_data = load_boundary_from_geojson(BOUNDARY_FILE)
    path = generate_lawnmower_path(boundary_data, spacing_m=5.0)

    return [{"lat": lat, "lon": lon} for lat, lon in path]


# ===============================
#  SURVEY DATA GRID
# ===============================
@app.get("/survey/data")
def get_survey_data():

    if not os.path.exists(SURVEY_BIN_FILE):
        return JSONResponse([])

    samples = read_survey_bin(SURVEY_BIN_FILE)

    if not samples:
        return JSONResponse([])

    boundary_poly = load_boundary_from_geojson(BOUNDARY_FILE)

    grid = generate_depth_grid(
        polygon=boundary_poly,
        samples=samples,
        step_deg=0.00002
    )

    return JSONResponse(grid)


# ===============================
#  RUN SURVEY (using bucket file as sonar source)
# ===============================
@app.post("/survey/run")
def run_survey():

    if not os.path.exists(BOUNDARY_FILE):
        return JSONResponse({"error": "Boundary not found"}, status_code=400)

    runner = SurveyRunner(
        boundary_file=BOUNDARY_FILE,
        output_file=SURVEY_BIN_FILE,
        ping_log_file=BUCKET_FILE
    )

    runner.run()

    return {"status": "survey completed"}


# ===============================
#  POND VOLUME
# ===============================
@app.get("/survey/volume")
def get_pond_volume():

    if not os.path.exists(SURVEY_BIN_FILE):
        return JSONResponse({"error": "No survey data"}, status_code=400)

    points = read_survey_bin(SURVEY_BIN_FILE)

    if not points:
        return JSONResponse({"error": "Empty survey"}, status_code=400)

    step_deg = 0.00002

    volume_m3 = compute_pond_volume(points, step_deg)

    return {
        "volume_m3": round(volume_m3, 2),
        "volume_liters": round(volume_m3 * 1000, 0),
        "num_cells": len(points)
    }


# ===============================
#  BUCKET DEPTHS (REAL Ping1D)
# ===============================
@app.get("/bucket/depths")
def bucket_depths():

    samples = read_ping1d_packets(BUCKET_FILE)

    if not samples:
        return JSONResponse({"error": "No Ping1D packets"}, status_code=400)

    depths = [s["depth"] for s in samples]

    return {
        "count": len(depths),
        "min": min(depths),
        "max": max(depths),
        "avg": sum(depths) / len(depths),
        "depths": depths
    }


# ===============================
#  BUCKET VOLUME
# ===============================
@app.get("/bucket/volume")
def bucket_volume():

    result = compute_bucket_volume(
        logfile=BUCKET_FILE,
        diameter_cm=24
    )

    return result
from backend.gps_csv_reader import load_gps_csv
from backend.ping1d_bin_reader import extract_ping1d_series
from backend.survey_fusion import fuse_gps_sonar, write_survey_csv

@app.post("/survey/fuse")
def fuse_survey():
    gps = load_gps_csv("/Users/bhashatyagi/Documents/usv_autonomy/trajectory_latlon_time.csv")
    sonar = extract_ping1d_series("/Users/bhashatyagi/Documents/usv_autonomy/bucket.bin")

    fused = fuse_gps_sonar(gps, sonar)

    write_survey_csv(fused, "survey_fused.csv")

    return {
        "points": len(fused),
        "file": "survey_fused.csv"
    }
