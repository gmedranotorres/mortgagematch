# MortgageMatch

An interactive dashboard of 2024 mortgage approvals and denials across Illinois counties, lenders and income groups.

**Live demo:** https://mortgagematch.onrender.com (on a free server that sleeps when idle, so the first visit can take about a minute to load).

![The overview page: 268,665 Illinois mortgage applications in 2024, with approval and denial rates](screenshots/overview.png)

This is my copy of our team project for Data for Decisions (CAPP 30122) at the University of Chicago, with fixes I made after the course: the Census indicators now join correctly, applications with no reported income stay out of the income groups, the income filter works on the right scale, and lender rankings need at least 50 applications. The original is at [uchicago-2026-capp30122/project-data-4-decisions](https://github.com/uchicago-2026-capp30122/project-data-4-decisions).

## Final Abstract
MortgageMatch is an interactive Illinois mortgage-lending dashboard built from multiple public data sources. The project combines Home Mortgage Disclosure Act (HMDA) application-level records, U.S. Census American Community Survey county-level indicators and HMDA lender reference data to help users explore patterns in mortgage approvals and denials across borrowers, places, and institutions. It downloads raw HMDA and Census data, standardizes county and lender identifiers, makes analysis-ready variables such as approval outcome, income bands, and loan amount bands, and merges these sources into a unified dataset for analysis. The application allows users to interact with the data through filters such as applicant age and income range, and it supports visual analysis of approval and denial outcomes by county, lender, income band, and loan amount.


## Team Members
- Ahmed Raza Khan Lodhi
- Gabriela Norley Medrano Torres
- Muhammad Ijlal Khan
- Azatbek Nurbekov


## What the Project Does
MortgageMatch has four main layers:

1. **Data acquisition**
   - downloads Illinois HMDA application records
   - downloads HMDA lender metadata
   - downloads Illinois ACS county-level socioeconomic indicators

2. **Data reconciliation and processing**
   - joins lender names to HMDA using `lei`
   - joins county names using `county_code`
   - joins ACS indicators to the mortgage dataset by `county_name`
   - leaves applications with no reported income out of the income bands
   - creates analysis fields such as `outcome`, `outcome_binary`, `income_band`, and `loan_amount_band`

3. **Analysis and metrics**
   - computes statewide summary metrics
   - computes county-level and income-band denial summaries
   - supports lender- and county-level comparisons

4. **Interactive output**
   - **Overview** page: statewide KPIs, a county map of denial rates, top counties and lenders by denial rate, and heatmaps by income and loan amount
   - **MortgageMatch** page: filters for applicant age and income range, with the top counties and lenders by approval rate and by number of approvals (only counties and lenders with at least 50 matching applications are ranked)


## Screenshots
![Overview page with the county map of denial rates](screenshots/1.%20Screenshot.png)
![Overview charts: denial rates by county, lender, income and loan amount](screenshots/2.%20Screenshot.png)
![MortgageMatch page: top counties and lenders for the chosen ages and incomes](screenshots/3.%20Screenshot.png)


## How to Run
Run these commands from the root of the repository. They need [uv](https://docs.astral.sh/uv/).

The processed data is already in `src/data`, so you can start the dashboard right away:

```bash
uv sync
uv run python -m src.mortgagematch.app
```

Then open http://127.0.0.1:8050 in your browser.

To download fresh data and rebuild every file in `src/data` (the HMDA download is about 100 MB and can take a few minutes):

```bash
uv run python -m src.mortgagematch.get_all
```

To rebuild only the processed files from the raw data (run `get_all` once first, since the raw HMDA file is too large to keep in the repository):

```bash
uv run python -m src.mortgagematch.processed
uv run python -m src.mortgagematch.metrics
```

To run the tests and the linter:

```bash
uv run pytest
uv run ruff check .
```


## Data Sources
1. **CFPB / FFIEC HMDA Data Browser API**  
   Illinois HMDA application records for originated and denied loans.

2. **CFPB / FFIEC HMDA Filers endpoint**  
   Lender metadata used to map LEIs to lender names.

3. **U.S. Census Bureau ACS 5-Year API (2022)**  
   County-level socioeconomic indicators for Illinois including income, poverty, unemployment, education, rent, home value, and housing tenure.


## Project Video
https://www.youtube.com/watch?v=2Lru3lukzRI
