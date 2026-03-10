# MortgageMatch


## Final Abstract
MortgageMatch is an interactive Illinois mortgage-lending dashboard built from multiple public data sources. The project combines Home Mortgage Disclosure Act (HMDA) application-level records, U.S. Census American Community Survey county-level indicators and HMDA lender reference data to help users explore patterns in mortgage approvals and denials across borrowers, places, and institutions. It downloads raw HMDA and Census data, standardizes county and lender identifiers, makes analysis-ready variables such as approval outcome, income bands, and loan amount bands, and merges these sources into a unified dataset for analysis. The application allows users to interact with the data through filters such as applicant age and income range, and it supports visual analysis of approval and denial outcomes by county, lender, income band, loan purpose, and loan amount. 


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
   - creates analysis fields such as `outcome`, `outcome_binary`, `income_band`, and `loan_amount_band`

3. **Analysis and metrics**
   - computes statewide summary metrics
   - computes county-level and income-band denial summaries
   - supports lender- and county-level comparisons

4. **Interactive output**
   - slicers in the app for applicant age and income range
   - dashboard charts for income, purpose, loan amount, lender outcomes, heatmaps, and scatterplots


## Screenshot
[Link from github](https://github.com/uchicago-2026-capp30122/project-data-4-decisions/tree/main/screenshots)


## How to Run
These are the intended command-line steps for the final project. To run this following commands, you need to be in directory “project-data-4-decisions”:
uv run python -m src.mortgagematch.get_all
uv run python -m src.mortgagematch.processed
uv run python -m src.mortgagematch.app


## Data Sources
1. **CFPB / FFIEC HMDA Data Browser API**  
   Illinois HMDA application records for originated and denied loans.

2. **CFPB / FFIEC HMDA Filers endpoint**  
   Lender metadata used to map LEIs to lender names.

3. **U.S. Census Bureau ACS 5-Year API (2022)**  
   County-level socioeconomic indicators for Illinois including income, poverty, unemployment, education, rent, home value, and housing tenure.


## Project Video
https://www.youtube.com/watch?v=2Lru3lukzRI