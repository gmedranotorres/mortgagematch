# MortgageMatch (Illinois Mortgage Data Pipeline) Abstract

MortgageMatch is an interactive Illinois mortgage-lending dashboard built from multiple public data sources. The project combines Home Mortgage Disclosure Act (HMDA) application-level records with U.S. Census American Community Survey county-level indicators and HMDA lender reference data to help users explore patterns in mortgage approvals and denials across borrowers, places, and institutions. It downloads raw HMDA and Census data, standardizes county and lender identifiers, makes analysis-ready variables such as approval outcome, income bands, and loan amount bands, and merges these sources into a unified dataset for analysis.

The application allows users to interact with the data through slicers such as applicant age and income range, and it supports visual analysis of approval and denial outcomes by county, lender, income band, loan purpose, and loan amount. MortgageMatch gives users a practical way to investigate how lending outcomes vary across segments of the Illinois housing market.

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
