# Script to analayze raw csv files
# This displays basic information, descriptive statistics, data types, and missing or incorrectly formatted values for each dataset.

import contextlib
import io
from pathlib import Path
import sys
import pandas as pd

DATA_DIR = Path("data/raw")
OUTPUT_REPORT = Path("analysis_report.txt")

# Prevent wide DataFrames and lists from wrapping around ~80 characters
pd.set_option("display.width", None)
pd.set_option("display.max_columns", None)
pd.set_option("display.expand_frame_repr", False)


class _TeeStream:

    def __init__(self, primary, secondary: io.StringIO) -> None:
        self._primary = primary
        self._secondary = secondary

    def write(self, data: str) -> int:
        self._primary.write(data)
        self._secondary.write(data)
        return len(data)

    def flush(self) -> None:
        self._primary.flush()
        self._secondary.flush()


def load_raw_datasets(
    data_dir: Path = DATA_DIR,
) -> dict[str, pd.DataFrame]:
    return {
        "batting.csv": pd.read_csv(data_dir / "batting.csv"),
        "people.csv": pd.read_csv(data_dir / "people.csv"),
        "salary.csv": pd.read_csv(data_dir / "salary.csv"),
    }


def display_basic_info(datasets: dict[str, pd.DataFrame]) -> None:
    print("=== 1. BASIC INFORMATION ===")
    for name, df in datasets.items():
        print(f"\n--- {name} ---")
        print(f"Shape: {df.shape[0]:,} rows x {df.shape[1]} columns")
        print("Columns:")
        for col in df.columns:
            print(f"  - {col}")
        print("Info:")
        df.info()
        print("First 5 rows:")
        print(df.head())


def calculate_descriptive_stats(datasets: dict[str, pd.DataFrame]) -> None:
    print("\n=== 2. DESCRIPTIVE STATISTICS ===")
    for name, df in datasets.items():
        print(f"\n--- {name} ---")
        desc = df.describe(include="all").astype(object)
        if "count" in desc.index:
            for col in desc.columns:
                val = desc.loc["count", col]
                if pd.notna(val):
                    desc.loc["count", col] = f"{int(round(float(val)))}"
        print(desc)


def identify_data_types(datasets: dict[str, pd.DataFrame]) -> None:
    print("\n=== 3. COLUMN DATA TYPES ===")
    for name, df in datasets.items():
        print(f"\n--- {name} ---")
        dtype_table = pd.DataFrame(
            {
                "column": df.columns,
                "dtype": [str(df[col].dtype) for col in df.columns],
            }
        )
        print(dtype_table.to_string(index=False))


def check_missing_and_malformed_values(datasets: dict[str, pd.DataFrame]) -> None:
    print("\n=== 4. MISSING OR INCORRECTLY FORMATTED VALUES ===")

    # Columns that should parse cleanly as numeric or integer values when present
    numeric_candidates = {
        "yearid",
        "stint",
        "g",
        "ab",
        "r",
        "h",
        "2b",
        "3b",
        "hr",
        "rbi",
        "sb",
        "cs",
        "bb",
        "so",
        "ibb",
        "hbp",
        "sh",
        "sf",
        "gidp",
        "birthyear",
        "birthmonth",
        "birthday",
        "deathyear",
        "deathmonth",
        "deathday",
        "weight",
        "height",
        "salary",
    }

    for name, df in datasets.items():
        print(f"\n--- {name} ---")
        total_cells = df.size
        problem_mask = df.isna()

        for col in df.columns:
            col_lower = col.strip().lower()
            if col_lower in numeric_candidates and not pd.api.types.is_numeric_dtype(
                df[col]
            ):
                # Non-null values that fail numeric parsing count as incorrectly formatted
                non_null = df[col].dropna()
                parsed = pd.to_numeric(
                    non_null.astype(str).str.strip().str.replace(",", "", regex=False),
                    errors="coerce",
                )
                bad_indices = non_null.index[parsed.isna()]
                problem_mask.loc[bad_indices, col] = True

        problem_count = int(problem_mask.to_numpy().sum())
        problem_pct = (problem_count / total_cells * 100) if total_cells > 0 else 0.0

        print(
            f"Total missing or incorrectly formatted cells: {problem_count:,} / {total_cells:,}"
        )
        print(f"Percentage missing or incorrectly formatted: {problem_pct:.2f}%")

        col_summary = pd.DataFrame(
            {
                "column": df.columns,
                "missing_count": [int(df[col].isna().sum()) for col in df.columns],
                "problem_count": [int(problem_mask[col].sum()) for col in df.columns],
                "problem_pct": [
                    (
                        round(int(problem_mask[col].sum()) / len(df) * 100, 2)
                        if len(df) > 0
                        else 0.0
                    )
                    for col in df.columns
                ],
            }
        )
        print(col_summary.to_string(index=False))


def categorize_missing_and_malformed(
    datasets: dict[str, pd.DataFrame],
) -> dict[str, pd.DataFrame]:
    print("\n=== ISSUE BREAKDOWN (MISSING VS. INCORRECTLY FORMATTED) ===")

    # Columns expected to be whole integers when present
    int_columns = {
        "yearid",
        "stint",
        "g",
        "ab",
        "r",
        "h",
        "2b",
        "3b",
        "hr",
        "rbi",
        "sb",
        "cs",
        "bb",
        "so",
        "ibb",
        "hbp",
        "sh",
        "sf",
        "gidp",
        "birthyear",
        "birthmonth",
        "birthday",
        "deathyear",
        "deathmonth",
        "deathday",
        "weight",
        "height",
        "salary",
    }

    # Columns expected to parse as numeric (including floats if needed)
    float_columns: set[str] = set()

    results: dict[str, pd.DataFrame] = {}

    for name, df in datasets.items():
        print(f"\n--- {name} ---")
        rows = []

        for col in df.columns:
            col_lower = col.strip().lower()
            series = df[col]

            missing_count = 0
            string_to_int_count = 0
            string_to_float_count = 0

            for val in series:
                # 1. Standard NaN / None / NaT check
                if pd.isna(val):
                    missing_count += 1
                    continue

                # 2. Blank or whitespace-only strings count as missing
                if isinstance(val, str) and val.strip() == "":
                    missing_count += 1
                    continue

                # 3. Check integer columns: flag strings or non-integer values
                if col_lower in int_columns:
                    if isinstance(val, bool):
                        string_to_int_count += 1
                    elif isinstance(val, (int, float)):
                        if not float(val).is_integer():
                            string_to_int_count += 1
                    else:
                        cleaned = str(val).strip().replace(",", "")
                        try:
                            num = float(cleaned)
                            if not num.is_integer():
                                string_to_int_count += 1
                            else:
                                # String digits like "12" or "12.0" stored in an object/string column
                                string_to_int_count += 1
                        except ValueError:
                            string_to_int_count += 1

                # 4. Check float/numeric columns if any are configured
                elif col_lower in float_columns:
                    if isinstance(val, bool):
                        string_to_float_count += 1
                    elif not isinstance(val, (int, float)):
                        cleaned = str(val).strip().replace(",", "")
                        try:
                            float(cleaned)
                            string_to_float_count += 1
                        except ValueError:
                            string_to_float_count += 1

            total_issues = missing_count + string_to_int_count + string_to_float_count
            issue_pct = (total_issues / len(df) * 100) if len(df) > 0 else 0.0

            rows.append(
                {
                    "column": col,
                    "missing": missing_count,
                    "string_to_int": string_to_int_count,
                    "string_to_float": string_to_float_count,
                    "total_issues": total_issues,
                    "issue_pct_of_rows": round(issue_pct, 2),
                }
            )

        summary_df = pd.DataFrame(rows)
        results[name] = summary_df
        print(summary_df.to_string(index=False))
    return results


def main():
    datasets = load_raw_datasets()
    buffer = io.StringIO()
    tee = _TeeStream(sys.__stdout__, buffer)

    with contextlib.redirect_stdout(tee):
        display_basic_info(datasets)
        calculate_descriptive_stats(datasets)
        identify_data_types(datasets)
        check_missing_and_malformed_values(datasets)
        categorize_missing_and_malformed(datasets)

    OUTPUT_REPORT.write_text(buffer.getvalue(), encoding="utf-8")
    print(f"\nSaved copy-ready report to {OUTPUT_REPORT.resolve()}")


if __name__ == "__main__":
    main()