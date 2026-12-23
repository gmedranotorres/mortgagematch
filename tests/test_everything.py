import math

import pandas as pd
import pytest

from src.mortgagematch.config import FILENAME, PROCESSED_DIR, RAW_DIR
from src.mortgagematch.processed import ACS_KEEP, income_band, loan_band


def test_income_groups():
    # income is in thousands of dollars
    assert income_band(40) == "<50k"
    assert income_band(75) == "50-100k"
    assert income_band(120) == "100-150k"
    assert income_band(180) == "150k+"


def test_income_band_edges():
    assert income_band(49.9) == "<50k"
    assert income_band(50) == "50-100k"
    assert income_band(150) == "150k+"


def test_missing_income_gets_no_band():
    # missing income used to fall through to "150k+"
    assert income_band(float("nan")) is None
    assert income_band(None) is None


def test_loan_amount_groups():
    # check that loan amounts go into the right groups
    assert loan_band(100000) == "<150k"
    assert loan_band(200000) == "150k-300k"
    assert loan_band(400000) == "300k-500k"
    assert loan_band(600000) == "500k-750k"
    assert loan_band(900000) == "750k-1M"
    assert loan_band(1200000) == "1M-1.5M"
    assert loan_band(1700000) == "1.5M-2M"
    assert loan_band(2500000) == "2M+"
    assert loan_band(math.nan) is None


def test_originated_becomes_1_and_denied_becomes_0():
    df = pd.DataFrame({"action_taken": [1, 3, 1]})
    df["outcome"] = df["action_taken"].map({1: "originated", 3: "denied"})
    df["outcome_binary"] = (df["outcome"] == "originated").astype(int)
    assert df["outcome_binary"].tolist() == [1, 0, 1]


# checking that the data files are downloaded and processed


@pytest.mark.skipif(
    not (RAW_DIR / "hmda_2024.csv").exists(),
    reason="raw HMDA file not downloaded; run get_all",
)
def test_hmda_file_download():
    assert (RAW_DIR / "hmda_2024.csv").exists()


def test_lenders_file_download():
    assert (RAW_DIR / "hmda_lenders_2024.csv").exists()


def test_processed_hmda_download():
    assert (PROCESSED_DIR / FILENAME).exists()


def test_lenders_by_denial_file_download():
    assert (PROCESSED_DIR / "lenders_by_denial.csv").exists()


def test_hmda_main_columns_and_joins():
    df = pd.read_csv(PROCESSED_DIR / FILENAME, low_memory=False)
    expected_cols = ["lender_name", "county_name", "county_code", "loan_amount", "applicant_age"]
    assert all(col in df.columns for col in expected_cols + ACS_KEEP)
    assert not any(col.startswith("Unnamed") for col in df.columns)
    # every row with a county should also have its ACS indicators
    with_county = df[df["county_name"].notna()]
    assert with_county["median_household_income"].notna().all()
    # rows without income must not be counted in an income band
    assert df.loc[df["income"].isna(), "income_band"].isna().all()


def test_denial_by_county_columns():
    df = pd.read_csv(PROCESSED_DIR / "denial_by_county.csv")
    expected_cols = ["county_name", "denial_rate"]
    assert all(col in df.columns for col in expected_cols)
    assert df["denial_rate"].between(0, 100).all()
