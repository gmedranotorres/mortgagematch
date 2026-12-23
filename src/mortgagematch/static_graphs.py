# I have followed the lab-5 approach for these graphs
# I have referred to altair documentation for help
# https://altair-viz.github.io/user_guide/generated/core/altair.Scale.html
# https://altair-viz.github.io/gallery/index.html

import altair as alt
import polars as pl

from .config import MIN_LENDER_N
from .processed import INCOME_ORDER, LOAN_ORDER


def denial_by_county(dc):
    #selecting the required colums and sorting by denial rate
    #I have just taken the top 20 counties for this chart since 103 counties 
    #won't look good in bar chart
    filtered = (dc.select(['county_name', 'denial_rate'])
                .sort('denial_rate', descending=True).head(20)
    )
    chart = (
        alt.Chart(filtered)
        .mark_bar(color='teal')
        .encode(
            x = alt.X("denial_rate:Q", title = "Denial Rate (%)"),
            y = alt.Y("county_name:N", title = "Counties", sort='-x'),
            tooltip=['county_name', 'denial_rate']
        )
        .properties(title="Denial Rates by County - Top 20", width = 350, height = 200))
    return chart

def income_loan_scatter(dc):
# i have used the same data as above here, wanted to show the correlation between 
# the income and loan amount
    filtered = dc.select(["county_name", "avg_loan", "avg_income", "denial_rate"]
    )
    
    chart = (alt.Chart(filtered).mark_circle(color='teal').encode(
    x= alt.X('avg_income:Q', title='Average Income (000 $)'),
    y=alt.Y('avg_loan:Q', title='Average Loan Amount ($)'),
    tooltip=[
        alt.Tooltip('county_name:N', title='County'),
        alt.Tooltip('avg_income:Q', title='Avg income ($000s)', format=',.0f'),
        alt.Tooltip('avg_loan:Q', title='Avg loan ($)', format=',.0f'),
    ])
    .properties(title="Relationship between Income and Loan Amount", width = 350, height = 200))
    return chart

def denial_rate_heatmap(dcib):
    # given the limitation of plot area I have taken the top 20 counties and
    # these 20 counties have been selected by higher no of applications processed
    top_counties = (dcib.group_by('county_name').agg(pl.col('n_apps')
    .sum().alias('total')).sort('total', descending=True).head(20))
    
    # the above filtered data is now merged with the main data
    filtered = (dcib.select(['county_name', 'income_band', 'denial_rate', 'n_apps'])
    .join(top_counties.select('county_name'), on='county_name'))
    
    #encoding the above data for the heatmap
    #initially I tried to have the county names on Y axis but visually better to
    #plot counties on x axis
    chart = alt.Chart(filtered).mark_rect().encode(
    x=alt.X('county_name:N', title= 'Counties'),
    y=alt.Y('income_band:N', title = 'Income Groups', sort=INCOME_ORDER), 
    color= alt.Color('denial_rate:Q', title='Denial Rate (%)', scale=alt.Scale(scheme='tealblues')),
    tooltip = ['county_name', 'income_band', 'denial_rate', 'n_apps']
    ).properties(title="Denial Rate by County and Income Band",
                 width=500,height=250)
    return chart

def lender_by_denial_bar(ld):
    # plotting the top lenders having the denial rate
    # there are more than 1k lenders and many of them processed only a handful of
    # applications, which gives extreme rates, so only lenders with at least
    # MIN_LENDER_N applications are kept
    filtered = (ld.select(['lender_name', 'n_apps', 'n_denied', 'denial_rate'])
    .filter(pl.col('n_apps') >= MIN_LENDER_N)
    .sort('denial_rate', descending=True).head(25)
    )
    chart = (alt.Chart(filtered).mark_bar().encode(
    alt.X('denial_rate:Q', title='Denial Rate (%)'),
    alt.Y('lender_name:N', sort='-x', title='Lender Names'),
    alt.Color('denial_rate:Q'),
    tooltip = ['lender_name', 'n_apps', 'n_denied', 'denial_rate'])
    .properties(
        title=f"Top Lenders by Denial Rate (min. {MIN_LENDER_N} applications)",
        width=500,
        height=250,
    )
    )
    return chart

def denial_loanband_heatmap(dib):
    # this heatmap is same as the previous one but using loan amount
    top_counties = (dib.group_by('county_name').agg(pl.col('n_apps')
    .sum().alias('total'))
    .sort('total', descending=True).head(20))

    filtered = (dib.select(['county_name', 'loan_amount_band', 'denial_rate', 'n_apps'])
    .join(top_counties.select('county_name'), on='county_name'))
                
    chart = alt.Chart(filtered).mark_rect().encode(
    x=alt.X('county_name:N', title= 'Counties'),
    y=alt.Y('loan_amount_band:N', title = 'Loan Amount', sort=LOAN_ORDER), 
    color= alt.Color('denial_rate:Q', title='Denial Rate (%)', scale=alt.Scale(scheme='tealblues')),
    tooltip = ['county_name', 'loan_amount_band', 'denial_rate', 'n_apps']
    ).properties(title='Denial Rate by County and Loan Amount',
                 width=500,height=250)
    return chart