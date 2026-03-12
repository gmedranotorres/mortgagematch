
# MortgageMatch Final Milestone

## 1. Data Documentation
MortgageMatch is built from three public datasets that together support a reconciled and interactive view of mortgage lending outcomes in Illinois.

### Source 1: HMDA application-level data
The project uses Illinois mortgage application records from the CFPB/FFIEC HMDA Data Browser CSV endpoint. The download script fetches Illinois records for a chosen year and restricts the extract to key application outcomes, specifically originated and denied loans. The script saves the raw file locally for cleaning and analysis. This source is the core transaction-level dataset and provides the main mortgage variables, including lender LEI, action taken, county code, loan amount, income, loan purpose, and applicant age.

### Source 2: HMDA lender metadata
The project also pulls lender metadata from the HMDA filers. This source maps each lender LEI to a lender name. It is used to enrich the HMDA application data so the final dashboard can display lender-level comparisons in an understandable format.

### Source 3: U.S. Census ACS county data
The third source is the 2022 American Community Survey 5-year API for Illinois counties. This script downloads county-level socioeconomic indicators such as population, median household income, poverty counts and rates, unemployment counts and rates, educational attainment, homeownership rate, median rent, and median home value. A second county-name file is also generated to support harmonization of county identifiers between sources.

### Data reconciliation and flow
- **’lei’** connects HMDA application records to lender metadata.
- **’county_code’ / ‘county_name’** connects HMDA records to county reference data and then to ACS county-level indicators.
The overall flow is:
1. Download raw HMDA data, lender data, and ACS county data.
2. Keep the key HMDA variables required for the dashboard and analysis.
3. Filter HMDA to Illinois and to originated/denied loans.
4. Create derived variables such as ‘outcome’, ‘outcome_binary’, ‘income_band’, ‘loan_amount_band’, etc.
5. Merge lender names by ‘lei’.
6. Merge county names by ‘county_code’.
7. Merge ACS county features by ‘county_name’.
8. Save a single processed file for the app, charts, and metrics modules.

### Data challenges and gaps
There were few data limitations:
- HMDA and Census operate at different levels of aggregation: HMDA is application-level, while ACS is county-level.
- Income in HMDA is recorded in thousands, while loan amount is in dollars.
- Applicant age values can contain irregular placeholders such as ‘8888’, which were removed.

## 2. Project Structure
The project is organized as a multi-stage Python pipeline with a front-end layer.
## Repository / Module Structure
project-root/
└── milestones/
│       ├── final.md
└── screenshots/
│       ├── 1. Screenshot.png
│       ├── 2. Screenshot.png
│       ├── 3. Screenshot.png
└── src/
│   └──  data/
│       ├── processed/
│       ├── raw/
│   └── mortgagematch/
│       ├── __pycache__/
│       ├── assets/
│       ├── pages/
│       ├── __init__.py
│       ├── app.py
│       ├── charts.py
│       ├── config.py
│       ├── get_all.py
│       ├── get_census.py
│       ├── get_hmda.py
│       ├── main.py
│       ├── metrics.py
│       ├── processed.py
│       ├── static_graphs.py
└── tests/
│   └── test_everything.py
└── .gitignore
└── README.md
└── pyproject.toml
└── uv.lock

### Data ingestion modules
- **’get_hmda.py’** downloads Illinois HMDA records and lender metadata.
- **’get_census.py’** downloads Illinois ACS county indicators and county reference data.
- **’get_all.py’** acts as an orchestrator that runs all acquisition steps together.

### Data cleaning and reconciliation module
- **’processed.py’** reads the raw files, filters the HMDA data, engineers the main variables, and performs the key joins across lender and county data.

### Metrics and analysis modules
- **’metrics.py’** computes statewide summary metrics, county-level denial rates, income-band summaries, and lender-level denial summaries, then writes processed outputs to disk.
- **’charts.py’** contains reusable analytical transforms and chart builders. It supports grouped bar charts, stacked bars, heatmaps, lender comparisons, and scatterplots for interactive visual analysis.

### Application layer
- **’app.py’** is the interactive layer. It loads the processed file and provides user-facing filters, currently including applicant age and income range slicers. It recalculates county and lender level summaries from the filtered data and presents top 10 outputs dynamically.

### Command-line execution expectation
1. run data acquisition
2. run processing/reconciliation
3. optionally run metrics
4. run the application/webpage

## 3. Team Responsibilities
### Ahmed Raza Khan Lodhi
Ahmed implemented the acquisition layer for the project. His work includes the HMDA download script, Census download script, lender and county reference pulls, and the combined fetch script that runs the full raw-data pipeline. Ahmed also implemented slicer functionality in ‘app.py’, specifically the applicant-age and income-range filters that drive the interactive summaries. He also helped with tests and documentation.
### Gabriela Norley Medrano Torres
Gabriela implemented the cleaned and reconciled data layer and the metrics pipeline. Her work includes filtering the HMDA data to the relevant Illinois outcomes, modify the outcome and creating the variables, joining lender and county datasets, attaching ACS county features, and producing metrics outputs such as county-level and income-band denial summaries. She also helped with tests and documentation.
### Muhammad Ijlal Khan
Ijlal implemented the analytical chart layer. His work includes the chart-transform functions and the Altair visualizations for loan purpose denial rates, loan amount outcomes, lender comparisons, income-band outcomes, the income-purpose heatmap, and the income-loan scatter plot. He also helped with tests and documentation.
### Azatbek
Azatbek is responsible for final integration and the webpage/front-end assembly. This contribution includes combining the processed data layer, metrics, charts, and filtering logic into a coherent final interface suitable for demonstration at the project fair and in the video. He also helped with tests and documentation.

## 4. Final Thoughts
MortgageMatch set out to build an applied, data-driven housing finance dashboard that remains realistic in scope for a quarter-long team effort. The project succeeds in combining multiple public datasets, performing reconciliation, generating analysis-ready features, and exposing results through interactive filtering and visual output.