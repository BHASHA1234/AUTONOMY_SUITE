from backend.geojson_utils import load_boundary_from_geojson
from backend.path_planner import generate_lawnmower_path
from backend.sonar_uart_reader import SonarUARTReader
from backend.survey_logger import SurveyLogger
from backend.survey_runner import SurveyRunner

# Load boundary
boundary = load_boundary_from_geojson("boundary.geojson")

# Generate survey path
path = generate_lawnmower_path(boundary, spacing=2.0)

print(f"Generated {len(path)} survey points")

#  Sonar (fake or real)
sonar = SonarUARTReader("/dev/ttys020")  # change for real sonar

#  Logger
logger = SurveyLogger(
    bin_path="survey_data.bin",
    csv_path="survey_data.csv"
)

#  Run survey
runner = SurveyRunner(path, sonar, logger)
runner.run()
