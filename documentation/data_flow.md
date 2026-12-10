# Data Flow

## Diagram

```mermaid
flowchart TD
    A[data/raw/Employee.csv] --> C[load_employee_csv]
    B[data/sample/sample_employee_10.csv] --> C
    C --> D[profile and validate]
    D --> E[drop exact duplicates]
    E --> F[standardize text and validate ranges]
    F --> G[engineer tenure, age group, experience band]
    G --> H[clean DataFrame]
    G --> I[one-hot encoded analysis copy]
    D --> J[quality report]
    H --> K[data/processed/employee_clean.csv or employee_clean_sample.csv]
    H --> L[analyze_employee_data]
    I --> M[encoded column count]
    J --> N[dashboard payload]
    L --> N
    M --> N
    N --> O[export_dashboard_json]
    O --> P[frontend/data/dashboard_data.json]
    P --> Q[frontend/js/dashboard.js]
    Q --> R[frontend/index.html and css/style.css]
    R --> S[Browser dashboard served over HTTP]
    T[Chart.js CDN] --> Q
```

## Step-by-Step Flow

1. Select the full raw dataset or the 10-row development sample.
2. `load_employee_csv()` reads the CSV, checks the required schema, and returns columns in a stable order.
3. `profile_employee_data()` captures the input shape, dtypes, null counts, duplicate count, and distinct text categories.
4. `preprocess_employee_data()` trims text, converts numeric columns, removes exact duplicate rows according to the agreed policy, and validates categories, nulls, ranges, and the target.
5. The preprocessor creates `tenure_years` using 2026 as the reference year and adds the configured age and experience groups. IQR outliers are recorded in the quality report and retained.
6. Preprocessing returns both the clean DataFrame and an in-memory one-hot-encoded copy. The clean DataFrame is written to the appropriate CSV under `data/processed/`.
7. `analyze_employee_data()` calculates KPIs, category-level attrition, age histogram, descriptive statistics, correlations, filters, and records for the dashboard table.
8. `main.run_pipeline()` combines analysis output with the quality report and encoded column count.
9. `export_dashboard_json()` writes the dashboard payload to `frontend/data/dashboard_data.json`.
10. When served over HTTP, the browser frontend fetches that JSON, computes the currently selected filter view, renders its charts and table, and updates KPI cards interactively. Chart.js is provided by its CDN.
