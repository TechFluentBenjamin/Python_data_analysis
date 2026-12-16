# Script to create charts from processed csv files


from pathlib import Path
import sys
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
import numpy as np
import pandas as pd
from scipy.stats import chisquare, linregress
import seaborn as sns

INPUT_DIR = Path("data/processed")
OUTPUT_DIR = Path("output")


def validate_input_files(
    batting_path: Path = INPUT_DIR / "batting_clean.csv",
    people_path: Path = INPUT_DIR / "people_clean.csv",
    salary_path: Path = INPUT_DIR / "salary_adjusted.csv",
) -> None:
    required_files = [
        ("batting_clean.csv", Path(batting_path)),
        ("people_clean.csv", Path(people_path)),
        ("salary_adjusted.csv", Path(salary_path)),
    ]

    missing = [
        f"{name} ({path})" for name, path in required_files if not path.is_file()
    ]
    if missing:
        missing_list = ", ".join(missing)
        print(
            f"Error: Missing required input file(s): {missing_list}. "
            "Please ensure the file(s) are present in the input directory.",
            file=sys.stderr,
        )
        sys.exit(1)


def load_data(
    batting_path: Path = INPUT_DIR / "batting_clean.csv",
    people_path: Path = INPUT_DIR / "people_clean.csv",
    salary_path: Path = INPUT_DIR / "salary_adjusted.csv",
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    batting = pd.read_csv(batting_path)
    people = pd.read_csv(people_path)
    salary = pd.read_csv(salary_path)
    return batting, people, salary


def ensure_output_dir(output_dir: Path = OUTPUT_DIR) -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)
    return output_dir


def plot_rbi_vs_salary(
    batting: pd.DataFrame,
    salary: pd.DataFrame,
    output_path: Path = OUTPUT_DIR / "chart1.png",
) -> None:
    batting_2024 = batting[batting["yearid"] == 2024][["playerid", "rbi"]]
    salary_2026 = salary[["playerid", "salary_2026"]]

    plot_df = pd.merge(batting_2024, salary_2026, on="playerid", how="inner").dropna(
        subset=["rbi", "salary_2026"]
    )

    res = linregress(plot_df["rbi"], plot_df["salary_2026"])
    r_squared = res.rvalue**2
    p_value = res.pvalue

    x_line = np.linspace(plot_df["rbi"].min(), plot_df["rbi"].max(), 100)
    y_line = res.intercept + res.slope * x_line

    p_text = "p < 0.001" if p_value < 0.001 else f"p = {p_value:.4f}"
    stats_label = f"R² = {r_squared:.3f}\n{p_text}"

    fig, ax = plt.subplots(figsize=(8, 5))

    ax.scatter(
        plot_df["rbi"],
        plot_df["salary_2026"],
        alpha=0.65,
        edgecolors="none",
        color="#0000FF",
        label="Players",
    )
    ax.plot(
        x_line,
        y_line,
        color="#FF0000",
        linewidth=2,
        label="Linear trend",
    )

    ax.text(
        0.96,
        0.94,
        stats_label,
        transform=ax.transAxes,
        va="top",
        ha="right",
        fontsize=10,
        bbox=dict(
            boxstyle="round,pad=0.4",
            facecolor="#FFFFFF",
            edgecolor="#808080",
            alpha=0.9,
        ),
    )

    ax.set_title(
        "2024 RBIs vs. Salary",
        loc="center",
        fontsize=13,
        fontweight="bold",
        pad=12,
    )
    ax.set_xlabel("RBIs")
    ax.set_ylabel("Salary")

    ax.yaxis.set_major_formatter(FuncFormatter(lambda val, _: f"${val / 1e6:.0f}M"))
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(True, linestyle="--", alpha=0.35)
    ax.set_axisbelow(True)

    fig.tight_layout()
    plt.savefig(output_path, dpi=300)
    plt.show()
    plt.close(fig)


def plot_rbi_by_birthmonth(
    batting: pd.DataFrame,
    people: pd.DataFrame,
    output_path: Path = OUTPUT_DIR / "chart2.png",
) -> None:
    batting_people = pd.merge(
        batting[["playerid", "rbi"]],
        people[["playerid", "birthmonth"]],
        on="playerid",
        how="inner",
    ).dropna(subset=["rbi", "birthmonth"])

    batting_people["birthmonth"] = batting_people["birthmonth"].astype(int)

    month_rbis = (
        batting_people.groupby("birthmonth")["rbi"]
        .sum()
        .reindex(range(1, 13), fill_value=0)
    )

    observed = month_rbis.to_numpy()
    expected = np.full(12, observed.sum() / 12.0)
    chi2_stat, p_value = chisquare(f_obs=observed, f_exp=expected)

    p_text = "p < 0.001" if p_value < 0.001 else f"p = {p_value:.4f}"
    stats_label = f"χ² = {chi2_stat:,.1f}\n{p_text}"

    month_labels = [
        "Jan",
        "Feb",
        "Mar",
        "Apr",
        "May",
        "Jun",
        "Jul",
        "Aug",
        "Sep",
        "Oct",
        "Nov",
        "Dec",
    ]

    fig, ax = plt.subplots(figsize=(8.5, 5))
    ax.bar(month_labels, month_rbis.values, color="#0000FF", width=0.6)

    # Give headroom at the top so the annotation box never overlaps taller bars
    ax.set_ylim(0, month_rbis.max() * 1.18)

    ax.text(
        0.97,
        0.95,
        stats_label,
        transform=ax.transAxes,
        va="top",
        ha="right",
        fontsize=10,
        bbox=dict(
            boxstyle="round,pad=0.4",
            facecolor="#FFFFFF",
            edgecolor="#808080",
            alpha=0.9,
        ),
    )

    ax.set_title(
        "Total RBIs by All Retired Player's Birth Month",
        loc="left",
        fontsize=13,
        fontweight="bold",
        pad=12,
    )
    ax.set_xlabel("Birth Month")
    ax.set_ylabel("Total RBIs")

    ax.yaxis.set_major_formatter(FuncFormatter(lambda val, _: f"{int(val):,}"))
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", linestyle="--", alpha=0.35)
    ax.set_axisbelow(True)

    fig.tight_layout()
    plt.savefig(output_path, dpi=300)
    plt.show() 
    plt.close(fig)


def plot_yearly_average_salary(
    salary: pd.DataFrame,
    year_col: str = "yearid",
    output_path: Path = OUTPUT_DIR / "chart3.png",
) -> None:
    sal_filtered = salary[
        (salary[year_col] >= 1985) & (salary[year_col] <= 2024)
    ].dropna(subset=[year_col, "salary_2026"])

    sal_filtered = sal_filtered.copy()
    sal_filtered[year_col] = sal_filtered[year_col].astype(int)

    yearly_avg = (
        sal_filtered.groupby(year_col)["salary_2026"].mean().reindex(range(1984, 2025))
    )

    valid = yearly_avg.dropna()
    years = valid.index.to_numpy()
    values = valid.to_numpy()

    fig, ax = plt.subplots(figsize=(9, 5))

    # Main series
    ax.plot(
        years,
        values,
        color="#0000FF",
        linewidth=2.2,
        marker="o",
        markersize=4,
        label="Annual mean",
    )

    # Linear trend line
    res = linregress(years, values)
    ax.plot(
        years,
        res.intercept + res.slope * years,
        color="#FF0000",
        linestyle="--",
        linewidth=1.5,
        label="Linear trend",
    )

    # Highlight peak point
    peak_idx = int(np.argmax(values))
    peak_year, peak_val = int(years[peak_idx]), float(values[peak_idx])
    ax.scatter([peak_year], [peak_val], color="#FF0000", zorder=5, s=45)
    ax.annotate(
        f"Peak ({peak_year}): ${peak_val / 1e6:.1f}M",
        xy=(peak_year, peak_val),
        xytext=(0, 10),
        textcoords="offset points",
        ha="center",
        fontsize=8.5,
        fontweight="bold",
    )

    # Annotate start (1984) and end (2024) if present
    if 1984 in valid.index and 2024 in valid.index:
        v_start = float(valid.loc[1984])
        v_end = float(valid.loc[2024])
        n_periods = 2024 - 1984
        total_pct = ((v_end - v_start) / v_start) * 100
        cagr_pct = ((v_end / v_start) ** (1 / n_periods) - 1) * 100

        ax.annotate(
            f"${v_start / 1e6:.1f}M",
            xy=(1984, v_start),
            xytext=(0, 8),
            textcoords="offset points",
            ha="center",
            fontsize=8.5,
        )
        ax.annotate(
            f"${v_end / 1e6:.1f}M",
            xy=(2024, v_end),
            xytext=(0, 8),
            textcoords="offset points",
            ha="center",
            fontsize=8.5,
        )

        stats_text = f"1984–2024: +{total_pct:.0f}%\nReal CAGR: {cagr_pct:.1f}%"
        ax.text(
            0.03,
            0.94,
            stats_text,
            transform=ax.transAxes,
            va="top",
            ha="left",
            fontsize=9.5,
            bbox=dict(
                boxstyle="round,pad=0.4",
                facecolor="#FFFFFF",
                edgecolor="#808080",
                alpha=0.9,
            ),
        )

    ax.set_title(
        "Average Player Salary by Year from 1985 to 2024 (in 2026 USD)",
        loc="left",
        fontsize=13,
        fontweight="bold",
        pad=12,
    )
    ax.set_xlabel("Year")
    ax.set_ylabel("Average Salary (2026 Adjusted $)")

    ax.yaxis.set_major_formatter(FuncFormatter(lambda val, _: f"${val / 1e6:.1f}M"))
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(True, linestyle="--", alpha=0.35)
    ax.set_axisbelow(True)
    ax.legend(loc="lower right", frameon=True)

    fig.tight_layout()
    plt.savefig(output_path, dpi=300)
    plt.show()  
    plt.close(fig)


def plot_box_plot(
    salary: pd.DataFrame,
    year_col: str = "year_id",
    output_path: Path = OUTPUT_DIR / "chart4.png",
) -> None:
    df = salary.copy()
    df[year_col] = pd.to_numeric(df[year_col], errors="coerce")
    df["salary_2026"] = pd.to_numeric(df["salary_2026"], errors="coerce")
    df = df.dropna(subset=[year_col, "salary_2026"]).copy()

    decade_start = (df[year_col].astype(int) // 10) * 10
    df["decade"] = decade_start.astype(str) + "s"

    decade_order = sorted(df["decade"].unique(), key=lambda d: int(d[:-1]))

    fig, ax = plt.subplots(figsize=(10, 6))
    sns.boxplot(
        data=df,
        x="decade",
        y="salary_2026",
        order=decade_order,
        color="#0000FF",
        boxprops=dict(edgecolor="#000000", linewidth=1.2),
        whiskerprops=dict(color="#000000", linewidth=1.2),
        capprops=dict(color="#000000", linewidth=1.2),
        medianprops=dict(color="#FF0000", linewidth=2),
        flierprops=dict(
            marker="o",
            markerfacecolor="#0000FF",
            markeredgecolor="#0000FF",
            markersize=4,
            alpha=0.75,),
        ax=ax,
    )
    medians = df.groupby("decade")["salary_2026"].median().reindex(decade_order)

    for idx, med in enumerate(medians):
        ax.text(
            idx,
            med,
            f"${med / 1e5:,.1f}K",
            ha="center",
            va="bottom",
            fontsize=6.5,
            fontweight="normal",
            color="white"
        )

    ax.set_title("2026 Average Salary by Decade")
    ax.set_xlabel("Decade")
    ax.set_ylabel("Salary (in $100,000s)")
    ax.tick_params(axis="x", rotation=45)

    # Format tick labels as multiples of $100,000 (e.g., 500000 -> "$500K")
    ax.yaxis.set_major_formatter(FuncFormatter(lambda val, _: f"${val / 1e5:,.0f}K"))

    fig.tight_layout()
    plt.savefig(output_path, dpi=300)
    plt.show()
    plt.close(fig)


def main() -> None:
    validate_input_files()
    batting, people, salary = load_data()
    out_dir = ensure_output_dir()

    plot_rbi_vs_salary(batting, salary, output_path=out_dir / "chart1.png")
    plot_rbi_by_birthmonth(batting, people, output_path=out_dir / "chart2.png")
    plot_yearly_average_salary(
        salary, year_col="yearid", output_path=out_dir / "chart3.png"
    )
    plot_box_plot(salary, year_col="yearid", output_path=out_dir / "chart4.png")


if __name__ == "__main__":
    main()
