from pathlib import Path

# This makes paths work no matter where you run the command from.
# File is: <repo>/src/mortgagematch/config.py
# parents[2] = <repo>
PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_DIR = PROJECT_ROOT / "data"
RAW_DIR = DATA_DIR / "raw"
PROCESSED_DIR = DATA_DIR / "processed"
REPORTS_DIR = PROJECT_ROOT / "reports"

DEFAULT_YEAR = 2024
MIN_LENDER_N = 50
