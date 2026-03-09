# pages/home.py - main dashboard page

import polars as pl
import dash_vega_components as dvc
from dash import html, register_page

from src.mortgagematch.charts import county_map, by_income_band

from src.mortgagematch.static_graphs import (
    denial_by_county, income_loan_scatter,
    denial_rate_heatmap, lender_by_denial_bar, denial_loanband_heatmap
)

from src.mortgagematch.config import FILENAME, PROCESSED_DIR

register_page(__name__, path="/", title="Illinois HMDA 2024")

SCATTER_SAMPLE_N = 3000


def load_data(path: str = str(PROCESSED_DIR / FILENAME)) -> pl.DataFrame:
# load the processed HMDA CSV
    return pl.read_csv(path, infer_schema_length=10_000)


def compute_kpis(df: pl.DataFrame) -> dict:
    """Calculate all the numbers shown in the KPI cards and insight box."""
    total_apps = df.height
    approval_rate = df["outcome_binary"].mean()
    approval_rate = approval_rate if approval_rate is not None else 0.0
    denial_rate = 1 - approval_rate

    total_vol = df["loan_amount"].sum()
    median_val = df["loan_amount"].median()

    n_lenders = df["lei"].n_unique() if "lei" in df.columns else "N/A"
    n_counties = df["county_code"].n_unique() if "county_code" in df.columns else "N/A"

    income_df = by_income_band(df)
    low_denial = income_df.filter(pl.col("income_band") == "<50k")["denial_pct"].item()
    high_denial = income_df.filter(pl.col("income_band") == "150k+")["denial_pct"].item()

    return {
        "total_apps": total_apps,
        "approval_rate": approval_rate,
        "denial_rate": denial_rate,
        "total_approved": int(total_apps * approval_rate),
        "total_denied": int(total_apps * denial_rate),
        "volume_str": f"${total_vol / 1_000_000_000:.2f}B",
        "median_str": f"${median_val / 1_000:.0f}K",
        "n_lenders": n_lenders,
        "n_counties": n_counties,
        "low_denial": low_denial,
        "high_denial": high_denial,
    }


def kpi_card(value: str, label: str, sub: str, value_class: str = "kpi-value") -> html.Div:
# returns one KPI card with a big number, a label, and a small subtitle
    return html.Div([
        html.Div(value, className=value_class),
        html.Div(label, className="kpi-label"),
        html.Div(sub, className="kpi-sub"),
    ], className="kpi-card")


# load data and compute everything up front
df = load_data()
dc  = pl.read_csv(PROCESSED_DIR / "denial_by_county.csv")
di  = pl.read_csv(PROCESSED_DIR / "denial_by_income_band.csv")
dib = pl.read_csv(PROCESSED_DIR / "denial_by_county_loan_band.csv")
ld  = pl.read_csv(PROCESSED_DIR / "lenders_by_denial.csv")
dcib = pl.read_csv(PROCESSED_DIR / "denial_by_county_income_band.csv")



kpis = compute_kpis(df)
chart_map = county_map(df)
chart_map = chart_map.properties(width=600, height=700)



# Ijlal's Graphs integrated to dashboard 
chart_denial_county    = denial_by_county(dc)
chart_denial_county = chart_denial_county.properties(width="container", height=350)

chart_income_scatter   = income_loan_scatter(dc)
chart_income_scatter = chart_income_scatter.properties(width="container")

chart_heatmap_county   = denial_rate_heatmap(dcib)
chart_heatmap_county = chart_heatmap_county.properties(width="container")

chart_lender_denial    = lender_by_denial_bar(ld)
chart_lender_denial = chart_lender_denial.properties(width="container", height=400)

chart_heatmap_loan     = denial_loanband_heatmap(dib)
chart_heatmap_loan = chart_heatmap_loan.properties(width="container")


# layout
layout = html.Div([

    # header with nav
    html.Header([
        html.Div([
            html.Div("Illinois HMDA", className="logo-title"),
            html.Div("Mortgage Lending Analysis", className="logo-subtitle"),
        ], className="header-left"),

        html.Nav([
            html.A("Overview", href="/", className="nav-link active"),
            html.A("MortgageMatch", href="/mortgage-match", className="nav-link"), # Ahmed's part
        ], className="header-nav"),

        html.Div([
            f" {kpis['total_apps']:,} applications",
        ], className="header-badge"),
    ], className="header-container"),

    # hero section
    html.Section([
        html.Div("HMDA 2024 · Illinois", className="hero-tag"),
        html.H1(["Who Gets a Mortgage", html.Br(), "in Illinois?"], className="hero-title"),
        html.P(
            f"An analysis of {kpis['total_apps']:,} mortgage applications "
            f"across {kpis['n_counties']} counties.",
            className="hero-subtitle",
        ),
    ], className="hero-section"),

    # KPI cards
    html.Div([
        kpi_card(value, label, sub, cls) for value, label, sub, cls in [
            (f"{kpis['total_apps']:,}",      "Total Applications", "Statewide",                         "kpi-value"),
            (f"{kpis['approval_rate']:.1%}", "Approval Rate",      f"{kpis['total_approved']:,} loans", "kpi-value val-green"),
            (f"{kpis['denial_rate']:.1%}",   "Denial Rate",        f"{kpis['total_denied']:,} denied",  "kpi-value val-red"),
            (kpis["volume_str"],             "Total Loan Volume",  "Originated",                        "kpi-value"),
            (kpis["median_str"],             "Median Loan",        f"{kpis['n_lenders']} lenders",      "kpi-value"),
        ]
    ], className="kpi-container"),

    # key insight callout
    html.Aside([
        html.Div("KEY INSIGHT", className="insight-title"),
        html.P([
            "Applicants earning under $50K were denied at ",
            html.Strong(f"{kpis['low_denial']}%", className="text-danger"),
            " — vs only ",
            html.Strong(f"{kpis['high_denial']}%", className="text-success"),
            " for high earners ($150K+).",
        ], className="insight-text"),
    ], className="insight-box"),


     # map
    html.Hr(className="section-divider"),

    html.Section([
        html.Div("DENIAL RATE BY COUNTY", className="chart-eyebrow", style={"textAlign": "center"}),
        html.H2("Where are mortgages denied in Illinois?", className="chart-title", style={"textAlign": "center"}),
        html.Div(
            dvc.Vega(spec=chart_map.to_dict(), opt={"actions": False}),
            style={"display": "flex", "justifyContent": "center", "width": "fit-content", 
                "margin": "0 auto"}
        ),
    ], className="chart-card"),

    html.Hr(className="section-divider"),


    #static_graph's part
    html.Section([
        html.Div([
            html.Div([
                html.Div("DENIAL RATE BY COUNTY", className="chart-eyebrow"),
                html.H2("Top 20 counties by denial rate", className="chart-title"),
                dvc.Vega(spec=chart_denial_county.to_dict(), opt={"actions": False}),
            ], className="chart-card"),

            html.Div([
                html.Div("INCOME VS LOAN AMOUNT", className="chart-eyebrow"),
                html.H2("Relationship between income and loan size", className="chart-title"),
                dvc.Vega(spec=chart_income_scatter.to_dict(), opt={"actions": False}),
            ], className="chart-card"),
        ], className="charts-grid"),
    ], className="charts-section"),

    html.Hr(className="section-divider"),

    html.Section([
        html.Div("TOP LENDERS BY DENIAL RATE", className="chart-eyebrow"),
        html.H2("Lenders with highest denial rates", className="chart-title"),
        dvc.Vega(spec=chart_lender_denial.to_dict(), opt={"actions": False}),
        
    ], className="chart-card"),

    html.Hr(className="section-divider"),

    html.Section([
        html.Div([
            html.Div([
                html.Div("DENIAL BY COUNTY AND INCOME", className="chart-eyebrow"),
                html.H2("Denial Rate by County and Income Band", className="chart-title"),
                dvc.Vega(spec=chart_heatmap_county.to_dict(), opt={"actions": False}),
            ], className="chart-card"),

            html.Div([
                html.Div("DENIAL BY COUNTY AND LOAN AMOUNT", className="chart-eyebrow"),
                html.H2("Denial Rate by County and Loan Amount", className="chart-title"),
                dvc.Vega(spec=chart_heatmap_loan.to_dict(), opt={"actions": False}),
            ], className="chart-card"),
        ], className="charts-grid"),
    ], className="charts-section"),


   
])