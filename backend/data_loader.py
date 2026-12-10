"""CSV loading and schema validation for the employee dataset."""

from pathlib import Path
from typing import Final

import pandas as pd


EXPECTED_COLUMNS: Final[tuple[str, ...]] = (
    "Education",
    "JoiningYear",
    "City",
    "PaymentTier",
    "Age",
    "Gender",
    "EverBenched",
    "ExperienceInCurrentDomain",
    "LeaveOrNot",
)


def load_employee_csv(file_path: str | Path) -> pd.DataFrame:
    """
    Load an employee CSV and validate that it has the required columns.

    Args:
        file_path: Path to a raw or sample employee CSV.

    Returns:
        A pandas DataFrame containing the source records.

    Raises:
        FileNotFoundError: If the CSV does not exist.
        ValueError: If required columns are missing or unexpected.
    """
    path = Path(file_path)
    if not path.is_file():
        raise FileNotFoundError(f"Employee CSV not found: {path}")

    frame = pd.read_csv(path)
    missing = [column for column in EXPECTED_COLUMNS if column not in frame.columns]
    unexpected = [column for column in frame.columns if column not in EXPECTED_COLUMNS]

    if missing:
        raise ValueError(f"Missing required columns: {', '.join(missing)}")
    if unexpected:
        raise ValueError(f"Unexpected columns: {', '.join(unexpected)}")

    return frame.loc[:, EXPECTED_COLUMNS].copy()
