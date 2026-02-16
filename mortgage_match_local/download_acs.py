import pandas as pd
import requests

from config import RAW_DIR

RAW_OUT = RAW_DIR / "acs_il_county.csv"

# ACS 5-year endpoint (choose a recent stable year; 2022 is common and complete)
ACS_YEAR = 2022
BASE = f"https://api.census.gov/data/{ACS_YEAR}/acs/acs5"

# Variable codes (simple & high-signal)
VARS = {
    "B01003_001E": "population",
    "B19013_001E": "median_household_income",
    "B17001_002E": "poverty_count",
    "B23025_005E": "unemployed",
    "B23025_003E": "labor_force",
    "B15003_022E": "bachelors",
    "B15003_023E": "masters",
    "B15003_024E": "professional",
    "B15003_025E": "doctorate",
    "B25003_002E": "owner_occupied",
    "B25003_001E": "housing_total",
    "B25064_001E": "median_gross_rent",
    "B25077_001E": "median_home_value",
}

def safe_div(n, d):
    return None if (d is None or d == 0) else n / d

def main():
    RAW_DIR.mkdir(parents=True, exist_ok=True)

    # Illinois FIPS
    state = "17"

    var_list = ["NAME"] + list(VARS.keys())
    get_vars = ",".join(var_list)

    url = f"{BASE}?get={get_vars}&for=county:*&in=state:{state}"
    print("Fetching ACS data:", url)

    r = requests.get(url, timeout=60)
    r.raise_for_status()
    data = r.json()

    header = data[0]
    rows = data[1:]
    df = pd.DataFrame(rows, columns=header)

    # Rename columns
    df = df.rename(columns=VARS)

    # county_code: make a 3-digit string to match HMDA county_code
    df["county_code"] = df["county"].astype(str).str.zfill(3)

    # county_name: "Cook County, Illinois" -> "Cook"
    df["county_name"] = df["NAME"].str.replace(", Illinois", "", regex=False)

    # Convert numeric columns
    for c in VARS.values():
        df[c] = pd.to_numeric(df[c], errors="coerce")

    # Build rates
    df["poverty_rate"] = df.apply(lambda x: safe_div(x["poverty_count"], x["population"]), axis=1)
    df["unemployment_rate"] = df.apply(lambda x: safe_div(x["unemployed"], x["labor_force"]), axis=1)

    # Bachelor's+ rate
    df["bachelors_plus"] = df[["bachelors","masters","professional","doctorate"]].sum(axis=1)
    # Total population 25+ is not directly here; this is an approximation using population.
    df["bachelors_plus_rate"] = df.apply(lambda x: safe_div(x["bachelors_plus"], x["population"]), axis=1)

    df["homeownership_rate"] = df.apply(lambda x: safe_div(x["owner_occupied"], x["housing_total"]), axis=1)

    out_cols = [
        "county_code",
        "county_name",
        "population",
        "median_household_income",
        "poverty_rate",
        "unemployment_rate",
        "bachelors_plus_rate",
        "homeownership_rate",
        "median_gross_rent",
        "median_home_value",
    ]

    df[out_cols].to_csv(RAW_OUT, index=False)
    print("Saved:", RAW_OUT)

if __name__ == "__main__":
    main()
