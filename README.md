# project-data-4-decisions

# MortgageMatch (Illinois Mortgage Data Pipeline)

MortgageMatch is a beginner-friendly Python project that builds a simple data pipeline to analyze mortgage application outcomes in Illinois.

It downloads raw data from public sources, cleans and combines the data, creates a processed dataset, and generates an HTML report with useful summaries such as:

- statewide approval and denial rates
- top counties by denial rate
- top lenders by loan volume
- denial rates by income group and loan size
- mortgage rate context (Freddie Mac / FRED)

This project is designed to be easy to extend in the later part of our lives.

## What this project does

The pipeline focuses on Illinois HMDA mortgage application data for a selected year (default is **2024**).

It performs the following steps:

1. Downloads raw data from APIs and public sources
2. Cleans and filters the HMDA data
3. Creates helpful grouped variables (income bands and loan amount bands)
4. Merges county-level demographic data (ACS)
5. Generates a clean HTML report for quick analysis


## Who this is for
This project is a good fit if you are:
- building a policy / public data analysis project
- interested in mortgage access and denial patterns
- looking for a portfolio project with a complete workflow

## Project workflow at a glance

The project has three main stages:

### 1) Download raw data
Downloads HMDA records, lender names, county demographic data, county names, and mortgage rates.

### 2) Build processed dataset
Keeps only key columns, filters outcomes, creates analysis-ready variables, and merges county context if available.

### 3) Generate report
Creates an HTML report with tables and an optional county map.

## Data sources used

This project pulls data from public sources, including:

- **CFPB / FFIEC HMDA API** for mortgage application records
- **HMDA filers API** for lender names (LEI to lender mapping)
- **U.S. Census ACS API** for county-level demographics
- **Census county names API** for county name lookup
- **FRED (Freddie Mac PMMS series)** for 30-year mortgage rates

## Project structure 

mortgagematch/
├─ mortgagematch/
│  ├─ config.py
│  ├─ download_hmda.py
│  ├─ download_lenders.py
│  ├─ download_acs.py
│  ├─ download_county_names.py
│  ├─ download_rates.py
│  ├─ build.py
│  ├─ report.py
├─ data/
│  ├─ raw/
│  └─ processed/
└─ reports/
