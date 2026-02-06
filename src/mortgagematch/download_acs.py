import pandas as pd
import requests
from pathlib import Path

RAW_OUT = Path("data/raw/acs_il_county.csv")

# ACS 5-year endpoint (choose a recent stable year; 2022 is common and complete)
ACS_YEAR = 2022
BASE = f"https://api.census.gov/data/{ACS_YEAR}/acs/acs5"

# Variable codes (simple & high-signal)
VARS = {
    "B01003_001E": "population",                         # total population
    "B19013_001E": "median_household_income",            # median HH income
    "B17001_002E": "poverty_count",                      # below poverty
    "B17001_001E": "poverty_universe",                   # poverty universe
    "B23025_005E": "unemployed",                         # unemployed
    "B23025_003E": "labor_force",                        # labor force
    "B15003_022E": "bachelors",                          # bachelor's
    "B15003_023E": "masters",
    "B15003_024E": "professional",
    "B15003_025E": "doctorate",
    "B15003_001E": "education_universe",                 # education universe (25+)
    "B25003_002E": "owner_occupied",                     # owner occupied
    "B25003_003E": "renter_occupied",                    # renter occupied
    "B25003_001E": "occupied_housing_units",             # occupied housing units
    "B25064_001E": "median_gross_rent",                   # median rent
    "B25077_001E": "median_home_value",                  # median home value
}

def fetch_acs_il_counties() -> pd.DataFrame:
    get_vars = ",".join(["NAME"] + list(VARS.keys()))
    # Illinois state FIPS = 17
    url = f"{BASE}?get={get_vars}&for=county:*&in=state:17"

    r = requests.get(url, timeout=60)
    r.raise_for_status()
    data = r.json()

    df = pd.DataFrame(data[1:], columns=data[0])

    # Rename variable columns
    df = df.rename(columns=VARS)
    df = df.rename(columns={"county": "county_code", "NAME": "county_name"})

    # Keep county_code as 3-digit string
    df["county_code"] = df["county_code"].astype(str).str.zfill(3)

    # Convert numeric columns
    for c in VARS.values():
        df[c] = pd.to_numeric(df[c], errors="coerce")

    # Derived rates (safe, readable)
    df["poverty_rate"] = (df["poverty_count"] / df["poverty_universe"]).round(4)
    df["unemployment_rate"] = (df["unemployed"] / df["labor_force"]).round(4)

    df["bachelors_plus"] = (
        df["bachelors"] + df["masters"] + df["professional"] + df["doctorate"]
    )
    df["bachelors_plus_rate"] = (df["bachelors_plus"] / df["education_universe"]).round(4)

    df["homeownership_rate"] = (df["owner_occupied"] / df["occupied_housing_units"]).round(4)

    return df


def main():
    RAW_OUT.parent.mkdir(parents=True, exist_ok=True)
    df = fetch_acs_il_counties()
    df.to_csv(RAW_OUT, index=False)
    print("Saved:", RAW_OUT)
    print("Rows/Cols:", df.shape)
    print(df.head(3))

if __name__ == "__main__":
    main()
