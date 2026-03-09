from pathlib import Path
import pytest
import pandas as pd

RAW_DIR = Path("src/data/raw")
PROCESSED_DIR = Path("src/data/processed")

def test_income_groups():
    def income_band(x):
        if x < 50:
            return "<50k"
        if x < 100:
            return "50-100k"
        if x < 150:
            return "100-150k"
        return "150k+"

    #checking for a couple of examples
    assert income_band(40) == "<50k"
    assert income_band(75) == "50-100k"
    assert income_band(120) == "100-150k"
    assert income_band(180) == "150k+"

def test_loan_amount_groups():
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

    # check that loan amounts go into the right groups
    assert loan_band(100000) == "<150k"
    assert loan_band(200000) == "150k-300k"
    assert loan_band(400000) == "300k-500k"
    assert loan_band(600000) == "500k-750k"
    assert loan_band(900000) == "750k-1M"
    assert loan_band(1200000) == "1M-1.5M"
    assert loan_band(1700000) == "1.5M-2M"
    assert loan_band(2500000) == "2M+"


def test_originated_becomes_1_and_denied_becomes_0():
    df = pd.DataFrame({
        "outcome": ["originated", "denied", "originated"]
    })

    #to check if originated becomes 1, denied becomes 0
    df["outcome_binary"] = (df["outcome"] == "originated").astype(int)
    assert df["outcome_binary"].tolist() == [1, 0, 1]

# running test to check if the data files are downloaded on not?
# texting for random file in raw files and then a few in processed

def test_hmda_file_download():
    assert(RAW_DIR/'hmda_2024.csv').exists()

def test_lenders_file_download():
    assert(RAW_DIR/'hmda_lenders_2024.csv').exists()
   
def test_processed_hmda_download():
    assert(PROCESSED_DIR/'hmda_il_2024_main.csv').exists()

def test_lenders_by_denial_file_download():
    assert(PROCESSED_DIR/'lenders_by_denial.csv').exists()

def test_hmda_main_columns():
    df = pd.read_csv(PROCESSED_DIR / "hmda_il_2024_main.csv")
    expected_cols = ["lender_name","county_name","county_code", 
                     "loan_amount","applicant_age"]
    assert all(col in df.columns for col in expected_cols)

def test_denial_by_county_columns():
    df = pd.read_csv(PROCESSED_DIR / "denial_by_county.csv")
    expected_cols = ["county_name", "denial_rate",]
    assert all(col in df.columns for col in expected_cols)
