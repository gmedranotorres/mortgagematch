import os
import requests
import pandas as pd

# HMDA "filers" endpoint: gives list of institutions for a year
# Docs: Institutions API
# Endpoint: https://ffiec.cfpb.gov/v2/reporting/filers/{year}
BASE_URL = "https://ffiec.cfpb.gov/v2/reporting/filers"


def main():
    year = 2024

    # 1) Build the URL
    url = f"{BASE_URL}/{year}"

    # 2) Download JSON
    print("Downloading lender list from:")
    print(url)

    r = requests.get(url, timeout=60)
    r.raise_for_status()
    data = r.json()

    # 3) Convert JSON to a table
    # Expected format: {"institutions": [{"lei": "...", "name": "...", "period": "2024"}, ...]}
    institutions = data.get("institutions", [])
    if not institutions:
        print("No institutions returned. Something may have changed.")
        return

    df = pd.DataFrame(institutions)

    # 4) Keep only what we need (lei + name)
    df = df[["lei", "name"]].rename(columns={"name": "lender_name"})

    # 5) Save to CSV
    os.makedirs("data/raw", exist_ok=True)
    out_file = f"data/raw/hmda_lenders_{year}.csv"
    df.to_csv(out_file, index=False)

    print("Saved:", out_file)
    print("First 5 rows:")
    print(df.head())


if __name__ == "__main__":
    main()