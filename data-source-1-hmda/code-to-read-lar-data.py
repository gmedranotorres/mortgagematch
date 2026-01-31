# 1. Number of columns: 85
#Input: gabriela@Gabrielas-MacBook-Air Final Project % uv run python code-to-read-lar-data.py
#Output: Number of fields per row: 85
#code
'''import pandas as pd

input_file = "2024_combined_mlar_header.txt"

with open(input_file, "r", encoding="utf-8", errors="replace") as f:
    first_line = f.readline().rstrip("\n")

n_fields = first_line.count("|") + 1
print("Number of fields per row:", n_fields)'''




# 2. Number of rows: 
#code
'''import pandas as pd

input_file = "2024_combined_mlar_header.txt"

chunksize = 1_000_000
il_count = 0

for chunk in pd.read_csv(
    input_file,
    sep="|",
    header=None,
    chunksize=chunksize,
    low_memory=False
):
    il_count += (chunk[9] == "IL").sum()

print("Number of Illinois rows:", il_count)'''
#Input: gabriela@Gabrielas-MacBook-Air Final Project % uv run python code-to-read-lar-data.py
#Output: Number of Illinois rows: 394445




# 3. rows × fields
#gabriela@Gabrielas-MacBook-Air Final Project % uv run python code-to-read-lar-data.py
#output
'''              0                     1          2             3            4   ...     80     81                82                       83                              84
0  activity_year                   lei  loan_type  loan_purpose  preapproval  ...  aus_4  aus_5  reverse_mortgage  open_end_line_of_credit  business_or_commercial_purpose
1           2024  549300MZ8VZJOVC63092          2             1            2  ...    NaN    NaN                 2                        2                               2
2           2024  549300MZ8VZJOVC63092          3             1            2  ...    NaN    NaN                 2                        2                               2
3           2024  549300MZ8VZJOVC63092          2             1            2  ...    NaN    NaN                 2                        2                               2
4           2024  549300MZ8VZJOVC63092          1             1            2  ...    NaN    NaN                 2                        2                               2

[5 rows x 85 columns]'''
#code
'''import pandas as pd

input_file = "2024_combined_mlar_header.txt"

df_preview = pd.read_csv(
    input_file,
    sep="|",
    header=None,
    nrows=5
)

print(df_preview.head())'''




# 4. Extraction code: Illinois + selected columns + Parquet
#code
'''import pandas as pd

input_file = "2024_combined_mlar_header.txt"
output_file = "hmda_il_2024_core_underwriting.parquet"
chunksize = 1_000_000

COLS = {
    "activity_year": 0,
    "lei": 1,
    "loan_type": 2,
    "loan_purpose": 3,
    "occupancy_type": 6,
    "loan_amount": 7,
    "action_taken": 8,
    "state": 9,
    "county": 10,
    "census_tract": 11,

    "sex_applicant": 36,
    "age_applicant": 40,
    "income": 44,
    "rate_spread": 46,
    "lien_status": 48,
    "credit_model_app": 49,
    "denial_1": 51,
    "denial_2": 52,
    "denial_3": 53,
    "denial_4": 54,
    "interest_rate": 60,
    "dti": 62,
    "cltv": 63,
    "loan_term": 64,
    "property_value": 70,
    "total_units": 73,
    "mfa_units_pct": 74,
    "reverse_mortgage": 82,
    "open_end_loc": 83,
    "business_purpose": 84
}

usecols = sorted(COLS.values())
rename_map = {v: k for k, v in COLS.items()}

parts = []
for chunk in pd.read_csv(
    input_file,
    sep="|",
    header=None,
    usecols=usecols,
    chunksize=chunksize,
    dtype=str,              # <--- IMPORTANT: force everything to string
    low_memory=False
):
    il = chunk[chunk[COLS["state"]] == "IL"]
    if not il.empty:
        il = il.rename(columns=rename_map)
        parts.append(il)

df = pd.concat(parts, ignore_index=True)

# Convert a few columns to numeric AFTER concatenation (safe + consistent)
to_int = ["activity_year", "loan_type", "loan_purpose", "occupancy_type",
          "loan_amount", "action_taken", "sex_applicant", "lien_status",
          "credit_model_app", "denial_1", "denial_2", "denial_3", "denial_4",
          "loan_term", "reverse_mortgage", "open_end_loc", "business_purpose"]

to_float = ["income", "rate_spread", "interest_rate", "cltv", "property_value", "mfa_units_pct"]

for c in to_int:
    df[c] = pd.to_numeric(df[c], errors="coerce").astype("Int64")

for c in to_float:
    df[c] = pd.to_numeric(df[c], errors="coerce")

df.to_parquet(output_file, index=False)
print("Saved:", output_file, "shape:", df.shape)
print(df.dtypes)'''

# --- sanity checks in ipython---
'''print(df["activity_year"].unique()[:5])
print(df["income"].isna().mean())
print(df["action_taken"].value_counts(dropna=False).head(10))'''

