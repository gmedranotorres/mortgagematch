import pandas as pd

from .config import DEFAULT_YEAR, FILENAME, PROCESSED_DIR, RAW_DIR

# file paths
HMDA_PATH = RAW_DIR / f"hmda_{DEFAULT_YEAR}.csv"
ACS_PATH = RAW_DIR / "acs_il_county.csv"
COUNTY_PATH = RAW_DIR / "il_county_names.csv"
LENDERS_PATH = RAW_DIR / f"hmda_lenders_{DEFAULT_YEAR}.csv"

# important columns
KEEP_COLS = [
    "lei", "action_taken", "state_code", "county_code",
    "loan_amount", "income", "loan_purpose", "applicant_age",
]

ACS_KEEP = [
    "county_name", "median_household_income", "poverty_rate", "unemployment_rate",
    "bachelors_plus_rate", "homeownership_rate", "median_gross_rent", "median_home_value",
]

INCOME_ORDER = ["<50k", "50-100k", "100-150k", "150k+"]
LOAN_ORDER = [
    "<150k", "150k-300k", "300k-500k", "500k-750k",
    "750k-1M", "1M-1.5M", "1.5M-2M", "2M+",
]


def income_band(x):
    # HMDA reports income in thousands of dollars; missing income gets no band
    if pd.isna(x):
        return None
    if x < 50:
        return "<50k"
    if x < 100:
        return "50-100k"
    if x < 150:
        return "100-150k"
    return "150k+"


def loan_band(x):
    # loan amounts are in dollars
    if pd.isna(x):
        return None
    if x < 150_000:
        return "<150k"
    if x < 300_000:
        return "150k-300k"
    if x < 500_000:
        return "300k-500k"
    if x < 750_000:
        return "500k-750k"
    if x < 1_000_000:
        return "750k-1M"
    if x < 1_500_000:
        return "1M-1.5M"
    if x < 2_000_000:
        return "1.5M-2M"
    return "2M+"


def build_main() -> pd.DataFrame:
    hmda = pd.read_csv(HMDA_PATH, usecols=KEEP_COLS, low_memory=False)

    # IL, originated and denied loans
    hmda = hmda[hmda["state_code"] == "IL"]
    hmda = hmda[hmda["action_taken"].isin([1, 3])].copy()
    hmda["outcome"] = hmda["action_taken"].map({1: "originated", 3: "denied"})
    hmda["outcome_binary"] = (hmda["outcome"] == "originated").astype(int)
    hmda["income"] = pd.to_numeric(hmda["income"], errors="coerce")
    hmda["loan_amount"] = pd.to_numeric(hmda["loan_amount"], errors="coerce")

    hmda["income_band"] = hmda["income"].apply(income_band)
    hmda["loan_amount_band"] = hmda["loan_amount"].apply(loan_band)

    # left join with primary key lei, to have lender name
    lenders = pd.read_csv(LENDERS_PATH).drop_duplicates("lei")
    hmda = hmda.merge(lenders, on="lei", how="left")

    # left join county code and county names
    counties = pd.read_csv(COUNTY_PATH)
    hmda = hmda.merge(counties, on="county_code", how="left")

    # ACS names look like "Cook County, Illinois", so strip the state to match
    acs = pd.read_csv(ACS_PATH)
    acs["county_name"] = acs["county_name"].str.removesuffix(", Illinois")
    hmda = hmda.merge(acs[ACS_KEEP], on="county_name", how="left")
    return hmda


def main():
    hmda = build_main()
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    hmda.to_csv(PROCESSED_DIR / FILENAME, index=False)


if __name__ == "__main__":
    main()
