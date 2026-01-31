# 1. Starter analysis
"""
HMDA IL 2024 - Core Underwriting Analysis
Run:
    python analysis_hmda_il_2024.py
"""

from pathlib import Path
import pandas as pd


PARQUET_PATH = Path("hmda_il_2024_core_underwriting.parquet")


def load_data(path: Path) -> pd.DataFrame:
    df = pd.read_parquet(path)

    # Optional: small cleanups / standardization
    # (HMDA uses codes; keeping as integers is fine)
    return df


def basic_eda(df: pd.DataFrame) -> None:
    print("\n--- Shape ---")
    print(df.shape)

    print("\n--- Columns ---")
    print(df.columns.tolist())

    print("\n--- Missingness (top 15) ---")
    missing = df.isna().mean().sort_values(ascending=False).head(15)
    print((missing * 100).round(2).astype(str) + "%")

    print("\n--- Action taken counts ---")
    print(df["action_taken"].value_counts(dropna=False).sort_index())

    print("\n--- Denial reasons (any of 1-4) ---")
    denial_cols = ["denial_1", "denial_2", "denial_3", "denial_4"]
    any_denial_reason = df[denial_cols].notna().any(axis=1)
    print(any_denial_reason.value_counts(dropna=False))


def denial_rate_by_group(df: pd.DataFrame) -> pd.DataFrame:
    """
    HMDA action_taken codes (for most years):
      1 = originated
      2 = approved but not accepted
      3 = denied
      4 = withdrawn
      5 = incomplete
      6 = purchased
      7 = preapproval denied
      8 = preapproval approved not accepted

    We'll define "denied" as action_taken == 3.
    """
    df = df.copy()
    df["is_denied"] = (df["action_taken"] == 3)

    # Example group: sex_applicant (HMDA codes)
    out = (
        df.groupby("sex_applicant", dropna=False)
          .agg(n=("is_denied", "size"),
               denied=("is_denied", "sum"),
               denial_rate=("is_denied", "mean"))
          .sort_values("denial_rate", ascending=False)
    )

    return out


def denial_rate_by_income_bins(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["is_denied"] = (df["action_taken"] == 3)

    # Income is in thousands in HMDA for many years (check your docs),
    # but your parquet stores numeric already, so bin directly.
    bins = [0, 30, 60, 90, 120, 200, 1_000_000]
    labels = ["0-30", "30-60", "60-90", "90-120", "120-200", "200+"]

    df["income_bin"] = pd.cut(df["income"], bins=bins, labels=labels, right=False)

    out = (
        df.groupby("income_bin", dropna=False)
          .agg(n=("is_denied", "size"),
               denied=("is_denied", "sum"),
               denial_rate=("is_denied", "mean"))
          .sort_index()
    )
    return out


def save_tables(*tables: tuple[str, pd.DataFrame], out_dir: Path = Path("outputs")) -> None:
    out_dir.mkdir(exist_ok=True)
    for name, t in tables:
        path = out_dir / f"{name}.csv"
        t.to_csv(path)
        print("Saved:", path)


def main() -> None:
    if not PARQUET_PATH.exists():
        raise FileNotFoundError(f"Parquet not found at: {PARQUET_PATH.resolve()}")

    df = load_data(PARQUET_PATH)

    # quick sanity check: should all be IL
    states = df["state"].dropna().unique()
    print("States found:", states)

    basic_eda(df)

    by_sex = denial_rate_by_group(df)
    print("\n--- Denial rate by sex_applicant ---")
    print((by_sex.assign(denial_rate=(by_sex["denial_rate"] * 100).round(2))).head(20))

    by_income = denial_rate_by_income_bins(df)
    print("\n--- Denial rate by income bins ---")
    print((by_income.assign(denial_rate=(by_income["denial_rate"] * 100).round(2))))

    save_tables(
        ("denial_by_sex", by_sex),
        ("denial_by_income_bin", by_income),
    )


if __name__ == "__main__":
    main()