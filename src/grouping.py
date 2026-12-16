# This script groups and analyzes data from the processed CSV files.

import os
import pandas as pd


def get_processed_dir():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(script_dir)
    return os.path.join(project_root, "data", "processed")


def verify_files(processed_dir):
    required_files = ["people_clean.csv", "batting_clean.csv", "salary_adjusted.csv"]
    try:
        for file in required_files:
            filepath = os.path.join(processed_dir, file)
            if not os.path.exists(filepath):
                raise FileNotFoundError(f"Missing required file: {filepath}")
        print("All files verified successfully.\n")
        return True
    except FileNotFoundError as e:
        print(f"Error during initialization: {e}")
        return False


def grouping_data(processed_dir):
    print("--- PART 1: PEOPLE DATA ---")

    people_path = os.path.join(processed_dir, "people_clean.csv")
    df_people = pd.read_csv(people_path)

    month_names = {
        1: "January",
        2: "February",
        3: "March",
        4: "April",
        5: "May",
        6: "June",
        7: "July",
        8: "August",
        9: "September",
        10: "October",
        11: "November",
        12: "December",
    }

    df_people["birthmonth_name"] = df_people["birthmonth"].map(month_names)

    month_counts = (
        df_people["birthmonth_name"]
        .value_counts()
        .reindex(list(month_names.values()))
        .rename_axis("birth_month")
        .reset_index(name="player_count")
    )

    print(month_counts.to_string(index=False))

    if not month_counts.empty:
        highest_month = month_counts.loc[month_counts["player_count"].idxmax()]
        lowest_month = month_counts.loc[month_counts["player_count"].idxmin()]

        difference = int(highest_month["player_count"] - lowest_month["player_count"])
        percentage_diff = (difference / int(lowest_month["player_count"])) * 100

        print(
            f"\nHighest: {highest_month['birth_month']} ({int(highest_month['player_count']):,})"
        )
        print(
            f"Lowest:  {lowest_month['birth_month']} ({int(lowest_month['player_count']):,})"
        )
        print(f"Difference between highest and lowest birth month: {difference:,}")
        print(f"Percentage difference: {percentage_diff:.2f}%")
        #input ("\nPress Enter to continue...")  # Pause before exiting so the viewer can read the output


def batting_data(processed_dir):
    print("\n--- PART 2: BATTING DATA ---")

    batting_path = os.path.join(processed_dir, "batting_clean.csv")
    df_batting = pd.read_csv(batting_path)
    rbi = df_batting["rbi"]

    mean_rbi = rbi.mean()
    print(f"Mean RBI: {mean_rbi:,.2f}\n")

    q25 = rbi.quantile(0.25)
    q75 = rbi.quantile(0.75)

    bins = [float("-inf"), q25, q75, float("inf")]
    labels = ["Bottom 25%", "Between 25% and 75%", "Above 75%"]

    range_counts = (
        pd.cut(rbi, bins=bins, labels=labels, include_lowest=True)
        .value_counts()
        .reindex(labels)
    )

    print("RBI Range Counts:")
    print(range_counts.to_string())

    earliest_year = df_batting["yearid"].min()
    most_recent_year = df_batting["yearid"].max()
    print(f"\nData Range: {earliest_year} to {most_recent_year}")

    year_bins = [1985, 1990, 2000, 2020, 2025]
    year_labels = ["1985 - 1989", "1990 - 1999", "2000 - 2019", "2020 - 2024"]

    year_groups = pd.cut(
        df_batting["yearid"], bins=year_bins, labels=year_labels, right=False
    )
    year_counts = year_groups.value_counts().sort_index()

    print("\nYearly Entry Counts:")
    print(year_counts.to_string())
    #input("\nPress Enter to continue...")  # Pause before exiting so the viewer can read the output


def salary_analysis(processed_dir):
    print("\n--- PART 3: SALARY DATA ---")

    salary_path = os.path.join(processed_dir, "salary_adjusted.csv")
    df_salary = pd.read_csv(salary_path)
    salaries = df_salary["salary_2026"]

    mean_salary = salaries.mean()
    print(f"Mean Salary: ${mean_salary:,.2f}\n")

    q25 = salaries.quantile(0.25)
    q75 = salaries.quantile(0.75)

    print(f"25th Percentile Cutoff: ${q25:,.2f}")
    print(f"75th Percentile Cutoff: ${q75:,.2f}\n")

    salary_bins = [float("-inf"), q25, q75, float("inf")]
    salary_labels = ["Bottom 25%", "Between 25% and 75%", "Above 75%"]

    range_counts_sal = (
        pd.cut(salaries, bins=salary_bins, labels=salary_labels, include_lowest=True)
        .value_counts()
        .reindex(salary_labels)
    )

    print("Salary Range Counts:")
    print(range_counts_sal.to_string())

    earliest_year_s = df_salary["yearid"].min()
    most_recent_year_s = df_salary["yearid"].max()
    print(f"\nData Range: {earliest_year_s} to {most_recent_year_s}")

    year_bins_s = [1980, 1990, 2000, 2020, 2025]
    year_labels_s = ["1980 - 1989", "1990 - 1999", "2000 - 2019", "2020 - 2024"]

    year_groups_s = pd.cut(
        df_salary["yearid"], bins=year_bins_s, labels=year_labels_s, right=False
    )
    year_counts_s = year_groups_s.value_counts().sort_index()

    print("\nYearly Entry Counts:")
    print(year_counts_s.to_string())
    #input("\nPress Enter to continue...")  # Pause before exiting so the viewer can read the output


## New Function: Player Longevity Analysis
def longevity_analysis(processed_dir):
    print("\n--- PART 4: PLAYER LONGEVITY (SALARY DATA) ---")

    salary_path = os.path.join(processed_dir, "salary_adjusted.csv")
    df_salary = pd.read_csv(salary_path)

    required_cols = {"playerid", "yearid"}
    if not required_cols.issubset(df_salary.columns):
        print("Error: 'playerid' or 'yearid' column missing in salary_adjusted.csv.")
        return

    player_years = (
        df_salary.dropna(subset=["playerid", "yearid"])
        .groupby("playerid")["yearid"]
        .agg(min_year="min", max_year="max", seasons_listed="nunique")
    )

    player_years["longevity_years"] = (
        player_years["max_year"] - player_years["min_year"] + 1
    )

    bins = [float("-inf"), 1, 5, 10, float("inf")]
    labels = [
        "0 - 1 year",
        "1 - 5 years",
        "5 - 10 years",
        "Greater than 10 years",
    ]

    longevity_groups = (
        pd.cut(player_years["longevity_years"], bins=bins, labels=labels)
        .value_counts()
        .reindex(labels)
    )

    print("Player Longevity Counts:")
    print(longevity_groups.to_string())
    print(f"\nTotal unique players analyzed: {len(player_years):,}")
    input("\nPress Enter to continue...")  # Pause before exiting so the viewer can read the output


if __name__ == "__main__":
    processed_dir = get_processed_dir()
    if verify_files(processed_dir):
        grouping_data(processed_dir)
        batting_data(processed_dir)
        salary_analysis(processed_dir)
        longevity_analysis(processed_dir)
    else:
        print("Script execution halted due to missing data.")
