import pandas as pd
import requests

from config import RAW_DIR

OUT = RAW_DIR / "il_county_names.csv"


def main():
    RAW_DIR.mkdir(parents=True, exist_ok=True)

    IL_STATE_FIPS = "17"
    url = f"https://api.census.gov/data/2022/acs/acs5?get=NAME&for=county:*&in=state:{IL_STATE_FIPS}"

    print("Downloading county names:", url)
    r = requests.get(url, timeout=60)
    r.raise_for_status()
    data = r.json()

    header = data[0]
    rows = data[1:]
    df = pd.DataFrame(rows, columns=header)

    df["county_code"] = df["county"].astype(str).str.zfill(3)
    df["county_name"] = df["NAME"].str.replace(" County, Illinois", "", regex=False)

    df[["county_code", "county_name"]].to_csv(OUT, index=False)
    print("Saved:", OUT)


if __name__ == "__main__":
    main()
