import os

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "data"

OUTPUT_DIR = BASE_DIR / "outputs"

PROMPTS_DIR = BASE_DIR / "prompts"

DATA_DIR.mkdir(parents=True, exist_ok=True)

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

PROMPTS_DIR.mkdir(parents=True, exist_ok=True)

SYNTHETIC_EVENTS_FILE = DATA_DIR / "synthetic_events.json"

PRODUCT_CATALOGUE_FILE = DATA_DIR / "product_catalogue.json"

OCCASION_DETECTION_FILE = OUTPUT_DIR / "occasion_detection_results.json"

CAMPAIGN_SCHEDULE_FILE = OUTPUT_DIR / "campaign_schedule.json"

EVALUATION_REPORT_FILE = OUTPUT_DIR / "evaluation_report.json"

TEST_RESULTS_FILE = OUTPUT_DIR / "test-results.json"

SIMULATION_TODAY = "2026-05-26"

SIMULATION_WINDOW_DAYS = 30

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")

