import pandas as pd
import requests
from pathlib import Path

OUT = Path("data/raw/il_county_names.csv")

def main():
    IL_STATE_FIPS = "17"

    url = "https://api.census.gov/data/2022/acs/acs5?get=NAME&for=county:*&in=state:17"

    response = requests.get(url, timeout=60)
    if response.status_code != 200:
        return

    data = response.json()
    df = pd.DataFrame(data[1:], columns=data[0])

    #because in some of our data sources the county code is 5 digits and for others the first 2 '17' is not there.
    df["county"] = df["county"].astype(str)
    df["county"] = df["county"].str.zfill(3)

    # now adding the state code before the the above to make it consistent
    df["county_code"] = IL_STATE_FIPS + df["county"]
    df = df[["county_code", "NAME"]]

    # Saving the file
    OUT.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT, index=False)

if __name__ == "__main__":
    main()
