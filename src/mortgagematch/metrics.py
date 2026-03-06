import pandas as pd
from .config import PROCESSED_DIR

main_file = PROCESSED_DIR / "hmda_il_2024_main.csv"
metrics = pd.read_csv(main_file)

metrics = metrics.drop(columns=[metrics.columns[0]])
metrics["denied"] = metrics["outcome"] == "denied"

#summary
statewide = pd.DataFrame([{"rows": len(metrics),
        "originated": metrics["outcome_binary"].sum(),
        "denied": metrics["denied"].sum(),
        "denial_rate_%": round(metrics["denied"].mean() * 100, 2),
        "avg_loan_$": round(metrics["loan_amount"].mean(), 0),
        "median_loan_$": round(metrics["loan_amount"].median(), 0),
        "avg_income_$000s": round(metrics["income"].mean(), 1),
        "median_income_$000s": round(metrics["income"].median(), 1),}])
print(statewide)

#denial rate by county
by_county = (metrics.groupby("county_name").agg(n_apps=("denied", "count"),
              n_denied=("denied", "sum"),
              denial_rate=("denied", "mean"),
              avg_loan=("loan_amount", "mean"),
              avg_income=("income", "mean"),))
by_county["denial_rate"] = (by_county["denial_rate"]*100).round(2)
print(by_county.head(10))
#print(by_county["denial_rate"].head(10))

#number of applications by income band and denial rate by income band
by_income_band = (metrics.groupby("income_band").agg(n_apps=("denied", "count"),
              n_denied=("denied", "sum"),
              denial_rate=("denied", "mean"),))
by_income_band["denial_rate"] = (by_income_band["denial_rate"]*100).round(2)
print(by_income_band.head(10))

#lenders by denial rate
lenders_by_denial = (metrics.groupby("lender_name").
                     agg(n_apps=("denied", "count"),n_denied=("denied", "sum"),
                         denial_rate=("denied", "mean"),))
lenders_by_denial["denial_rate"] = (lenders_by_denial["denial_rate"]*100).round(2)
print(lenders_by_denial.head(10))

#number of applications by county and income band and 
#denial rate by county and income band
by_county_income_band = (metrics.groupby(["county_name","income_band"]).agg(n_apps=("denied", "count"),
              n_denied=("denied", "sum"),
              denial_rate=("denied", "mean"),))
by_county_income_band["denial_rate"] = (by_county_income_band["denial_rate"]*100).round(2)
by_county_income_band = by_county_income_band.reset_index()
print(by_county_income_band.head(10))

#denial rate by loan band
by_county_loan_band = (metrics.groupby(["county_name","loan_amount_band"]).agg(n_apps=("denied", "count"),
              n_denied=("denied", "sum"),
              denial_rate=("denied", "mean"),))
by_county_loan_band["denial_rate"] = (by_county_loan_band["denial_rate"]*100).round(2)
by_county_loan_band = by_county_loan_band.reset_index()
print(by_county_loan_band.head(10))
#print(by_loan_band["denial_rate"].head(10))


#save
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
statewide.to_csv( PROCESSED_DIR / "summary_statewide.csv")
by_county.to_csv(PROCESSED_DIR / "denial_by_county.csv")
by_income_band.to_csv(PROCESSED_DIR / "denial_by_income_band.csv")
lenders_by_denial.to_csv(PROCESSED_DIR / "lenders_by_denial.csv")
by_county_income_band.to_csv(PROCESSED_DIR / "denial_by_county_income_band.csv")
by_county_loan_band.to_csv(PROCESSED_DIR / "denial_by_county_loan_band.csv")