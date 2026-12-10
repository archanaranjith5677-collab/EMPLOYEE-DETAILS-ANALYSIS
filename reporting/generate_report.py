"""Generate employee attrition charts and a data-backed insights report."""

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = PROJECT_ROOT / "data/processed/employee_clean.csv"
CHART_DIR = PROJECT_ROOT / "reporting/charts"
REPORT_PATH = PROJECT_ROOT / "reporting/insights_report.md"
TARGET = "LeaveOrNot"


def _attrition_by(frame: pd.DataFrame, column: str) -> pd.DataFrame:
    """Aggregate group size and attrition rate as a percentage."""
    grouped = frame.groupby(column, observed=True)[TARGET].agg(
        employees="size",
        left="sum",
        attrition_rate="mean",
    )
    grouped["attrition_rate"] *= 100
    return grouped.reset_index()


def _save_attrition_chart(frame: pd.DataFrame) -> None:
    """Save attrition rates across the main categorical dimensions."""
    columns = ["Education", "City", "Gender", "PaymentTier", "EverBenched"]
    labels = {
        "Education": "Education",
        "City": "City",
        "Gender": "Gender",
        "PaymentTier": "Payment tier",
        "EverBenched": "Ever benched",
    }

    fig, axes = plt.subplots(2, 3, figsize=(15, 9))
    for axis, column in zip(axes.flat, columns):
        stats = _attrition_by(frame, column)
        sns.barplot(
            data=stats,
            x=column,
            y="attrition_rate",
            color="#3977c3",
            ax=axis,
        )
        axis.set_title(f"Attrition by {labels[column]}")
        axis.set_xlabel(labels[column])
        axis.set_ylabel("Attrition rate (%)")
        axis.tick_params(axis="x", rotation=20)
        axis.set_ylim(0, max(100, stats["attrition_rate"].max() + 10))
    axes.flat[-1].axis("off")
    fig.suptitle("Employee Attrition by Category", fontsize=16)
    fig.tight_layout()
    fig.savefig(CHART_DIR / "attrition_by_category.png", dpi=160, bbox_inches="tight")
    plt.close(fig)


def _save_joining_year_chart(frame: pd.DataFrame) -> None:
    """Save yearly employee counts and attrition rates."""
    stats = _attrition_by(frame, "JoiningYear").sort_values("JoiningYear")
    fig, axis = plt.subplots(figsize=(10, 5))
    sns.lineplot(
        data=stats,
        x="JoiningYear",
        y="attrition_rate",
        marker="o",
        color="#c2413b",
        ax=axis,
    )
    axis.set(title="Attrition Rate by Joining Year", ylabel="Attrition rate (%)")
    axis.set_xlabel("Joining year")
    axis.set_ylim(0, 100)
    fig.tight_layout()
    fig.savefig(CHART_DIR / "joining_year_attrition.png", dpi=160, bbox_inches="tight")
    plt.close(fig)


def _save_age_distribution(frame: pd.DataFrame) -> None:
    """Save an age histogram split by whether employees left."""
    fig, axis = plt.subplots(figsize=(10, 5))
    sns.histplot(
        data=frame,
        x="Age",
        hue=TARGET,
        binwidth=3,
        multiple="dodge",
        palette={0: "#3977c3", 1: "#dc6b4a"},
        ax=axis,
    )
    axis.set(title="Employee Age Distribution by Attrition", ylabel="Employees")
    axis.set_xlabel("Age (years)")
    fig.tight_layout()
    fig.savefig(CHART_DIR / "age_distribution.png", dpi=160, bbox_inches="tight")
    plt.close(fig)


def _save_experience_chart(frame: pd.DataFrame) -> None:
    """Save attrition rate by current-domain experience band."""
    stats = _attrition_by(frame, "ExperienceBand")
    order = ["0-2", "3-5", "6-8", "9+"]
    fig, axis = plt.subplots(figsize=(8, 5))
    sns.barplot(
        data=stats,
        x="ExperienceBand",
        y="attrition_rate",
        order=order,
        color="#4d9b78",
        ax=axis,
    )
    axis.set(title="Attrition by Current-Domain Experience", xlabel="Experience band")
    axis.set_ylabel("Attrition rate (%)")
    axis.set_ylim(0, 100)
    fig.tight_layout()
    fig.savefig(CHART_DIR / "experience_attrition.png", dpi=160, bbox_inches="tight")
    plt.close(fig)


def _rate_summary(frame: pd.DataFrame, column: str) -> pd.DataFrame:
    """Return attrition rates with group sizes and stable descending order."""
    return _attrition_by(frame, column).sort_values(
        ["attrition_rate", "employees"],
        ascending=[False, False],
    )


def _format_group_value(value: object) -> str:
    """Render integral numeric group values without a decimal suffix."""
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    return str(value)


def _write_report(frame: pd.DataFrame) -> None:
    """Write an executive summary and findings calculated from the clean data."""
    total = len(frame)
    left = int(frame[TARGET].sum())
    attrition_rate = left / total * 100
    average_age = frame["Age"].mean()
    average_tenure = frame["tenure_years"].mean()
    bench_rate = (frame["EverBenched"] == "Yes").mean() * 100

    group_summaries = [
        ("Education", "education"),
        ("City", "city"),
        ("Gender", "gender"),
        ("PaymentTier", "payment tier"),
        ("EverBenched", "bench status"),
        ("JoiningYear", "joining-year cohort"),
        ("AgeGroup", "age group"),
        ("ExperienceBand", "experience band"),
    ]
    findings = []
    for column, label in group_summaries:
        group = _rate_summary(frame, column).iloc[0]
        findings.append(
            f"- The highest observed attrition among {label} categories was "
            f"**{_format_group_value(group[column])}** at **{group['attrition_rate']:.2f}%** "
            f"({int(group['left'])} of {int(group['employees'])} employees)."
        )

    year_rates = _attrition_by(frame, "JoiningYear").sort_values("JoiningYear")
    strongest_year = year_rates.loc[year_rates["attrition_rate"].idxmax()]
    tier_table = _attrition_by(frame, "PaymentTier").sort_values("PaymentTier")
    tier_rows = "\n".join(
        f"| {int(row.PaymentTier)} | {int(row.employees)} | {int(row.left)} | "
        f"{row.attrition_rate:.2f}% |"
        for row in tier_table.itertuples(index=False)
    )

    report = f"""# Employee Attrition Insights Report

## Executive Summary

After dropping exact duplicate records, the analysis covers **{total:,} distinct records**. There are **{left:,} records marked as having left**, for an observed attrition rate of **{attrition_rate:.2f}%**. Average age is **{average_age:.2f} years**, average tenure at the 2026 reference year is **{average_tenure:.2f} years**, and **{bench_rate:.2f}%** of records are marked as ever benched.

These are descriptive associations from the supplied data; they do not establish that any attribute caused an employee to leave.

## Key Findings

{chr(10).join(findings)}

- The joining-year cohort with the highest measured attrition was **{_format_group_value(strongest_year['JoiningYear'])}** at **{strongest_year['attrition_rate']:.2f}%** ({int(strongest_year['left'])} of {int(strongest_year['employees'])} records).
- The full dataset has **4,653 source rows**. **1,889 exact duplicate rows** were removed under the approved policy, leaving **2,764 records** for these statistics.
- Payment-tier breakdown:

| Payment tier | Employees | Left | Attrition rate |
|---:|---:|---:|---:|
{tier_rows}

## Charts

![Attrition by category](charts/attrition_by_category.png)

![Attrition by joining year](charts/joining_year_attrition.png)

![Age distribution](charts/age_distribution.png)

![Attrition by experience band](charts/experience_attrition.png)

## Business Recommendations

1. Review high-attrition groups shown in the charts with HR and local managers; validate causes through exit interviews and employee feedback before selecting interventions.
2. Compare assignment availability and support for employees who have been benched. Pilot timely project matching and manager check-ins, then measure attrition in comparable cohorts.
3. Use joining-year patterns to examine onboarding, role expectations, and cohort-specific workplace changes; avoid treating small cohort rates as conclusive.
4. Review retention and career-development options across payment tiers, education, and experience groups while checking for role, location, and tenure differences.
5. Track the same KPI definitions over time and evaluate retention initiatives against a baseline rather than relying on cross-sectional comparisons alone.

## Limitations

- Results are based on the deduplicated data. The 1,889 removed rows were exact matches across all nine source fields; without an employee identifier, it cannot be determined whether each duplicate is a repeated record or a distinct employee with identical attributes.
- The source contains no employee identifier, exit date, salary amount, job role, manager, or exit reason; root causes and employee-level histories cannot be established.
- Group attrition rates may be unstable for small cohorts. Group sizes are included in charts and supporting summaries for context.
- Correlation and group comparisons are descriptive and do not demonstrate causality.
- Tenure uses a fixed reference year of 2026, and the reported groups reflect the supplied extract rather than a live workforce view.
- IQR outliers were reported but retained; data-validity rules were applied separately.
"""
    REPORT_PATH.write_text(report, encoding="utf-8")


def generate_report() -> None:
    """Generate all report charts and the executive insights Markdown file."""
    if not DATA_PATH.is_file():
        raise FileNotFoundError(
            f"Cleaned employee data not found: {DATA_PATH}. Run backend/main.py first."
        )
    frame = pd.read_csv(DATA_PATH)
    if frame.empty:
        raise ValueError(f"Cleaned employee data is empty: {DATA_PATH}")
    CHART_DIR.mkdir(parents=True, exist_ok=True)
    sns.set_theme(style="whitegrid", palette="deep")

    _save_attrition_chart(frame)
    _save_joining_year_chart(frame)
    _save_age_distribution(frame)
    _save_experience_chart(frame)
    _write_report(frame)
    print(f"Charts saved to {CHART_DIR}")
    print(f"Insights report saved to {REPORT_PATH}")


if __name__ == "__main__":
    generate_report()
