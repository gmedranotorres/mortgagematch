from pathlib import Path

BASE_DIR = Path(__file__).parent.parent 
DATA_DIR = BASE_DIR / "data"
RAW_DIR = DATA_DIR / "raw"
PROCESSED_DIR = DATA_DIR / "processed"
REPORTS_DIR = BASE_DIR / "reports"

DEFAULT_YEAR = 2024
MIN_LENDER_N = 50
FILENAME = "hmda_il_2024_main.csv"