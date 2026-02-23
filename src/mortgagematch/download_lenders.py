import requests
import pandas as pd
from .config import RAW_DIR, DEFAULT_YEAR


BASE_URL = "https://ffiec.cfpb.gov/v2/reporting/filers"


def main():
    year = 2024

    #build the URL
    url = f"{BASE_URL}/{year}"
    response = requests.get(url, timeout=60)
    if response.status_code != 200:
        return
    data = response.json()

    #converting the JSON to a table
    lenders = data.get("institutions", [])
    if not lenders:
        return

    df = pd.DataFrame(lenders)

    #keeping only lei and name
    df = df[["lei", "name"]].rename(columns={"name": "lender_name"})

    #saving it to CSV
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    out_file = RAW_DIR / f"hmda_lenders_{year}.csv"
    df.to_csv(out_file, index=False)

if __name__ == "__main__":
    main()