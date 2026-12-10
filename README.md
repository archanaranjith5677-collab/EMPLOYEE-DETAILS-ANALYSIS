# Employee Details Analysis

A pandas-based employee attrition analysis project with a static HTML, CSS, and JavaScript dashboard.

## Project Status

All eight project milestones are implemented. The full pipeline was last run on the supplied 4,653-row source dataset.

## Folder Structure

```text
employee-details-analysis/
|-- data/
|   |-- raw/Employee.csv
|   |-- sample/sample_employee_10.csv
|   |-- processed/employee_clean.csv
|   |-- processed/employee_clean_sample.csv
|-- business/
|   |-- business_requirements.md
|   |-- business_problems.md
|-- backend/
|   |-- data_loader.py
|   |-- data_preprocessing.py
|   |-- analysis.py
|   |-- export_json.py
|   |-- main.py
|   |-- requirements.txt
|-- frontend/
|   |-- index.html
|   |-- css/style.css
|   |-- js/dashboard.js
|   |-- data/dashboard_data.json
|-- documentation/
|   |-- function_level_documentation.md
|   |-- data_connectivity.md
|   |-- data_flow.md
|-- reporting/
|   |-- generate_report.py
|   |-- charts/
|   |-- insights_report.md
|-- README.md
```

## Requirements

- Python 3.10 or later
- pandas, Matplotlib, and Seaborn (listed in `backend/requirements.txt`)
- A modern browser
- Internet access for the Chart.js CDN used by the dashboard charts

## Setup

From the project root, create and activate a virtual environment, then install the backend dependencies:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r backend\requirements.txt
```

Keep the source files in these locations:

- Full dataset: `data/raw/Employee.csv`
- Confirmed 10-row development sample: `data/sample/sample_employee_10.csv`

Employee CSV files and the row-level dashboard JSON are intentionally excluded from version control because they contain employee-level information. Obtain the data through an approved private channel and run the pipeline locally to generate those files.

## Run the Full Pipeline

Run the backend pipeline from the project root:

```powershell
python backend\main.py
```

This loads and validates the raw CSV, removes exact duplicate records, creates the engineered fields, writes `data/processed/employee_clean.csv`, and exports full dashboard data to `frontend/data/dashboard_data.json`.

The approved duplicate policy removes exact duplicates. The supplied full dataset has 4,653 rows and 1,889 exact duplicate rows, leaving 2,764 records. Outliers are reported but retained. Tenure uses 2026 as the reference year.

### Run the Sample Pipeline

From the project root, run:

```powershell
python -c "import sys; sys.path.insert(0, 'backend'); from main import run_pipeline; print(run_pipeline(use_full_data=False))"
```

This writes `data/processed/employee_clean_sample.csv` and replaces the dashboard JSON with sample results. Rerun the full pipeline to restore the full-data dashboard.

## Generate the Report

After running the full pipeline:

```powershell
python reporting\generate_report.py
```

This regenerates the PNG charts in `reporting/charts/` and `reporting/insights_report.md` from the cleaned full dataset.

## View the Dashboard

From the project root, start a local static server:

```powershell
python -m http.server 8080 --directory frontend
```

Open [http://127.0.0.1:8080/](http://127.0.0.1:8080/) in a browser. Use `Ctrl+C` in the terminal to stop the server. Serve via HTTP because the frontend fetches its JSON data file.

## Outputs

- Cleaned full dataset: `data/processed/employee_clean.csv`
- Cleaned sample dataset: `data/processed/employee_clean_sample.csv`
- Dashboard JSON: `frontend/data/dashboard_data.json`
- Charts and executive findings: `reporting/charts/` and `reporting/insights_report.md`

## Analysis Notes

Metrics are descriptive and do not establish causal relationships. No employee identifier is supplied, so identical source rows cannot be conclusively classified as duplicate ingestion versus separate employees with identical attributes. Review `documentation/` for function references, data connections, and the Mermaid flow diagram.
