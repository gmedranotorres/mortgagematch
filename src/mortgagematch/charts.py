# charts.py - Altair charts for the Illinois HMDA Dashboard

import altair as alt
import polars as pl

# order for income buckets (low to high)
INCOME_ORDER = ["<50k", "50-100k", "100-150k", "150k+"]

# load county borders from the web (US TopoJSON)
geo = alt.topo_feature(
        "https://cdn.jsdelivr.net/npm/vega-datasets@2/data/us-10m.json",
        "counties",
    )

def by_income_band(df: pl.DataFrame) -> pl.DataFrame:
    """Returns approval/denial stats grouped by income band, sorted low to high."""
    return (
        df
        .filter(pl.col("income_band").is_in(INCOME_ORDER))
        .group_by("income_band")
        .agg(
            total=pl.len(),
            approval_rate=pl.col("outcome_binary").mean(),
        )
        .with_columns(
            denial_rate=1 - pl.col("approval_rate"),
            denial_pct=((1 - pl.col("approval_rate")) * 100).round(1),
            income_band=pl.col("income_band").cast(pl.Enum(INCOME_ORDER)),
        )
        .sort("income_band")
    )

def county_map(df: pl.DataFrame) -> alt.Chart:
    """Map of Illinois counties colored by denial rate."""

    # calculate approval rate and denialper county
    county_stats = (
        df
        .filter(pl.col("county_code").is_not_null())
        .group_by("county_code", "county_name")
        .agg(
            total=pl.len(),
            approved=pl.col("outcome_binary").sum(),
        )
        .with_columns(
            approval_rate=pl.col("approved") / pl.col("total"),
            denial_rate=1 - pl.col("approved") / pl.col("total"),
        )
    )


    chart = (
    alt.Chart(geo)
    .mark_geoshape(stroke="white", strokeWidth=0.8)
    .transform_lookup(
        lookup="id",
        from_=alt.LookupData(county_stats, key="county_code", fields=[ "county_name", "approval_rate", "denial_rate", "total"]),
    )
    .transform_filter("datum.id >= 17000 && datum.id < 18000")
    .encode(
        color=alt.Color(
            "denial_rate:Q",
            scale=alt.Scale(scheme="orangered", domain=[0.0, 0.55]),
            legend=alt.Legend(
                title="Denial Rate",
                format=".0%",
                orient="right",
                gradientLength=200,
                titleFontSize=12,
                labelFontSize=11,
            ),
        ),
        tooltip=[
            alt.Tooltip("county_name:N", title="County"),
            alt.Tooltip("denial_rate:Q", title="Denial Rate", format=".1%"),
            alt.Tooltip("approval_rate:Q", title="Approval Rate", format=".1%"),
            alt.Tooltip("total:Q", title="Total Applications", format=","),
        ],
        stroke=alt.value("white"),
        strokeWidth=alt.value(0.8),
    )
    .project("albersUsa")
    .properties(width=520, height=620)
    .configure_view(strokeWidth=0)
    .configure_legend(
        padding=10,
        cornerRadius=6,
    )
)

    return chart