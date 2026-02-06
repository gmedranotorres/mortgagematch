import os

import pandas as pd
from pathlib import Path

from mortgagematch.config import DEFAULT_YEAR


def main():
    # Step 1: where the raw file is
    raw_file = f"data/raw/hmda_{DEFAULT_YEAR}.csv"

    # Step 2: check the raw file exists
    if not os.path.exists(raw_file):
        print("Missing file:", raw_file)
        print("Run: uv run python -m mortgagematch.download_hmda")
        return

    # Step 3: read the raw file
    print("Reading:", raw_file)
    df = pd.read_csv(raw_file, low_memory=False)
    print("Loaded rows/cols:", df.shape)

    # Step 4: keep only a few columns (makes everything faster)
    # These column names are taken from YOUR header line.
    keep = [
        "lei",
        "action_taken",
        "state_code",
        "county_code",
        "loan_amount",
        "income",
        "loan_purpose",
    ]

    df = df[keep].copy()

    # Step 5: filter to Illinois
    # In your file, Illinois appears as "IL" (not "17")
    df["state_code"] = df["state_code"].astype(str)
    df = df[df["state_code"] == "IL"].copy()
    print("After Illinois filter:", df.shape)

    # Step 6: keep only originated and denied
    # HMDA action_taken codes (common):
    # 1 = originated
    # 3 = denied
    df["action_taken"] = pd.to_numeric(df["action_taken"], errors="coerce")

    df["outcome"] = "other"
    df.loc[df["action_taken"] == 1, "outcome"] = "originated"
    df.loc[df["action_taken"] == 3, "outcome"] = "denied"

    df = df[df["outcome"].isin(["originated", "denied"])].copy()
    df["outcome_binary"] = (df["outcome"] == "originated").astype(int)
    print("After outcome filter:", df.shape)

    # Step 7: simple income bands
    def income_band(x):
        try:
            v = float(x)
        except:
            return "Unknown"

        if v < 50:
            return "<50k"
        elif v < 100:
            return "50-100k"
        elif v < 150:
            return "100-150k"
        else:
            return "150k+"

    def loan_band(x):
        # HMDA loan_amount is in DOLLARS (example: 250000)
        # We'll keep it in dollars and compare to dollar cutoffs.
        try:
            v = float(x)
        except:
            return "Unknown"

        if v < 150_000:
            return "<150k"
        elif v < 300_000:
            return "150k-300k"
        elif v < 500_000:
            return "300k-500k"
        elif v < 750_000:
            return "500k-750k"
        elif v < 1_000_000:
            return "750k-1M"
        elif v < 1_500_000:
            return "1M-1.5M"
        elif v < 2_000_000:
            return "1.5M-2M"
        else:
            return "2M+"
    df["income_band"] = df["income"].apply(income_band)
    df["loan_amount_band"] = df["loan_amount"].apply(loan_band)

    # Step 9: save to processed folder (CSV)
    os.makedirs("data/processed", exist_ok=True)
    out_file = f"data/processed/hmda_il_{DEFAULT_YEAR}_core.csv"
    
    # Step X: clean county_code so it looks like 001, 003, 031 (text, not numbers)

    # turn county_code into a number first (so "1.0" becomes 1)
    df["county_code"] = pd.to_numeric(df["county_code"], errors="coerce")

    # if it is missing, mark it as Unknown
    df["county_code"] = df["county_code"].fillna(-1).astype(int)

    # convert to text
    df["county_code"] = df["county_code"].astype(str)

    # replace -1 with a nicer label
    df.loc[df["county_code"] == "-1", "county_code"] = "Unknown"

    # add leading zeros for real county codes
    mask = df["county_code"] != "Unknown"
    df.loc[mask, "county_code"] = df.loc[mask, "county_code"].str.zfill(3)

        # -----------------------------
    # Step X: (optional) merge ACS county data into HMDA rows
    # -----------------------------
    # This will only run if you have this file:
    # data/raw/acs_il_county.csv
    #
    # Goal: add extra county info (income, poverty, etc.) to each HMDA row.

    acs_path = Path("data/raw/acs_il_county.csv")

    if acs_path.exists():
        print("Found ACS file:", acs_path)

        # Step 1: read ACS file
        acs = pd.read_csv(acs_path)

        # Step 2: IMPORTANT: make ACS county_code match HMDA county_code format
        # HMDA county_code is a 3-digit STRING like "001", "031", "153"
        # ACS county_code might be 1, 31, 153, or sometimes even 17031
        acs["county_code"] = acs["county_code"].astype(str).str.strip()

        # If ACS has 17031, keep only last 3 digits -> "031"
        # If ACS has 1, it becomes "1" -> zfill -> "001"
        acs["county_code"] = acs["county_code"].str[-3:].str.zfill(3)

        # Step 3: keep only the ACS columns we want to bring into HMDA
        # NOTE: these column names MUST exist in your ACS file.
        acs_keep = [
            "county_code",
            "county_name",
            "median_household_income",
            "poverty_rate",
            "unemployment_rate",
            "bachelors_plus_rate",
            "homeownership_rate",
            "median_gross_rent",
            "median_home_value",
        ]

        missing_cols = [c for c in acs_keep if c not in acs.columns]
        if missing_cols:
            print("\nACS columns missing:", missing_cols)
            print("ACS columns available:", list(acs.columns))
            print("\nFix: update acs_keep in build.py to match your ACS file column names.")
        else:
            acs = acs[acs_keep].copy()

            # Step 4: merge ACS into HMDA using county_code
            df = df.merge(acs, on="county_code", how="left")
            print("Merged ACS into HMDA. New shape:", df.shape)

    else:
        print("ACS file not found:", acs_path)
        print("Skipping ACS merge. (This is OK for now.)")

   
    df.to_csv(out_file, index=False)

    print("Saved processed file:", out_file)
    print("Rows saved:", len(df))


if __name__ == "__main__":
    main()
