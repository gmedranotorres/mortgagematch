import os
import pandas as pd
from .config import DEFAULT_YEAR, MIN_LENDER_N, PROCESSED_DIR, REPORTS_DIR


def _pct(x: float) -> str:
    try:
        return f"{float(x):.2%}"
    except Exception:
        return "0.00%"


def _group_count_and_mean(df: pd.DataFrame, group_col: str, value_col: str, exclude_value: str | None = None) -> pd.DataFrame:
    counts: dict[str, int] = {}
    sums: dict[str, float] = {}

    for row in df[[group_col, value_col]].itertuples(index=False, name=None):
        g, v = row
        g = str(g)

        if exclude_value is not None and g == exclude_value:
            continue

        if g not in counts:
            counts[g] = 0
            sums[g] = 0.0

        counts[g] += 1
        try:
            sums[g] += float(v)
        except Exception:
            sums[g] += 0.0

    out_rows = []
    for g in counts:
        n = counts[g]
        mean = (sums[g] / n) if n else 0.0
        out_rows.append({"group": g, "n": n, "orig_rate": mean})

    return pd.DataFrame(out_rows)


def county_profile_table(df, income_band, loan_band, top=10, min_rows=10):
    keep_idx = []
    for i, r in enumerate(df[["income_band", "loan_amount_band"]].itertuples(index=False, name=None)):
        inc, loan = r
        if inc == income_band and loan == loan_band:
            keep_idx.append(i)

    if not keep_idx:
        return None

    sub = df.iloc[keep_idx].copy()
    if sub.empty:
        return None

    tmp = _group_count_and_mean(sub, group_col="county_code", value_col="outcome_binary")
    if tmp.empty:
        return None

    tmp = tmp.rename(columns={"group": "county_code"})
    tmp["denial_rate_num"] = 1.0 - tmp["orig_rate"]

    tmp = tmp[tmp["n"] >= min_rows].copy()
    if tmp.empty:
        return None

    tmp = tmp.sort_values(["denial_rate_num", "n"], ascending=[False, False]).head(top).copy()
    tmp["denial_rate"] = tmp["denial_rate_num"].apply(_pct)

    return tmp[["county_code", "n", "denial_rate"]]


def main():
    # in + out files
    in_file = PROCESSED_DIR / f"hmda_il_{DEFAULT_YEAR}_core.csv"
    out_file = REPORTS_DIR / f"report_il_{DEFAULT_YEAR}.html"

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(in_file, dtype={"county_code": "string", "lender_name": "string"})

    # summary
    counts: dict[str, int] = {}
    for v in df["outcome"].tolist():
        k = str(v)
        counts[k] = counts.get(k, 0) + 1

    summary_rows = [{"outcome": k, "count": counts[k]} for k in counts]
    summary = pd.DataFrame(summary_rows)
    total = int(summary["count"].sum()) if not summary.empty else 0

    if total > 0:
        summary["rate"] = summary["count"].apply(lambda c: _pct(c / total))
    else:
        summary["rate"] = "0.00%"

    # County table
    county = _group_count_and_mean(df, group_col="county_code", value_col="outcome_binary", exclude_value="Unknown").rename(columns={"group": "county_code"})

    if not county.empty:
        county["denial_rate_num"] = 1.0 - county["orig_rate"]
        county = county.sort_values(["denial_rate_num", "n"], ascending=[False, False]).head(10).copy()
        county["denial_rate"] = county["denial_rate_num"].apply(_pct)
        county = county[["county_code", "n", "denial_rate"]]

    # Lender table
    lenders = _group_count_and_mean(df, group_col="lender_name", value_col="outcome_binary").rename(columns={"group": "lender_name"})

    if not lenders.empty:
        lenders["denial_rate_num"] = 1.0 - lenders["orig_rate"]
        lenders = lenders[lenders["n"] >= MIN_LENDER_N].copy()
        lenders = lenders.sort_values("n", ascending=False).head(15).copy()
        lenders["denial_rate"] = lenders["denial_rate_num"].apply(_pct)
        lenders = lenders[["lender_name", "n", "denial_rate"]]

    # Denial by income band
    income_table = _group_count_and_mean(df, group_col="income_band", value_col="outcome_binary").rename(
        columns={"group": "income_band"}
    )

    if not income_table.empty:
        income_table["denial_rate_num"] = 1.0 - income_table["orig_rate"]
        income_table["denial_rate"] = income_table["denial_rate_num"].apply(_pct)
        income_table = income_table.sort_values("n", ascending=False)
        income_table = income_table[["income_band", "n", "denial_rate"]]

    # Denial by loan band
    loan_table = _group_count_and_mean(df, group_col="loan_amount_band", value_col="outcome_binary").rename(columns={"group": "loan_amount_band"})

    if not loan_table.empty:
        loan_table["denial_rate_num"] = 1.0 - loan_table["orig_rate"]
        loan_table["denial_rate"] = loan_table["denial_rate_num"].apply(_pct)
        loan_table = loan_table.sort_values("n", ascending=False)
        loan_table = loan_table[["loan_amount_band", "n", "denial_rate"]]

    # County profile table
    profile = county_profile_table(df, "<50k", "<150k", top=10, min_rows=10)

    # HTML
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

    html = [style]
    html.append(f"<h1>MortgageMatch — Illinois {DEFAULT_YEAR}</h1>")

    html.append("<h2>Statewide results</h2>")
    html.append(summary.to_html(index=False))

    html.append("<h2>Top 10 counties (highest denial rate)</h2>")
    if county is None or (hasattr(county, "empty") and county.empty):
        html.append("<p class='note'>No county results found.</p>")
    else:
        html.append(county.to_html(index=False))

    html.append("<h2>County comparison for income &lt;50k and loan &lt;150k</h2>")
    if profile is None:
        html.append("<p class='note'>No rows found for this segment.</p>")
    else:
        html.append(profile.to_html(index=False))

    html.append(f"<h2>Top lenders by number of loans (only lenders with at least {MIN_LENDER_N} rows)</h2>")
    if lenders is None or (hasattr(lenders, "empty") and lenders.empty):
        html.append("<p class='note'>No lender results found.</p>")
    else:
        html.append(lenders.to_html(index=False))

    html.append("<h2>Denial rate by income band</h2>")
    html.append(income_table.to_html(index=False) if not income_table.empty else "<p class='note'>No rows.</p>")

    html.append("<h2>Denial rate by loan amount band</h2>")
    html.append(loan_table.to_html(index=False) if not loan_table.empty else "<p class='note'>No rows.</p>")

    html.append("<p class='note'>Descriptive only. Denial rate is computed as 1 − mean(outcome_binary).</p>")

    with open(out_file, "w", encoding="utf-8") as f:
        f.write("\n".join(html))

    print("Report saved here:", out_file)


if __name__ == "__main__":
    main()