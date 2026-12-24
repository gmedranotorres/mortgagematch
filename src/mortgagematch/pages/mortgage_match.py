# pages/mortgage_match.py - interactive filter page

#used the following sources for the below code
#https://dash.plotly.com/
#https://dash.plotly.com/layout
#https://dash.plotly.com/dash-core-components/dropdown
#https://dash.plotly.com/dash-core-components/rangeslider
#https://dash.plotly.com/basic-callbacks

import pandas as pd
from dash import Input, Output, callback, dcc, html, register_page

from src.mortgagematch.config import FILENAME, MIN_LENDER_N, PROCESSED_DIR

register_page(__name__, path="/mortgage-match", title="MortgageMatch")

HMDA_PATH = PROCESSED_DIR / FILENAME

# HMDA age groups, youngest first. 8888 means "not applicable" (for example
# when the applicant is a business), so it is not offered as a filter.
AGE_ORDER = ["<25", "25-34", "35-44", "45-54", "55-64", "65-74", ">74"]

# income in HMDA is in thousands of dollars. The slider stops at INCOME_CAP and
# the top position means "this much or more", so very high incomes still count.
INCOME_CAP = 500
INCOME_STEP = 10

# counties and lenders need this many applications to appear in the rankings,
# so a lender with one approved application does not show up with 100%
MIN_APPS = MIN_LENDER_N

# only the columns this page uses, with repeated names stored once (category),
# so the app fits in a small server's memory
df = pd.read_csv(
    HMDA_PATH,
    usecols=["applicant_age", "income", "outcome_binary", "county_name", "lender_name"],
    dtype={"applicant_age": str, "county_name": "category", "lender_name": "category"},
)

applicant_age_options = [a for a in AGE_ORDER if a in set(df["applicant_age"])]

# layout parts
header = html.Header([
    html.Div([
        html.Div("Illinois HMDA", className="logo-title"),
        html.Div("Mortgage Lending Analysis", className="logo-subtitle"),
    ], className="header-left"),
    html.Nav([
        html.A("Overview", href="/", className="nav-link"),
        html.A("MortgageMatch", href="/mortgage-match", className="nav-link active"),
    ], className="header-nav"),
], className="header-container")

hero = html.Section([
    html.Div("MORTGAGE MATCH", className="hero-tag"),
    html.H1("Find Your Best Match", className="hero-title"),
    html.P(
        "Filter applications by age and income to see top counties and lenders.",
        className="hero-subtitle",
    ),
], className="hero-section")

filters = html.Div([
    html.Div([
        html.Label("Applicant Age", className="kpi-label"),
        dcc.Dropdown(
            id="applicant_age_filter",
            options=[{"label": x, "value": x} for x in applicant_age_options],
            value=applicant_age_options,
            multi=True,
        ),
    ]),
    html.Div([
        html.Label("Income Range ($ thousands)", className="kpi-label"),
        dcc.RangeSlider(
            id="income_range_filter",
            min=0,
            max=INCOME_CAP,
            step=INCOME_STEP,
            value=[0, INCOME_CAP],
            marks={
                0: "$0",
                100: "$100k",
                200: "$200k",
                300: "$300k",
                400: "$400k",
                INCOME_CAP: f"${INCOME_CAP}k+",
            },
            tooltip={"placement": "bottom", "always_visible": True},
        ),
    ]),
], className="insight-box")

layout = html.Div([
    header,
    hero,
    filters,
    html.Hr(className="section-divider"),
    html.Div(id="filter_summary"),
])


def filter_applications(data, ages, income_range):
    """Keep the applications that match the chosen ages and income range."""
    low, high = income_range
    keep = data["applicant_age"].isin(ages or []) & (data["income"] >= low)
    if high < INCOME_CAP:
        keep &= data["income"] <= high
    return data[keep]


def rankings(data, group):
    """Approval rate and number of approvals for each county or lender."""
    out = data.groupby(group, observed=True).agg(
        applications=("outcome_binary", "size"),
        approvals=("outcome_binary", "sum"),
        approval_rate=("outcome_binary", "mean"),
    )
    return out[out["applications"] >= MIN_APPS].reset_index()


def make_card(title, table_df, name_col, value_col):
    rows = []
    for i, row in enumerate(table_df.itertuples(index=False)):
        value = getattr(row, value_col)
        shown = f"{value:.1%}" if value_col == "approval_rate" else f"{int(value):,}"
        rows.append(html.Tr([
            html.Td(f"{i + 1}.", className="mm-table-num"),
            html.Td(getattr(row, name_col)),
            html.Td(shown),
            html.Td(f"{int(row.applications):,}"),
        ]))

    value_header = "Approval Rate" if value_col == "approval_rate" else "Approvals"
    headers = html.Tr([
        html.Th(""),
        html.Th(name_col.replace("_name", "").title()),
        html.Th(value_header),
        html.Th("Applications"),
    ])

    table = html.Table([html.Thead(headers), html.Tbody(rows)], className="mm-table")

    return html.Div([
        html.Div(title, className="chart-eyebrow"),
        table,
    ], className="chart-card")


#  callback
@callback(
    Output("filter_summary", "children"),
    Input("applicant_age_filter", "value"),
    Input("income_range_filter", "value"),
)
def update_filters(applicant_age_value, income_range_value):
    d = filter_applications(df, applicant_age_value, income_range_value)

    counties = rankings(d, "county_name")
    lenders = rankings(d, "lender_name")

    if counties.empty and lenders.empty:
        return html.Div(
            "No applications match these filters. Try more age groups or a wider income range.",
            className="insight-box",
        )

    def top(table, col):
        return table.sort_values(col, ascending=False).head(10)

    counties_grid = html.Div([
        make_card("Top 10 Counties by Approval Rate",
                  top(counties, "approval_rate"), "county_name", "approval_rate"),
        make_card("Top 10 Counties by Total Approvals",
                  top(counties, "approvals"), "county_name", "approvals"),
    ], className="charts-grid")

    lenders_grid = html.Div([
        make_card("Top 10 Lenders by Approval Rate",
                  top(lenders, "approval_rate"), "lender_name", "approval_rate"),
        make_card("Top 10 Lenders by Total Approvals",
                  top(lenders, "approvals"), "lender_name", "approvals"),
    ], className="charts-grid")

    note = html.P(
        f"{len(d):,} applications match. Counties and lenders with fewer than "
        f"{MIN_APPS} matching applications are left out of the rankings.",
        className="kpi-sub",
    )

    return html.Div([note, counties_grid, html.Br(), lenders_grid])
