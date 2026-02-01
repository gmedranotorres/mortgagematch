# data-4-decisions

## Members

- Ahmed Raza Khan Lodhi ahmedlodhi@uchicago.edu
- Muhammad Ijlal Khan ijlal@uchicago.edu
- Azatbek Nurbekov anurbekov@uchicago.edu
- Gabriela Norley Medrano Torres gmedranotorres@uchicago.edu

## Abstract

Getting a mortgage is one of the biggest decisions in everyday life, but most people have little visibility into how **approval/denial** outcomes vary by location, borrower profile, and lender. Our project will build an interactive application that lets users explore mortgage outcomes (originated vs denied) for a chosen geography (initially one metro/state for feasibility) and a simplified applicant “profile” (e.g., income band, loan amount band, loan purpose/type—plus additional fields where available in the HMDA release). We will combine public HMDA loan-application records with neighborhood context from the American Community Survey (ACS) and housing-market conditions from the FHFA House Price Index to interpret patterns and changes over time. The application will produce clear, sample-size-aware comparisons (e.g., outcomes by profile, lender comparisons within a county, and trend shifts), along with documented limitations and non-causal language. Scope and features will be refined after initial data exploration and Professor/TA feedback.


## Preliminary Data Sources

### Data Source #1: HMDA Public Mortgage Data (Modified LAR)

Source URL: https://ffiec.cfpb.gov/data-publication/modified-lar
Source Type: Bulk Data
Summary: Public Home Mortgage Disclosure Act (HMDA) “modified loan application register” data that includes mortgage application outcomes (e.g., originated, denied) and selected applicant/loan attributes (fields vary by year/release). Published via the FFIEC/CFPB HMDA platform.
Challenges: The data is very large. Public fields vary across releases, so we will confirm which profile variables are available and scope to a single year and a single metro/state for the prototype. Some values may be missing or suppressed.

### Data Source #2: American Community Survey (ACS) via Census API

Source URL: https://www.census.gov/programs-surveys/acs/data/data-via-api.html
Source Type: API
Summary: Neighborhood socioeconomic context from the U.S. Census Bureau (income, poverty, housing cost burden, commuting, etc.) available at tract/county/state levels. We will use ACS variables to contextualize HMDA outcomes geographically.
Challenges: We must choose appropriate ACS tables/variables and align geographic keys consistently (tract GEOID vs county FIPS). We will document ACS margins of error where relevant.

### Data Source #3: FHFA House Price Index (HPI) — Housing Market Conditions

Source URL: https://www.fhfa.gov/data/hpi/datasets
Source Type: Bulk Data
Summary: FHFA House Price Index datasets measuring changes in single-family home values over time (national, state, metro/city series). We will use HPI as a housing-market context layer to interpret time trends in outcomes.
Challenges: We need to pick the most appropriate HPI flavor (e.g., purchase-only vs all-transactions) and geographic level (state vs metro) and ensure consistent time alignment with HMDA year/quarter.

### Data Source #4: Freddie Mac Primary Mortgage Market Survey (PMMS) — Rate Regime

Source URL: https://www.freddiemac.com/pmms/pmms_archives
Source Type: Bulk Data
Summary: Weekly mortgage-rate survey series (e.g., 30-year fixed) that can provide macro/rate-regime context when comparing outcomes over time.
Challenges: This is optional to avoid scope creep. We will incorporate it only if it adds clear interpretive value and remains lightweight.


## Questions

1. We’re new to HMDA. What’s the simplest way to start: should we pick just one state or one metro area so the dataset stays manageable?

2. For a beginner-friendly first version, is it okay if we only compare outcomes using a few fields like income band, loan amount band, and loan purpose/type, and ignore more complex fields unless we have time?

3. What would be the “right” geography level?. Is it easier to join everything at the county level first (instead of tract), even if it’s less detailed?

4. For the interactive part, is a **command-line program** that prints tables + saves a simple HTML report enough, or do you recommend a small web interface?

5. Are there any common mistakes students make with HMDA data that we should watch out for (e.g., misinterpreting denial reasons, missing values, or comparing lenders with tiny sample sizes)?
