import pandas as pd
from .config import RAW_DIR, PROCESSED_DIR

#file paths
hmda_file = RAW_DIR / "hmda_2024.csv"
acs_path  = RAW_DIR / "acs_il_county.csv"
county_path = RAW_DIR / "il_county_names.csv"
lenders_path = RAW_DIR / "hmda_lenders_2024.csv"

#important columns
keep_cols = ["lei", "action_taken", "state_code", "county_code","loan_amount", "income", "loan_purpose", "applicant_age"]
hmda = pd.read_csv(hmda_file, usecols=keep_cols)

#IL, originated and denied loans
hmda = hmda[hmda["state_code"] == "IL"]
hmda = hmda[hmda["action_taken"].isin([1, 3])].copy()
hmda["outcome"] = hmda["action_taken"].map({1: "originated", 3: "denied"})
hmda["outcome_binary"] = (hmda["outcome"] == "originated").astype(int)
hmda["income"] = pd.to_numeric(hmda["income"])
hmda["loan_amount"] = pd.to_numeric(hmda["loan_amount"])

def income_band(x):
    #if pd.isna(x):
        #return "missing"
    if x < 50:
        return "<50k"
    if x < 100:
        return "50-100k"
    if x < 150:
        return "100-150k"
    return "150k+"

hmda["income_band"] = hmda["income"].apply(income_band)

def loan_band(x):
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

hmda["loan_amount_band"] = hmda["loan_amount"].apply(loan_band)

#left join with primary key lei, to have lender name
lenders = pd.read_csv(lenders_path)
hmda = hmda.merge(lenders, on="lei",how="left")

#left join county code and county names
counties = pd.read_csv(county_path).rename(columns={"NAME": "county_name"})
hmda = hmda.merge(counties, on="county_code", how="left")

#acs
acs = pd.read_csv(acs_path)
acs_keep = ["county_name","median_household_income",
    "poverty_rate","unemployment_rate","bachelors_plus_rate",
    "homeownership_rate","median_gross_rent","median_home_value",]
hmda = hmda.merge(acs[acs_keep], on="county_name", how="left")

#save
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
hmda.to_csv(PROCESSED_DIR / "hmda_il_2024_main.csv")
