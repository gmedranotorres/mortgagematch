# data-4-decisions

## Abstract

MortgageMatch is a consumer-focused, beginner-friendly project that helps people understand mortgage outcomes in the United States using public data. Getting a mortgage is one of the biggest decisions in everyday life, but many people have little visibility into how approval and denial patterns vary by location, by loan size, by income range, and by lender.

Our project will build an interactive CLI program that also generates a simple HTML report. For our first version, we will focus on **Illinois**, summarize results at the **county** level, and use **one year (2024)** to keep the data manageable and the results easy to explain. Users will be able to select a county (optional) and a simple borrower profile (income band, loan amount band, and loan purpose). Outputs will show both **rates and counts**, and we will use minimum sample-size rules to avoid misleading comparisons. 

---

## Data Sources

### Data Source #1: Home Mortgage Disclosure Act (Public Modified Loan Application Register) — 2024

Source URL: https://ffiec.cfpb.gov/data-publication/modified-lar
Documentation: https://ffiec.cfpb.gov/documentation/publications/modified-lar/resources/supporting-resources

Source Type: **Bulk Data**
Number of Records (rows): **394,445** (Illinois, 2024)
Total Attributes in Raw Data (columns): **85**
Attributes Used in Analysis (columns) = **30**

Current Status: We downloaded the full 2024 HMDA Modified LAR bulk file and processed it using a chunk-based data ingestion and filtering process implemented in Python using pandas to handle the file size efficiently. The data were filtered to a single state (Illinois) during ingestion and saved as a Parquet file to improve performance and reproducibility. We selected a focused subset of 30 variables related to loan outcomes, applicant characteristics, loan approval and risk-related variables, and property information.

Challenges: The HMDA dataset is very large, and many variables are only reported for certain types of loans. Because of this, important fields such as interest rate, debt-to-income ratio, and loan-to-value ratio are missing from many observations. To make the data easier to work with, we converted the raw text file into Parquet format and limited the analysis to a smaller set of relevant variables. Another challenge is that many values in HMDA are reported using numeric codes or are marked as not applicable, especially for denial reasons. We also need to carefully define which loans are included in the analysis so that comparisons across lenders and applicant groups are fair and meaningful. In later steps, we will apply clear sample restrictions and perform additional checks to make sure our results are reliable.

---

### Data Source #2: Home Mortgage Disclosure Act (Institution Information for Lender Names) — 2024

Source URL: https://ffiec.cfpb.gov/data-publication/snapshot-national-loan-level-dataset/2024  
Source Type: Bulk download (public institution file published with annual releases)  
Approximate Number of Records (rows): **To be confirmed** after download (one row per reporting lender)  
Approximate Number of Attributes (columns): **To be confirmed** after download  

Current Status (as of today):
- We have identified this dataset for lender names, but we have **not downloaded or explored it yet**.
- By next Sunday, we plan to download the 2024 institution file(s) and confirm which field(s) provide the lender’s display name.

How we will use it:
- Join lender names to loan application records using the lender’s Legal Entity Identifier.

Challenges / uncertainty:
- Confirming the most stable “lender name” field for 2024 so the report is consistent and readable.

---

### Data Source #3: American Community Survey (County Context) from the United States Census Bureau

Source URL: https://www.census.gov/programs-surveys/acs/data/data-via-api.html  
Source Type: API (Census API)  
Approximate Number of Records (rows): About **102** counties for Illinois per request  
Approximate Number of Attributes (columns): We will start with about **10–20** county indicators  

Current Status (as of today):
- We have chosen this dataset for county context, but we have **not pulled the data yet**.
- By next Sunday, we plan to run one successful Illinois county pull and save the results locally.

Planned county indicators (examples for the first version):
- Household income indicator(s)
- Poverty indicator(s)
- Housing cost indicator(s)
- Education indicator(s)
- Housing occupancy indicator(s)

Challenges / uncertainty:
- Choosing a set of indicators that is meaningful but not overwhelming.
- Treating these as background context, not causes.

---

### Data Source #4: Freddie Mac Mortgage Rate Series (Market Context for 2024)

Source URL: https://www.freddiemac.com/pmms/pmms_archives  
Source Type: Bulk download (historical data provided by Freddie Mac)  
Approximate Number of Records (rows): Weekly observations (we will filter to year 2024)  
Approximate Number of Attributes (columns): Small (date + rate fields)  

Current Status (as of today):
- We have identified this dataset, but we have **not downloaded it yet**.
- By next Sunday, we plan to download the file and compute a simple 2024 summary (for example, average 30-year fixed rate).

How we will use it:
- Add one short “market context” line to the report for 2024, based on a simple yearly summary of the weekly rates.

Challenges / uncertainty:
- Aligning weekly data to a yearly summary (we will keep this simple and document the approach).

---

## Data Reconciliation Plan

### Unit of analysis (first version)

For the first version we will summarize results at the **county and year** level (Illinois, 2024).

Why:
- County-level reporting is easier to match across sources and typically avoids extremely small samples.
- One-year scope keeps the work manageable while still producing meaningful results for users.

### How we will connect the datasets

1) Loan applications → lender names  
- The Home Mortgage Disclosure Act loan application data includes the lender’s Legal Entity Identifier.
- The Home Mortgage Disclosure Act institution dataset includes Legal Entity Identifier and lender name.
- We will join using Legal Entity Identifier so the output can display lender names.

2) Loan applications → county context  
- The Home Mortgage Disclosure Act loan application data includes county information for Illinois.
- The American Community Survey can be pulled for Illinois counties.
- We will match counties by using consistent county codes (we will ensure county codes are formatted consistently).

3) Mortgage rates (market context)  
- Freddie Mac provides weekly mortgage rates.
- We will compute a simple yearly summary for 2024 and attach it to the report as context (not as an explanatory factor).

### Clean internal dataset (what we will create)

For Illinois 2024, we will produce a clean dataset and/or summary tables that include:

- Year
- County (Illinois)
- Lender identifier and lender name
- Outcome category (originated or denied)
- Income band (we will create ranges)
- Loan amount band (we will create ranges)
- Loan purpose (home purchase vs refinance)
- County context indicators (from the American Community Survey)
- One mortgage rate context value for 2024 (from Freddie Mac)

Missing data rules:
- Missing income or loan amount will be labeled as “Unknown” rather than dropped.
- Outputs will always show counts with rates.

---

## Project Plan

### Where we are right now vs where we want to be by the Milestone 2 deadline

#### Where we are right now (today)
- We have finalized scope and data sources, but we are **at the beginning technically**:
  - No data downloaded yet
  - No scripts for download/clean/join/report
  - No joins proven
  - No output generated
  - No tests written

#### Where we want to be by next Sunday (Milestone 2 deadline)
By next Sunday we aim to have a small but real proof for Illinois 2024:

1) Data in hand (downloaded and saved locally)
- HMDA 2024 loan-level file downloaded and filtered to Illinois
- HMDA 2024 institution file downloaded
- ACS pull completed for Illinois counties and saved locally
- Freddie Mac rate file downloaded and a 2024 yearly summary computed

2) Data explored enough for Milestone 2 documentation
- Rows and columns reported for each dataset
- Minimum column set for HMDA confirmed

3) Joins proven feasible
- Join lender names to HMDA using Legal Entity Identifier (at least on a sample)
- Join ACS county context to HMDA using county codes (at least on a sample)

4) First output produced
- A simple statewide table for Illinois 2024: originated vs denied counts and rate
- One simple profile table (income band or loan amount band)
- One simple county table (top 10 counties by denial rate, with counts)
- One basic HTML report saved

5) At least minimal testing started
- 1–2 basic tests (for parsing or join-key formatting)

### Key components (and ownership)

- HMDA loan data (download + Illinois filter + basic cleaning): **Muhammad Ijlal Khan**
- Lender names dataset (download + join mapping): **Gabriela Norley Medrano Torres**
- ACS county context (API pull + county formatting + join): **Azatbek Nurbekov**
- Integration + analysis tables + guardrails + project coordination: **Ahmed Lodhi**
- Report assembly and presentation polish will be shared, with Gabriela leading HTML structure.

### Weekly outlook (through Milestone 3 prototype)

- Week 4 (Milestone 2): data downloaded, explored, and joins proven on at least one year (2024)
- Weeks 5–6: build clean pipeline + stable summary tables + CLI interface options
- Week 7 (Milestone 3): working CLI that generates an HTML report from real data + minimal tests + README started

---

## Questions

1) For the first version, is it okay if we focus only on “originated” and “denied” outcomes and treat other outcomes as “excluded,” as long as we clearly document that decision?

2) Is the county level a good default for matching and reporting, even though it is less detailed than smaller geographic areas?

3) For lender comparisons, what minimum count would you recommend before we show a lender in a county table (for example, 30 or 50 records)?

4) For the American Community Survey, is starting with about 10–20 county indicators a reasonable size for the first version, or should we start smaller?

5) For the Freddie Mac mortgage rate series, is using a simple yearly average for 2024 a reasonable way to add market context?

6) For interactivity, is a CLI plus a saved HTML report enough for a strong prototype, assuming the report is clear and reproducible?

---

## Scope Change Log (what changed since earlier planning and why)

1) We decided to use **one year (2024)** for the first version  
Why:
- It keeps the project manageable early on and reduces risk while we build a reliable pipeline.
- Once the pipeline works for one year, adding more years later is straightforward.

2) We are definitely including Freddie Mac rate context  
Why:
- It adds simple, understandable “market conditions” context for the year without much extra complexity.

3) We are **not using the Federal Housing Finance Agency House Price Index** for now  
Why:
- It adds extra work and explanation, but it does not improve our main outputs (county and lender comparisons) as much as lender names + county context do.
- We want to protect time for a reliable pipeline, a clear report, and solid testing.
