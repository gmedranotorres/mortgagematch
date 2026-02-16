#I created this folder with the mortgage match code modified
#to work in my local repository

Scripts to run in order one by one:
1. uv run python download_hmda.py
2. uv run python download_acs.py
3. uv run python download_county_names.py
4. uv run python download_lenders.py
5. uv run python download_rates.py
6. uv run python build.py
7. uv run python report.py

'''What each script does (high-level)
download_hmda.py: downloads HMDA CSV (IL, 2024, actions 1+3) into data/raw/hmda_2024.csv

download_acs.py: pulls Illinois county-level ACS variables into data/raw/acs_il_county.csv (used for merge)

download_county_names.py: pulls county codes + names into data/raw/il_county_names.csv

download_lenders.py: pulls HMDA filers (lenders list) into data/raw/hmda_lenders_2024.csv

build.py: reads raw HMDA → keeps key columns → filters IL → keeps originated/denied → makes income/loan bands → cleans county codes → optionally merges ACS → saves data/processed/hmda_il_2024_core.csv

report.py: reads processed file + optional lookups → builds HTML tables → saves reports/report_il_2024.html

LEI Data GLEIF Concatenated Files (To have the name of the institutions, not just their identifier: https://www.gleif.org/en/lei-data/gleif-concatenated-file/download-the-concatenated-file'''