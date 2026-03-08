#used the following sources for the below code
#https://dash.plotly.com/
#https://dash.plotly.com/layout
#https://dash.plotly.com/dash-core-components/dropdown
#https://dash.plotly.com/dash-core-components/rangeslider
#https://dash.plotly.com/basic-callbacks

import numpy as np
import pandas as pd
from config import PROCESSED_DIR
from dash import Dash, Input, Output, dcc, html

HMDA_PATH = PROCESSED_DIR / "hmda_il_2024_main.csv"

df = pd.read_csv(HMDA_PATH)

if "outcome_binary" not in df.columns:
    df["outcome_binary"] = np.nan

if "action_taken" in df.columns:
    df.loc[df["action_taken"] == 1, "outcome_binary"] = 1
    df.loc[df["action_taken"] == 3, "outcome_binary"] = 0

applicant_age_options = []
if "applicant_age" in df.columns:
    applicant_age_options = list(df["applicant_age"].dropna().astype(str).unique())
    #to remove 8888 which somehow stayed inside after data cleansing part
    if "8888" in applicant_age_options:
        applicant_age_options.remove("8888")
    applicant_age_options.sort()

income_clean = []
if "income" in df.columns:
    income_clean = list(df["income"].dropna())

income_min = 0
income_max = 0
if len(income_clean) > 0:
    income_max = int(max(income_clean))

app = Dash(__name__)

app.layout = html.Div([
    html.H2("MortgageMatch"),
    html.Div([
        html.Label("Applicant Age"),
        dcc.Dropdown(
            id="applicant_age_filter",
            options=[{"label": x, "value": x} for x in applicant_age_options],
            value=applicant_age_options,
            multi=True
        )
    ]),
   
    html.Div([
        html.Label("Income Range"),
        dcc.RangeSlider(
            id="income_range_filter",
            min=income_min,
            max=income_max,
            step=1,
            value=[income_min, income_max]
        )
    ]),

    html.Div(id="filter_summary")
])

@app.callback(
    Output("filter_summary", "children"),
    Input("applicant_age_filter", "value"),
    Input("income_range_filter", "value"),
)
def update_filters(applicant_age_value, income_range_value):
    d = df.copy()

    #filtering by applicant age
    if "applicant_age" in d.columns:
        d = d[d["applicant_age"].astype(str).isin(applicant_age_value)]

    #filtering by income range
    if "income" in d.columns:
        min_income = income_range_value[0] / 1000
        max_income = income_range_value[1] / 1000
        d = d[d["income"] >= min_income]
        d = d[d["income"] <= max_income]

    county = d.groupby("county_name")["outcome_binary"]
    county_rate = county.mean().reset_index()
    county_approvals = county.sum().reset_index()

    #top 5 counties as a result
    top_county_rate = county_rate.sort_values("outcome_binary", ascending=False).head(10)
    top_county_volume = county_approvals.sort_values("outcome_binary", ascending=False).head(10)

    lender = d.groupby("lender_name")["outcome_binary"]
    lender_rate = lender.mean().reset_index()
    lender_approvals = lender.sum().reset_index()
    
    #top 5 lenders as a result
    top_lender_rate = lender_rate.sort_values("outcome_binary", ascending=False).head(10)
    top_lender_volume = lender_approvals.sort_values("outcome_binary", ascending=False).head(10)

    #building the output text
    lines = [
    "Top 10 Counties by Approval Rate",
    top_county_rate.to_string(index=False),

    "Top 10 Counties by Total Approvals",
    top_county_volume.to_string(index=False),

    "Top 10 Lenders by Approval Rate",
    top_lender_rate.to_string(index=False),

    "Top 10 Lenders by Total Approvals",
    top_lender_volume.to_string(index=False)]
 
    text = "\n\n".join(lines)
    return html.Pre(text)

if __name__ == "__main__":
    app.run(debug=True)