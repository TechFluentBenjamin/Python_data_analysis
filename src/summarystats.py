# This script analyzes processed CSV files and generates a summary report with descriptive statistics.

import os
import pandas as pd


def get_processed_dir():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(script_dir)
    return os.path.join(project_root, "data", "processed")


def analyze_csv_files(file_list, processed_dir):
    all_summaries = []

    for file_name in file_list:
        file_path = os.path.join(processed_dir, file_name)
        if not os.path.exists(file_path):
            print(f"Warning: {file_path} not found. Skipping.")
            continue

        df = pd.read_csv(file_path)
        df.columns = df.columns.str.strip()

        # Exclude yearID (case-insensitive) since it does not need analysis
        cols_to_drop = [c for c in df.columns if c.lower() == "yearid"]
        if cols_to_drop:
            df = df.drop(columns=cols_to_drop)

        summary = df.describe().T
        summary.index.name = "Attribute Name"
        summary["Source File"] = file_name
        all_summaries.append(summary)

    if not all_summaries:
        return pd.DataFrame()

    final_report = pd.concat(all_summaries, axis=0)

    final_report = final_report.rename(
        columns={
            "count": "Valid Count",
            "mean": "Mean",
            "std": "Std Deviation",
            "min": "Min",
            "50%": "Median",
            "25%": "25th Percentile",
            "75%": "75th Percentile",
            "max": "Max",
        }
    )

    # Calculate IQR while quartiles are still numeric
    q25 = final_report["25th Percentile"]
    q75 = final_report["75th Percentile"]
    final_report["IQR"] = q75 - q25

    iqr_series = final_report.pop("IQR")
    source_idx = final_report.columns.get_loc("Source File")
    final_report.insert(source_idx, "IQR", iqr_series)

    final_report["Valid Count"] = final_report["Valid Count"].astype(int)
    float_cols = [
        "Mean",
        "Min",
        "Median",
        "25th Percentile",
        "75th Percentile",
        "IQR",
        "Max",
        "Std Deviation",
    ]
    final_report[float_cols] = final_report[float_cols].astype(object)

    def format_row(row):
        is_salary = "salary" in str(row["Source File"]).lower()
        for col in float_cols:
            if col in row and pd.notnull(row[col]):
                val = float(row[col])
                if is_salary:
                    row[col] = f"${val:,.2f}"
                else:
                    row[col] = f"{val:.2f}"
        return row

    final_report = final_report.apply(format_row, axis=1)
    final_report = final_report.sort_values(by=["Source File", "Attribute Name"])
    return final_report


def find_iqr_outliers(df, column):
    series = pd.to_numeric(df[column], errors="coerce").dropna()
    q1 = series.quantile(0.25)
    q3 = series.quantile(0.75)
    iqr = q3 - q1

    lower_bound = q1 - 1.5 * iqr
    upper_bound = q3 + 1.5 * iqr

    num_col = pd.to_numeric(df[column], errors="coerce")
    outliers = df.loc[(num_col < lower_bound) | (num_col > upper_bound)]

    return {
        "q1": q1,
        "q3": q3,
        "iqr": iqr,
        "lower_bound": lower_bound,
        "upper_bound": upper_bound,
        "count": len(outliers),
        "rows": outliers,
    }


def display_paged_report(report):
    pd.set_option("display.max_columns", None)
    pd.set_option("display.max_rows", None)
    pd.set_option("display.width", 80)

    page_1_cols = ["Valid Count", "Mean", "Std Deviation"]
    print("\n--- Part 1: Count, Mean, and Std Deviation ---")
    print(report[page_1_cols].to_string())

    page_2_cols = [
        "Min",
        "25th Percentile",
        "Median",
        "75th Percentile",
        "Max",
    ]
    print("\n--- Part 2: Min, Quartiles, Median, and Max ---")
    print(report[page_2_cols].to_string())

    page_3_cols = ["IQR", "Source File"]
    print("\n--- Part 3: IQR and Source File ---")
    print(report[page_3_cols].to_string())


if __name__ == "__main__":
    target_files = ["batting_clean.csv", "salary_adjusted.csv"]
    processed_dir = get_processed_dir()
    print(f"Starting analysis from '{processed_dir}' " "(excluding yearID)...\n")

    report = analyze_csv_files(target_files, processed_dir=processed_dir)

    if not report.empty:
        display_paged_report(report)
    else:
        print("No data was processed.")
