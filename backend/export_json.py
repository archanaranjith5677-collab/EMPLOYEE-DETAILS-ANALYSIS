"""JSON export utilities for the employee dashboard."""

import json
from pathlib import Path
from typing import Any

import pandas as pd


def convert_for_json(value: Any) -> Any:
    """Convert pandas and NumPy scalar values to standard JSON types."""
    if hasattr(value, "item"):
        return value.item()
    return value


def export_dashboard_json(
    data: dict,
    output_path: str | Path,
) -> Path:
    """Serialize dashboard data to a UTF-8 JSON file."""
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as output:
        json.dump(data, output, indent=2, ensure_ascii=False, default=convert_for_json)
    return path.resolve()
