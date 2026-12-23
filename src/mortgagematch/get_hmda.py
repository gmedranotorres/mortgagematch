import pandas as pd
import requests

from .config import DEFAULT_YEAR, RAW_DIR

HMDA_CSV_BASE = "https://ffiec.cfpb.gov/v2/data-browser-api/view/csv"
#for lenders LEI and name only
LENDERS_URL_BASE = "https://ffiec.cfpb.gov/v2/reporting/filers"


def get_hmda_il(year: int = DEFAULT_YEAR):
    #codes for origination and denial are 1 and 3 used in HMDA
    state = "IL"
    actions_taken = "1,3"
    #building the API link
    url = f"{HMDA_CSV_BASE}?states={state}&years={year}&actions_taken={actions_taken}"

    response = requests.get(url, timeout=300)
    response.raise_for_status()

    #saving the CSV file
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    out = RAW_DIR / f"hmda_{year}.csv"
    out.write_bytes(response.content)


def get_lenders(year: int = DEFAULT_YEAR):
    url = f"{LENDERS_URL_BASE}/{year}"

    response = requests.get(url, timeout=60)
    response.raise_for_status()
    data = response.json()

    #converting the JSON to a table
    lenders = data.get("institutions", [])
    if not lenders:
        raise ValueError(f"No lenders returned for {year}")

    df = pd.DataFrame(lenders)

    #keeping only lei and name
    df = df[["lei", "name"]].rename(columns={"name": "lender_name"})

    RAW_DIR.mkdir(parents=True, exist_ok=True)
    out = RAW_DIR / f"hmda_lenders_{year}.csv"
    df.to_csv(out, index=False)


if __name__ == "__main__":
    get_hmda_il()
    get_lenders()