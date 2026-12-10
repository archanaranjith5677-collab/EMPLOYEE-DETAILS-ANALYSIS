# Data Connectivity

## File Handoffs

| Stage | Source | Operation | Output |
|---|---|---|---|
| Full source | `data/raw/Employee.csv` | `load_employee_csv()` reads and validates the nine expected columns. | Raw pandas DataFrame (4,653 x 9). |
| Sample source | `data/sample/sample_employee_10.csv` | Same loader; used when `run_pipeline(use_full_data=False)`. | Sample pandas DataFrame (10 x 9). |
| Preprocessing | In-memory DataFrame | `preprocess_employee_data()` profiles, standardizes text, validates, removes exact duplicates, adds features, and builds an encoded copy. | Human-readable clean DataFrame, one-hot-encoded analysis DataFrame, and quality report. |
| Processed full data | Clean DataFrame | `save_clean_data()` | `data/processed/employee_clean.csv` |
| Processed sample | Clean DataFrame | `save_clean_data()` | `data/processed/employee_clean_sample.csv` |
| Analysis | Clean DataFrame | `analyze_employee_data()` calculates KPI values and dashboard groupings. | Python dictionary with aggregates and employee table records. |
| Dashboard data | Analysis dictionary plus preprocessing metadata | `export_dashboard_json()` | `frontend/data/dashboard_data.json` |
| Dashboard UI | JSON fetched by `frontend/js/dashboard.js` | HTML, JavaScript, and Chart.js render cards, filters, charts, and table. | Browser dashboard at `frontend/index.html`. |

## Formats and Paths

- **Input/output tabular files:** UTF-8-compatible CSV handled by pandas.
- **Analysis data:** pandas DataFrames and Python dictionaries in memory.
- **Dashboard exchange format:** indented UTF-8 JSON.
- **Raw file:** `data/raw/Employee.csv` remains unchanged.
- **Sample file:** `data/sample/sample_employee_10.csv` contains the confirmed 10-row development sample.
- **Processed files:** `data/processed/employee_clean.csv` and `data/processed/employee_clean_sample.csv` contain the original columns plus `tenure_years`, `AgeGroup`, and `ExperienceBand`.
- **Encoded data:** generated as an in-memory one-hot-encoded copy for analysis; it is not currently saved as a separate file. The JSON includes its column count in `encoded_column_count`.
- **JSON consumer:** `frontend/js/dashboard.js` fetches `data/dashboard_data.json` relative to the frontend root.
- **Chart library:** Chart.js is loaded from a CDN by `frontend/index.html`; a browser connection is required to fetch the library.

## Run and Connectivity Notes

From `backend/`, run `python main.py` to process the full raw file and refresh both the processed full CSV and dashboard JSON. The `run_pipeline(use_full_data=False)` option processes the sample and writes the sample clean CSV; it also writes dashboard JSON, replacing the prior dashboard export.

Serve the `frontend/` directory over HTTP (for example, `python -m http.server 8080 --directory frontend`) and open the server root. Fetching the JSON from `file://` is not supported consistently by browsers, so use a local HTTP server.
