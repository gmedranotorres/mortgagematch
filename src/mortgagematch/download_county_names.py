import pandas as pd
import requests
from pathlib import Path

OUT = Path("data/raw/il_county_names.csv")

def main():
    # Illinois FIPS is 17
    IL_STATE_FIPS = "17"

    # Census API: get county names for Illinois
    # It returns 3 useful fields:
    # NAME  -> "Cook County, Illinois"
    # state -> "17"
    # county -> "031" (but sometimes comes in as "31")
    url = "https://api.census.gov/data/2022/acs/acs5?get=NAME&for=county:*&in=state:17"

    print("Downloading county names from Census...")
    r = requests.get(url, timeout=60)
    r.raise_for_status()

    data = r.json()
    df = pd.DataFrame(data[1:], columns=data[0])

    # Make county always 3 digits ("1" -> "001")
    df["county"] = df["county"].astype(str).str.zfill(3)

    # Make ONE code that matches HMDA: 5-digit county FIPS = state + county
    # Example: "17" + "031" = "17031"
    df["county_code"] = IL_STATE_FIPS + df["county"]

    # Keep only what we need
    df = df[["county_code", "NAME"]]

    # Save the file
    OUT.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT, index=False)

    print("Saved:", OUT)
    print(df.head(10))

if __name__ == "__main__":
    main()
