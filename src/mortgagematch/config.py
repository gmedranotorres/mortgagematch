from pathlib import Path

# data lives in src/data
BASE_DIR = Path(__file__).parent.parent
DATA_DIR = BASE_DIR / "data"
RAW_DIR = DATA_DIR / "raw"
PROCESSED_DIR = DATA_DIR / "processed"

DEFAULT_YEAR = 2024
MIN_LENDER_N = 50
FILENAME = f"hmda_il_{DEFAULT_YEAR}_main.csv"
