"""Preprocessing and data-quality operations for employee records."""

from pathlib import Path
from typing import Final

import pandas as pd

from data_loader import EXPECTED_COLUMNS


NUMERIC_COLUMNS: Final[tuple[str, ...]] = (
    "JoiningYear",
    "PaymentTier",
    "Age",
    "ExperienceInCurrentDomain",
    "LeaveOrNot",
)
TEXT_COLUMNS: Final[tuple[str, ...]] = (
    "Education",
    "City",
    "Gender",
    "EverBenched",
)
ALLOWED_VALUES: Final[dict[str, set[str]]] = {
    "Education": {"Bachelors", "Masters", "PHD"},
    "City": {"Bangalore", "Pune", "New Delhi"},
    "Gender": {"Male", "Female"},
    "EverBenched": {"Yes", "No"},
}


def profile_employee_data(frame: pd.DataFrame) -> dict:
    """Return shape, dtypes, null counts, duplicate count, and category values."""
    return {
        "shape": list(frame.shape),
        "dtypes": {column: str(dtype) for column, dtype in frame.dtypes.items()},
        "null_counts": frame.isna().sum().to_dict(),
        "duplicate_rows": int(frame.duplicated().sum()),
        "category_values": {
            column: sorted(frame[column].dropna().astype(str).unique().tolist())
            for column in TEXT_COLUMNS
        },
    }


def _detect_iqr_outliers(frame: pd.DataFrame) -> dict[str, dict]:
    """Detect IQR outliers for numeric columns while retaining source records."""
    outliers = {}
    for column in ("Age", "ExperienceInCurrentDomain", "JoiningYear"):
        values = frame[column].dropna()
        q1 = float(values.quantile(0.25))
        q3 = float(values.quantile(0.75))
        iqr = q3 - q1
        lower = q1 - 1.5 * iqr
        upper = q3 + 1.5 * iqr
        mask = (frame[column] < lower) | (frame[column] > upper)
        outliers[column] = {
            "q1": q1,
            "q3": q3,
            "iqr": iqr,
            "lower_bound": lower,
            "upper_bound": upper,
            "outlier_count": int(mask.sum()),
        }
    return outliers


def _age_group(age: int) -> str:
    """Assign an employee age to the configured dashboard age band."""
    if age < 25:
        return "Under 25"
    if age < 30:
        return "25-29"
    if age < 35:
        return "30-34"
    if age < 40:
        return "35-39"
    return "40+"


def _experience_band(years: int) -> str:
    """Assign current-domain experience to a configured experience band."""
    if years <= 2:
        return "0-2"
    if years <= 5:
        return "3-5"
    if years <= 8:
        return "6-8"
    return "9+"


def preprocess_employee_data(
    frame: pd.DataFrame,
    drop_duplicates: bool = True,
    current_year: int = 2026,
) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    """
    Clean, validate, feature-engineer, and one-hot encode employee records.

    Args:
        frame: Raw employee records.
        drop_duplicates: Whether exact duplicate rows should be removed.
        current_year: Reference year used for tenure calculation.

    Returns:
        A tuple of cleaned analysis data, one-hot encoded data, and quality report.

    Raises:
        ValueError: If required columns or allowed ranges/values are invalid.
    """
    missing = [column for column in EXPECTED_COLUMNS if column not in frame.columns]
    if missing:
        raise ValueError(f"Missing required columns: {', '.join(missing)}")

    before_profile = profile_employee_data(frame)
    clean = frame.loc[:, EXPECTED_COLUMNS].copy()

    for column in TEXT_COLUMNS:
        clean[column] = clean[column].astype("string").str.strip()

    for column in NUMERIC_COLUMNS:
        clean[column] = pd.to_numeric(clean[column], errors="raise")

    duplicate_count = int(clean.duplicated().sum())
    if drop_duplicates:
        clean = clean.drop_duplicates().reset_index(drop=True)
    else:
        clean = clean.reset_index(drop=True)

    invalid_categories = {}
    for column, allowed in ALLOWED_VALUES.items():
        invalid = sorted(set(clean[column].dropna()) - allowed)
        if invalid:
            invalid_categories[column] = invalid
    if invalid_categories:
        raise ValueError(f"Invalid category values: {invalid_categories}")

    if clean.isna().sum().sum() > 0:
        raise ValueError("Null values remain after preprocessing")

    integer_columns = NUMERIC_COLUMNS
    for column in integer_columns:
        clean[column] = clean[column].astype("int64")

    if not clean["Age"].between(18, 80).all():
        raise ValueError("Age must be between 18 and 80")
    if not clean["JoiningYear"].between(1980, current_year).all():
        raise ValueError(f"JoiningYear must be between 1980 and {current_year}")
    if not clean["PaymentTier"].isin([1, 2, 3]).all():
        raise ValueError("PaymentTier must contain only 1, 2 or 3")
    if not clean["ExperienceInCurrentDomain"].between(0, 60).all():
        raise ValueError("ExperienceInCurrentDomain must be between 0 and 60")
    if not clean["LeaveOrNot"].isin([0, 1]).all():
        raise ValueError("LeaveOrNot must contain only 0 or 1")

    clean["tenure_years"] = current_year - clean["JoiningYear"]
    clean["AgeGroup"] = clean["Age"].apply(_age_group)
    clean["ExperienceBand"] = clean["ExperienceInCurrentDomain"].apply(
        _experience_band
    )

    encoded = pd.get_dummies(
        clean,
        columns=[*TEXT_COLUMNS, "AgeGroup", "ExperienceBand"],
        dtype=int,
    )

    report = {
        "before": before_profile,
        "initial_rows": len(frame),
        "final_rows": len(clean),
        "duplicate_rows_found": duplicate_count,
        "duplicate_rows_removed": duplicate_count if drop_duplicates else 0,
        "null_counts_after": clean.isna().sum().to_dict(),
        "outliers": _detect_iqr_outliers(clean),
        "drop_duplicates": drop_duplicates,
        "reference_year": current_year,
        "encoded_shape": list(encoded.shape),
    }
    return clean, encoded, report


def save_clean_data(frame: pd.DataFrame, output_path: str | Path) -> Path:
    """Save processed employee records to CSV and return the resolved path."""
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    frame.to_csv(path, index=False)
    return path.resolve()


def print_quality_summary(report: dict, dataset_name: str = "Employee") -> None:
    """Print a concise before-and-after data-quality summary."""
    before = report["before"]
    print(f"\n{dataset_name} data quality summary")
    print(f"Rows: {report['initial_rows']} -> {report['final_rows']}")
    print(f"Duplicates found: {report['duplicate_rows_found']}")
    print(f"Duplicates removed: {report['duplicate_rows_removed']}")
    print(f"Null values before: {sum(before['null_counts'].values())}")
    print(f"Null values after: {sum(report['null_counts_after'].values())}")
    print(
        "IQR outliers retained: "
        + ", ".join(
            f"{column}={details['outlier_count']}"
            for column, details in report["outliers"].items()
        )
    )
