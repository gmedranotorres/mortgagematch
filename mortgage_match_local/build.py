import os
from pathlib import Path

import pandas as pd

from config import DEFAULT_YEAR, RAW_DIR, PROCESSED_DIR


def main():
    # Step 1: where the raw file is
    raw_file = RAW_DIR / f"hmda_{DEFAULT_YEAR}.csv"

    # Step 2: check the raw file exists
    if not raw_file.exists():
        print("Missing file:", raw_file)
        print("Run: uv run python -m mortgagematch.download_hmda")
        return

    # Step 3: read the raw file
    print("Reading:", raw_file)
    df = pd.read_csv(raw_file, low_memory=False)
    print("Loaded rows/cols:", df.shape)

    # Step 4: keep only a few columns (makes everything faster)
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
    df["state_code"] = df["state_code"].astype(str)
    df = df[df["state_code"] == "IL"].copy()
    print("After Illinois filter:", df.shape)

    # Step 6: keep only originated and denied
    # 1 = originated, 3 = denied
    df["action_taken"] = pd.to_numeric(df["action_taken"], errors="coerce")

    df["outcome"] = "other"
    df.loc[df["action_taken"] == 1, "outcome"] = "originated"
    df.loc[df["action_taken"] == 3, "outcome"] = "denied"

    df = df[df["outcome"].isin(["originated", "denied"])].copy()
    df["outcome_binary"] = (df["outcome"] == "originated").astype(int)
    print("After outcome filter:", df.shape)

    # Step 7: simple income bands (HMDA income is usually in thousands)
    def income_band(x):
        try:
            v = float(x)
        except Exception:
            return "Unknown"

        if v < 50:
            return "<50k"
        elif v < 100:
            return "50-100k"
        elif v < 150:
            return "100-150k"
        else:
            return "150k+"

    # Step 8: loan amount bands (HMDA loan_amount is in dollars)
    def loan_band(x):
        try:
            v = float(x)
        except Exception:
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

    # Step 9: clean county_code so it looks like 001, 003, 031 (string)
    df["county_code"] = pd.to_numeric(df["county_code"], errors="coerce")
    df["county_code"] = df["county_code"].fillna(-1).astype(int).astype(str)
    df.loc[df["county_code"] == "-1", "county_code"] = "Unknown"

    mask = df["county_code"] != "Unknown"
    df.loc[mask, "county_code"] = df.loc[mask, "county_code"].str.zfill(3)

    # Step 10: (optional) merge ACS county data into HMDA rows
    acs_path = RAW_DIR / "acs_il_county.csv"
    if acs_path.exists():
        print("Found ACS file:", acs_path)

        acs = pd.read_csv(acs_path)

        # Make ACS county_code match HMDA's 3-digit string
        acs["county_code"] = acs["county_code"].astype(str).str.strip()
        acs["county_code"] = acs["county_code"].str[-3:].str.zfill(3)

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
            df = df.merge(acs, on="county_code", how="left")
            print("Merged ACS into HMDA. New shape:", df.shape)
    else:
        print("ACS file not found:", acs_path)
        print("Skipping ACS merge. (This is OK for now.)")

    # Step 11: save to processed folder
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    out_file = PROCESSED_DIR / f"hmda_il_{DEFAULT_YEAR}_core.csv"
    df.to_csv(out_file, index=False)

    print("Saved processed file:", out_file)
    print("Rows saved:", len(df))


if __name__ == "__main__":
    main()
