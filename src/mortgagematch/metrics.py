import pandas as pd

from .config import FILENAME, PROCESSED_DIR


def rates(df: pd.DataFrame, by) -> pd.DataFrame:
    # number of applications, denials and denial rate (in %) for each group
    out = df.groupby(by).agg(
        n_apps=("denied", "count"),
        n_denied=("denied", "sum"),
        denial_rate=("denied", "mean"),
    )
    out["denial_rate"] = (out["denial_rate"] * 100).round(2)
    return out


def main():
    metrics = pd.read_csv(PROCESSED_DIR / FILENAME, low_memory=False)
    metrics["denied"] = metrics["outcome"] == "denied"

    # summary
    statewide = pd.DataFrame([{
        "rows": len(metrics),
        "originated": metrics["outcome_binary"].sum(),
        "denied": metrics["denied"].sum(),
        "denial_rate_%": round(metrics["denied"].mean() * 100, 2),
        "avg_loan_$": round(metrics["loan_amount"].mean(), 0),
        "median_loan_$": round(metrics["loan_amount"].median(), 0),
        "avg_income_$000s": round(metrics["income"].mean(), 1),
        "median_income_$000s": round(metrics["income"].median(), 1),
    }])

    # denial rate by county, with average loan and income
    by_county = rates(metrics, "county_name")
    county_avgs = metrics.groupby("county_name").agg(
        avg_loan=("loan_amount", "mean"),
        avg_income=("income", "mean"),
    )
    by_county = by_county.join(county_avgs)

    by_income_band = rates(metrics, "income_band")
    lenders_by_denial = rates(metrics, "lender_name")
    by_county_income_band = rates(metrics, ["county_name", "income_band"]).reset_index()
    by_county_loan_band = rates(metrics, ["county_name", "loan_amount_band"]).reset_index()

    # save
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    statewide.to_csv(PROCESSED_DIR / "summary_statewide.csv", index=False)
    by_county.to_csv(PROCESSED_DIR / "denial_by_county.csv")
    by_income_band.to_csv(PROCESSED_DIR / "denial_by_income_band.csv")
    lenders_by_denial.to_csv(PROCESSED_DIR / "lenders_by_denial.csv")
    by_county_income_band.to_csv(PROCESSED_DIR / "denial_by_county_income_band.csv", index=False)
    by_county_loan_band.to_csv(PROCESSED_DIR / "denial_by_county_loan_band.csv", index=False)


if __name__ == "__main__":
    main()
