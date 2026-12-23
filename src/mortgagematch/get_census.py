import pandas as pd
import requests

from .config import RAW_DIR

ACS_YEAR = 2022
STATE_FIPS = "17"
BASE = f"https://api.census.gov/data/{ACS_YEAR}/acs/acs5"

#we are keeping more factors now for any need later
VARS = {
    "B01003_001E": "population",
    "B19013_001E": "median_household_income",
    "B17001_002E": "poverty_count",
    "B17001_001E": "poverty_universe",
    "B23025_005E": "unemployed",
    "B23025_003E": "labor_force",
    "B15003_022E": "bachelors",
    "B15003_023E": "masters",
    "B15003_024E": "professional",
    "B15003_025E": "doctorate",
    "B15003_001E": "education_universe",
    "B25003_002E": "owner_occupied",
    "B25003_003E": "renter_occupied",
    "B25003_001E": "occupied_housing_units",
    "B25064_001E": "median_gross_rent",
    "B25077_001E": "median_home_value",
}


def get_acs_il_counties():
    get_vars = ",".join(["NAME"] + list(VARS.keys()))
    #making url from base year 
    url = f"{BASE}?get={get_vars}&for=county:*&in=state:{STATE_FIPS}"

    response = requests.get(url, timeout=60)
    response.raise_for_status()
    data = response.json()

    df = pd.DataFrame(data[1:], columns=data[0])
    # renaming variable columns
    df = df.rename(columns=VARS)
    df = df.rename(columns={"NAME": "county_name", "county": "county_code"})

    # keeping county_code as 3 digit string for matching with other data sources
    df["county_code"] = df["county_code"].astype(str)
    df["county_code"] = df["county_code"].str.zfill(3)

    #convert numeric columns
    for col in VARS.values():
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # computing the ratios which will be used for visualization
    df["poverty_rate"] = (df["poverty_count"] / df["poverty_universe"]).round(4)
    df["unemployment_rate"] = (df["unemployed"] / df["labor_force"]).round(4)

    df["bachelors_plus"] = (df["bachelors"] + df["masters"] + df["professional"] + df["doctorate"])
    df["bachelors_plus_rate"] = (df["bachelors_plus"] / df["education_universe"]).round(4)

    df["homeownership_rate"] = (df["owner_occupied"] / df["occupied_housing_units"]).round(4)


    RAW_DIR.mkdir(parents=True, exist_ok=True)
    (RAW_DIR / "acs_il_county.csv").write_text(df.to_csv(index=False))


def get_il_county_names():
    url = f"{BASE}?get=NAME&for=county:*&in=state:{STATE_FIPS}"

    r = requests.get(url, timeout=60)
    r.raise_for_status()
    data = r.json()

    df = pd.DataFrame(data[1:], columns=data[0])
    #because in some of our data sources the county code is 
    #5 digits and for others the first 2 '17' is not there.
    df["county"] = df["county"].astype(str)
    df["county"] = df["county"].str.zfill(3)
    # now adding the state code before the above to make it consistent
    df["county_code"] = STATE_FIPS + df["county"]
    df = df[["county_code", "NAME"]].rename(columns={"NAME": "county_name"})
    df["county_name"] = df["county_name"].str.removesuffix(", Illinois")

    RAW_DIR.mkdir(parents=True, exist_ok=True)
    (RAW_DIR / "il_county_names.csv").write_text(df.to_csv(index=False))


if __name__ == "__main__":
    get_acs_il_counties()
    get_il_county_names()