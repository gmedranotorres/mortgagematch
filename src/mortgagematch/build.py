import pandas as pd
from .config import RAW_DIR, PROCESSED_DIR, DEFAULT_YEAR

def income_band(x):
    v = float(x)
    if v < 50:    
        return "<50k"
    elif v < 100: 
        return "50-100k"
    elif v < 150: 
        return "100-150k"
    else:         
        return "150k+"

def loan_band(x):
    v = float(x)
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

def main():
    hmda_file = RAW_DIR / f"hmda_{DEFAULT_YEAR}.csv"
    acs_path  = RAW_DIR / "acs_il_county.csv"
    out_file  = PROCESSED_DIR / f"hmda_il_{DEFAULT_YEAR}_core.csv"
    lenders_path = RAW_DIR / "hmda_lenders_2024.csv"

    df = pd.read_csv(hmda_file, low_memory=False)

    keep = [
        "lei", "action_taken", "state_code", "county_code",
        "loan_amount", "income", "loan_purpose",
    ]
    df = df[keep].copy()

    df = df[df["state_code"].astype(str) == "IL"].copy()

    outcome_map = {1: "originated", 3: "denied"}
    df["outcome"] = df["action_taken"].map(outcome_map)
    df = df[df["outcome"].notna()].copy()
    df["outcome_binary"] = (df["outcome"] == "originated").astype(int)

    df["income_band"] = df["income"].apply(income_band)
    df["loan_amount_band"] = df["loan_amount"].apply(loan_band)

    df = df[df["county_code"].notna()].copy()
    df["county_code"] = pd.to_numeric(df["county_code"], errors="coerce")
    df["county_code"] = df["county_code"].astype(int).astype(str).str.zfill(3)

    lenders = pd.read_csv(lenders_path)
    lenders = lenders[["lei", "lender_name"]].drop_duplicates(subset="lei")
    df = df.merge(lenders, on="lei", how="left")

    acs = pd.read_csv(acs_path)
    acs["county_code"] = acs["county_code"].astype(str).str.strip().str[-3:].str.zfill(3)

    acs_keep = [
        "county_code", "county_name",
        "median_household_income", "poverty_rate",
        "unemployment_rate", "bachelors_plus_rate",
        "homeownership_rate", "median_gross_rent", "median_home_value",
    ]
    acs = acs[acs_keep].copy()
    df = df.merge(acs, on="county_code", how="left")

    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    df.to_csv(out_file, index=False)

if __name__ == "__main__":
    main()

