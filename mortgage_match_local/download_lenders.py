import pandas as pd
import requests

from config import RAW_DIR, DEFAULT_YEAR

# HMDA "filers" endpoint: list of institutions for a year
BASE_URL = "https://ffiec.cfpb.gov/v2/reporting/filers"


def main():
    year = DEFAULT_YEAR
    url = f"{BASE_URL}/{year}"

    print("Downloading lender list from:", url)
    RAW_DIR.mkdir(parents=True, exist_ok=True)

    r = requests.get(url, timeout=120)
    r.raise_for_status()
    data = r.json()

    # The JSON is a list of filers
    df = pd.DataFrame(data)

    out_file = RAW_DIR / f"hmda_lenders_{year}.csv"
    df.to_csv(out_file, index=False)
    print("Saved:", out_file)


if __name__ == "__main__":
    main()
