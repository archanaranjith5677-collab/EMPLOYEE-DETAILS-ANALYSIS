"""Descriptive and attrition analysis for cleaned employee records."""

import pandas as pd


def attrition_by_category(
    frame: pd.DataFrame,
    column: str,
) -> list[dict]:
    """Return employee counts and attrition rates grouped by a category."""
    grouped = (
        frame.groupby(column, observed=True)["LeaveOrNot"]
        .agg(["count", "sum", "mean"])
        .reset_index()
    )
    grouped.columns = [column, "employee_count", "left_count", "attrition_rate"]
    grouped["attrition_rate"] = (grouped["attrition_rate"] * 100).round(2)
    return grouped.to_dict(orient="records")


def calculate_kpis(frame: pd.DataFrame) -> dict:
    """Calculate the primary employee analytics KPIs."""
    total = len(frame)
    left = int(frame["LeaveOrNot"].sum())
    tier_counts = frame["PaymentTier"].value_counts().sort_index()
    return {
        "total_employees": total,
        "left_employees": left,
        "stayed_employees": total - left,
        "attrition_rate": round(left / total * 100, 2) if total else 0.0,
        "average_age": round(float(frame["Age"].mean()), 2),
        "average_tenure": round(float(frame["tenure_years"].mean()), 2),
        "bench_rate": round(
            float((frame["EverBenched"] == "Yes").mean() * 100), 2
        ),
        "payment_tier_distribution": [
            {
                "PaymentTier": int(tier),
                "employee_count": int(count),
                "percentage": round(count / total * 100, 2),
            }
            for tier, count in tier_counts.items()
        ],
    }


def numeric_descriptive_statistics(frame: pd.DataFrame) -> dict:
    """Return summary statistics for numeric employee fields."""
    numeric = [
        "JoiningYear",
        "PaymentTier",
        "Age",
        "ExperienceInCurrentDomain",
        "tenure_years",
        "LeaveOrNot",
    ]
    summary = frame[numeric].describe().round(2)
    return summary.to_dict()


def correlation_analysis(frame: pd.DataFrame) -> dict:
    """Return numeric correlations, including attrition relationships."""
    numeric = frame[
        [
            "JoiningYear",
            "PaymentTier",
            "Age",
            "ExperienceInCurrentDomain",
            "tenure_years",
            "LeaveOrNot",
        ]
    ].copy()
    return numeric.corr().round(4).to_dict()


def age_histogram(frame: pd.DataFrame, bin_width: int = 5) -> list[dict]:
    """Group employee ages into histogram bins."""
    minimum = int(frame["Age"].min())
    maximum = int(frame["Age"].max())
    start = (minimum // bin_width) * bin_width
    stops = list(range(start, maximum + bin_width, bin_width))
    if stops[-1] <= maximum:
        stops.append(stops[-1] + bin_width)

    series = pd.cut(
        frame["Age"],
        bins=stops,
        right=False,
        include_lowest=True,
    )
    counts = series.value_counts(sort=False)
    return [
        {
            "bin": f"{int(interval.left)}-{int(interval.right - 1)}",
            "employee_count": int(count),
        }
        for interval, count in counts.items()
    ]


def bench_comparison(frame: pd.DataFrame) -> list[dict]:
    """Compare attrition rates for benched and never-benched employees."""
    return attrition_by_category(frame, "EverBenched")


def analyze_employee_data(frame: pd.DataFrame) -> dict:
    """Build all aggregate structures consumed by the dashboard."""
    return {
        "kpis": calculate_kpis(frame),
        "attrition_by": {
            "education": attrition_by_category(frame, "Education"),
            "city": attrition_by_category(frame, "City"),
            "gender": attrition_by_category(frame, "Gender"),
            "payment_tier": attrition_by_category(frame, "PaymentTier"),
            "ever_benched": bench_comparison(frame),
            "joining_year": attrition_by_category(frame, "JoiningYear"),
            "age_group": attrition_by_category(frame, "AgeGroup"),
            "experience_band": attrition_by_category(frame, "ExperienceBand"),
        },
        "joining_year_trend": attrition_by_category(frame, "JoiningYear"),
        "gender_bench_split": {
            "gender": frame["Gender"].value_counts().sort_index().to_dict(),
            "ever_benched": frame["EverBenched"].value_counts().sort_index().to_dict(),
        },
        "age_histogram": age_histogram(frame),
        "descriptive_statistics": numeric_descriptive_statistics(frame),
        "correlations": correlation_analysis(frame),
        "data_table": frame.to_dict(orient="records"),
        "filters": {
            "city": sorted(frame["City"].unique().tolist()),
            "gender": sorted(frame["Gender"].unique().tolist()),
            "education": sorted(frame["Education"].unique().tolist()),
            "payment_tier": sorted(int(value) for value in frame["PaymentTier"].unique()),
        },
    }
