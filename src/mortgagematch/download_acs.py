import pandas as pd
import requests
from pathlib import Path

RAW_OUT = Path("data/raw/acs_il_county.csv")

# ACS 5-year endpoint (choose a recent stable year; 2022 is common and complete)
ACS_YEAR = 2022
BASE = f"https://api.census.gov/data/{ACS_YEAR}/acs/acs5"
#keeping more than we need right now, so that it might be of help in the later part of our project
VARS = {
    "B01003_001E": "population", "B19013_001E": "median_household_income","B17001_002E": "poverty_count",
    "B17001_001E": "poverty_universe","B23025_005E": "unemployed","B23025_003E": "labor_force","B15003_022E": "bachelors",
    "B15003_023E": "masters","B15003_024E": "professional","B15003_025E": "doctorate","B15003_001E": "education_universe",
    "B25003_002E": "owner_occupied","B25003_003E": "renter_occupied","B25003_001E": "occupied_housing_units",
    "B25064_001E": "median_gross_rent","B25077_001E": "median_home_value",
}

def fetch_acs_il_counties() -> pd.DataFrame:
    get_vars = ",".join(["NAME"] + list(VARS.keys()))

    #making url from base year 
    url = f"{BASE}?get={get_vars}&for=county:*&in=state:17"

    response = requests.get(url, timeout=60)
    if response.status_code != 200:
        return
    data = response.json()

    df = pd.DataFrame(data[1:], columns=data[0])

    # renaming variable columns
    df = df.rename(columns=VARS)
    df = df.rename(columns={"county": "county_code", "NAME": "county_name"})

    # keep county_code as 3-digit string
    df["county_code"] = df["county_code"].astype(str)
    df["county_code"] = df["county_code"].str.zfill(3)

    # convert numeric columns
    for c in VARS.values():
        df[c] = pd.to_numeric(df[c], errors="coerce")

    # computing the ratios which will be used for visualization
    df["poverty_rate"] = (df["poverty_count"] / df["poverty_universe"]).round(4)
    df["unemployment_rate"] = (df["unemployed"] / df["labor_force"]).round(4)

    df["bachelors_plus"] = (df["bachelors"] + df["masters"] + df["professional"] + df["doctorate"])
    df["bachelors_plus_rate"] = (df["bachelors_plus"] / df["education_universe"]).round(4)

    df["homeownership_rate"] = (df["owner_occupied"] / df["occupied_housing_units"]).round(4)

    RAW_OUT.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(RAW_OUT, index=False)

if __name__ == "__main__":
    fetch_acs_il_counties()
