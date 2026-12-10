"""Run the employee preprocessing and dashboard export pipeline."""

from pathlib import Path

from analysis import analyze_employee_data
from data_loader import load_employee_csv
from data_preprocessing import (
    preprocess_employee_data,
    print_quality_summary,
    save_clean_data,
)
from export_json import export_dashboard_json


def run_pipeline(use_full_data: bool = True) -> dict:
    """Run the sample or full pipeline and export dashboard JSON."""
    project_root = Path(__file__).resolve().parent.parent
    source = (
        project_root / "data/raw/Employee.csv"
        if use_full_data
        else project_root / "data/sample/sample_employee_10.csv"
    )
    cleaned_path = (
        project_root / "data/processed/employee_clean.csv"
        if use_full_data
        else project_root / "data/processed/employee_clean_sample.csv"
    )
    json_path = project_root / "frontend/data/dashboard_data.json"

    raw = load_employee_csv(source)
    clean, encoded, report = preprocess_employee_data(raw, True, 2026)
    save_clean_data(clean, cleaned_path)
    print_quality_summary(report, "Full" if use_full_data else "Sample")

    dashboard = analyze_employee_data(clean)
    dashboard["preprocessing"] = report
    dashboard["encoded_column_count"] = len(encoded.columns)
    export_dashboard_json(dashboard, json_path)

    return {
        "cleaned_path": str(cleaned_path),
        "dashboard_path": str(json_path),
        "final_rows": len(clean),
    }


if __name__ == "__main__":
    print(run_pipeline(use_full_data=True))
