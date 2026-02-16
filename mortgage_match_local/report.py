import os
import pandas as pd

from config import DEFAULT_YEAR, MIN_LENDER_N, RAW_DIR, PROCESSED_DIR, REPORTS_DIR


def county_profile_table(df, income_band, loan_band, top=10, min_rows=10):
    # 1) Keep only rows that match the segment we care about
    sub = df[
        (df["income_band"] == income_band) &
        (df["loan_amount_band"] == loan_band)
    ].copy()

    print("sub rows:", len(sub))

    # If there are zero rows in this segment, stop
    if sub.empty:
        return None

    # 2) Group by county and compute:
    #    - n = how many loans in this segment
    #    - denial_rate = 1 - approval rate

    print("county_name non-null:", int(sub["county_name"].notna().sum()))
    print("county_code non-null:", int(sub["county_code"].notna().sum()))
    print("county_name unique (non-null):", sub["county_name"].dropna().nunique())
    print("county_code unique (non-null):", sub["county_code"].dropna().nunique())

    out = (sub.groupby(["county_code"]).agg(
           n=("outcome_binary", "size"),
           denial_rate=("outcome_binary", lambda s: 1 - s.mean())).reset_index())

    # 3) Drop tiny groups
    print("counties before threshold:", len(out))
    print("min_rows threshold:", min_rows)

    out = out[out["n"] >= min_rows].copy()

    print("counties after threshold:", len(out))

    # If everything got dropped, stop
    if out.empty:
        return None

    # 4) Sort and keep top counties
    out = out.sort_values(["denial_rate", "n"], ascending=[False, False]).head(top)
    out["denial_rate"] = out["denial_rate"].round(4)

    return out


def main():
    # -----------------------------
    # Step 1: input + output files
    # -----------------------------
    in_file = PROCESSED_DIR / f"hmda_il_{DEFAULT_YEAR}_core.csv"
    out_file = REPORTS_DIR / f"report_il_{DEFAULT_YEAR}.html"

    if not in_file.exists():
        print("I cannot find this file:", in_file)
        print("First run: uv run python build.py")
        return

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    # -----------------------------
    # Step 2: read the processed CSV
    # -----------------------------
    print("Reading:", in_file)
    df = pd.read_csv(in_file, dtype={"county_code": "string", "lei": "string"})

    # -----------------------------
    # Step 3: load county lookup file (optional)
    # -----------------------------
    county_lookup_path = RAW_DIR / "il_county_names.csv"
    if county_lookup_path.exists():
        county_lookup = pd.read_csv(county_lookup_path)
        county_lookup["county_code"] = county_lookup["county_code"].astype(str).str.zfill(3)
        # IMPORTANT: your county names file has county_name already, not NAME
        county_lookup = county_lookup[["county_code", "county_name"]]
    else:
        county_lookup = None

    # -----------------------------
    # Step 4: load lender lookup file (optional)
    # -----------------------------
    lender_lookup_path = RAW_DIR / f"hmda_lenders_{DEFAULT_YEAR}.csv"
    if lender_lookup_path.exists():
        lender_lookup = pd.read_csv(lender_lookup_path, dtype={"lei": "string"})
        lender_lookup.columns = [c.strip().lower() for c in lender_lookup.columns]

        # figure out which column contains the lender name
        name_col = None
        for cand in ["lender_name", "respondent_name", "name", "institution_name", "entity_name"]:
            if cand in lender_lookup.columns:
                name_col = cand
                break

        if ("lei" in lender_lookup.columns) and (name_col is not None):
            lender_lookup = lender_lookup[["lei", name_col]].rename(columns={name_col: "lender_name"})
        else:
            print("Lender lookup found, but columns are unexpected:", list(lender_lookup.columns))
            lender_lookup = None
    else:
        lender_lookup = None

    # -----------------------------
    # Step 5: statewide summary
    # -----------------------------
    summary = df["outcome"].value_counts().reset_index()
    summary.columns = ["outcome", "count"]
    total = summary["count"].sum()
    summary["rate"] = (summary["count"] / total).round(4)

    # -----------------------------
    # Step 6: county table (top 10 by denial rate)
    # -----------------------------
    county = df.groupby("county_code")["outcome_binary"].agg(["count", "mean"]).reset_index()
    county = county.rename(columns={"count": "n", "mean": "orig_rate"})
    county["denial_rate"] = (1 - county["orig_rate"]).round(4)

    # remove Unknown from ranking
    county = county[county["county_code"] != "Unknown"].copy()

    # sort and take top 10
    county = county.sort_values(["denial_rate", "n"], ascending=[False, False]).head(10)

    # add county names if lookup exists
    if county_lookup is not None:
        county = county.merge(county_lookup, on="county_code", how="left")
        county["county_name"] = county["county_name"].fillna("Unknown County")
        county = county[["county_name", "county_code", "n", "denial_rate"]]
    else:
        county = county[["county_code", "n", "denial_rate"]]

    # -----------------------------
    # Step 7: lender table (top lenders by volume)
    # -----------------------------
    lenders = df.groupby("lei")["outcome_binary"].agg(["count", "mean"]).reset_index()
    lenders = lenders.rename(columns={"count": "n", "mean": "orig_rate"})
    lenders["denial_rate"] = ((1 - lenders["orig_rate"]).round(4).map("{:.2%}".format))

    # only keep lenders with enough rows
    lenders = lenders[lenders["n"] >= MIN_LENDER_N].copy()

    # sort by volume and take top 15
    lenders = lenders.sort_values("n", ascending=False).head(15)

    # add lender names if lookup exists
    if lender_lookup is not None:
        lenders = lenders.merge(lender_lookup, on="lei", how="left")
        lenders["lender_name"] = lenders["lender_name"].fillna("Unknown lender")
        lenders = lenders[["lender_name", "lei", "n", "denial_rate"]]
    else:
        lenders = lenders[["lei", "n", "denial_rate"]]

    # -----------------------------
    # Step 8: denial by income band
    # -----------------------------
    income_table = df.groupby("income_band")["outcome_binary"].agg(["count", "mean"]).reset_index()
    income_table = income_table.rename(columns={"count": "n", "mean": "orig_rate"})
    income_table["denial_rate"] = (1 - income_table["orig_rate"]).round(4)
    income_table = income_table.sort_values("n", ascending=False)
    income_table = income_table[["income_band", "n", "denial_rate"]]

    # -----------------------------
    # Step 9: denial by loan band
    # -----------------------------
    loan_table = df.groupby("loan_amount_band")["outcome_binary"].agg(["count", "mean"]).reset_index()
    loan_table = loan_table.rename(columns={"count": "n", "mean": "orig_rate"})
    loan_table["denial_rate"] = (1 - loan_table["orig_rate"]).round(4)
    loan_table = loan_table.sort_values("n", ascending=False)
    loan_table = loan_table[["loan_amount_band", "n", "denial_rate"]]

    # -----------------------------
    # Step 10: make the profile table (THIS FIXES YOUR ERROR)
    # -----------------------------
    profile = county_profile_table(df, "<50k", "<150k", top=10, min_rows=10)

    # -----------------------------
    # Step 11: build HTML
    # -----------------------------
    style = """
    <style>
    body { font-family: Arial, sans-serif; margin: 24px; }
    table { border-collapse: collapse; margin: 12px 0; width: 900px; }
    th, td { border: 1px solid #ddd; padding: 8px; }
    th { background: #f4f4f4; }
    h1 { margin-bottom: 0; }
    .note { color: #444; font-style: italic; margin-top: 12px; }
    </style>
    """

    html = []
    html.append(style)

    html.append(f"<h1>MortgageMatch — Illinois {DEFAULT_YEAR}</h1>")

    html.append("<h2>Statewide results</h2>")
    html.append(summary.to_html(index=False))

    html.append("<h2>Top 10 counties (highest denial rate)</h2>")
    html.append(county.to_html(index=False))

    html.append("<h2>County comparison for income &lt;50k and loan &lt;150k</h2>")
    if profile is None:
        html.append("<p class='note'>No rows found for this segment.</p>")
    else:
        html.append(profile.to_html(index=False))

    html.append(f"<h2>Top lenders by number of loans (only lenders with at least {MIN_LENDER_N} rows)</h2>")
    html.append(lenders.to_html(index=False))

    html.append("<h2>Denial rate by income band</h2>")
    html.append(income_table.to_html(index=False))

    html.append("<h2>Denial rate by loan amount band</h2>")
    html.append(loan_table.to_html(index=False))

    html.append("<p class='note'>Descriptive only. Denial rate is computed as 1 − mean(outcome_binary).</p>")

    # -----------------------------
    # Step 12: save report
    # -----------------------------
    with open(out_file, "w", encoding="utf-8") as f:
        f.write("\n".join(html))

    print("Report saved here:", out_file)


if __name__ == "__main__":
    main()