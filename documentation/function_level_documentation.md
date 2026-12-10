# Function-Level Documentation

This reference describes the Python pipeline functions and JavaScript functions currently implemented in the project.

## Backend: `backend/data_loader.py`

### `load_employee_csv(file_path)`

- **Purpose:** Read an employee CSV and validate that it contains exactly the expected nine columns.
- **Parameters:** `file_path` (`str | pathlib.Path`) — path to the raw or sample CSV.
- **Returns:** A copied pandas DataFrame with the expected columns in canonical order.
- **Errors:** `FileNotFoundError` for a missing file; `ValueError` for missing or unexpected columns; pandas CSV parsing errors are raised to the caller.
- **Example:** `frame = load_employee_csv("../data/sample/sample_employee_10.csv")`
- **File:** `backend/data_loader.py`

## Backend: `backend/data_preprocessing.py`

### `profile_employee_data(frame)`

- **Purpose:** Capture the input shape, data types, null counts, exact duplicate count, and observed text categories.
- **Parameters:** `frame` — input pandas DataFrame.
- **Returns:** A dictionary containing `shape`, `dtypes`, `null_counts`, `duplicate_rows`, and `category_values`.
- **Example:** `profile = profile_employee_data(frame)`
- **File:** `backend/data_preprocessing.py`

### `_detect_iqr_outliers(frame)`

- **Purpose:** Count IQR outliers for age, current-domain experience, and joining year; it does not remove or cap any records.
- **Parameters:** `frame` — DataFrame containing the numeric fields.
- **Returns:** Per-column quartiles, IQR bounds, and outlier counts.
- **Example:** `outliers = _detect_iqr_outliers(cleaned)`
- **File:** `backend/data_preprocessing.py`

### `_age_group(age)`

- **Purpose:** Assign an age to one of the configured groups: Under 25, 25-29, 30-34, 35-39, or 40+.
- **Parameters:** `age` (`int`) — employee age.
- **Returns:** The age-group label (`str`).
- **Example:** `_age_group(28)` returns `"25-29"`.
- **File:** `backend/data_preprocessing.py`

### `_experience_band(years)`

- **Purpose:** Assign current-domain experience to the 0-2, 3-5, 6-8, or 9+ band.
- **Parameters:** `years` (`int`) — years of current-domain experience.
- **Returns:** The experience-band label (`str`).
- **Example:** `_experience_band(4)` returns `"3-5"`.
- **File:** `backend/data_preprocessing.py`

### `preprocess_employee_data(frame, drop_duplicates=True, current_year=2026)`

- **Purpose:** Profile, standardize, validate, deduplicate, engineer features, one-hot encode, and summarize employee records.
- **Parameters:** `frame` — input employee DataFrame; `drop_duplicates` — whether exact duplicate rows are removed; `current_year` — reference year for tenure (default 2026).
- **Returns:** A tuple `(clean, encoded, report)`: cleaned human-readable DataFrame, one-hot-encoded analysis DataFrame, and quality-report dictionary.
- **Errors:** `ValueError` for missing required columns, invalid categories, remaining nulls, or invalid ranges/target values; conversion errors are raised by pandas.
- **Example:** `clean, encoded, report = preprocess_employee_data(frame, drop_duplicates=True, current_year=2026)`
- **File:** `backend/data_preprocessing.py`

### `save_clean_data(frame, output_path)`

- **Purpose:** Create the destination directory when needed and write cleaned rows as CSV without an index.
- **Parameters:** `frame` — cleaned DataFrame; `output_path` (`str | pathlib.Path`) — output CSV path.
- **Returns:** The resolved destination path (`pathlib.Path`).
- **Example:** `path = save_clean_data(clean, "../data/processed/employee_clean.csv")`
- **File:** `backend/data_preprocessing.py`

### `print_quality_summary(report, dataset_name="Employee")`

- **Purpose:** Print a compact before/after summary including rows, duplicates, nulls, and retained IQR outliers.
- **Parameters:** `report` — quality report from preprocessing; `dataset_name` — label shown in the console.
- **Returns:** `None`; writes to standard output.
- **Example:** `print_quality_summary(report, "Full")`
- **File:** `backend/data_preprocessing.py`

## Backend: `backend/analysis.py`

### `attrition_by_category(frame, column)`

- **Purpose:** Aggregate employee count, number left, and attrition percentage for each value of a column.
- **Parameters:** `frame` — cleaned DataFrame; `column` — grouping column.
- **Returns:** List of dictionaries containing the group value, employee count, left count, and attrition rate.
- **Example:** `city_rates = attrition_by_category(clean, "City")`
- **File:** `backend/analysis.py`

### `calculate_kpis(frame)`

- **Purpose:** Calculate employee total, left/stayed counts, attrition rate, average age, average tenure, bench rate, and payment-tier distribution.
- **Parameters:** `frame` — cleaned DataFrame with engineered `tenure_years`.
- **Returns:** KPI dictionary.
- **Example:** `kpis = calculate_kpis(clean)`
- **File:** `backend/analysis.py`

### `numeric_descriptive_statistics(frame)`

- **Purpose:** Generate pandas descriptive statistics for the numeric analysis fields.
- **Parameters:** `frame` — cleaned DataFrame.
- **Returns:** Nested dictionary of descriptive statistics by numeric field.
- **Example:** `stats = numeric_descriptive_statistics(clean)`
- **File:** `backend/analysis.py`

### `correlation_analysis(frame)`

- **Purpose:** Calculate correlations among numeric fields, including `LeaveOrNot`.
- **Parameters:** `frame` — cleaned DataFrame.
- **Returns:** Nested correlation dictionary.
- **Example:** `correlations = correlation_analysis(clean)`
- **File:** `backend/analysis.py`

### `age_histogram(frame, bin_width=5)`

- **Purpose:** Count employees in consecutive age histogram bins.
- **Parameters:** `frame` — cleaned DataFrame; `bin_width` — width of each bin in years.
- **Returns:** List of age-bin and employee-count dictionaries.
- **Example:** `histogram = age_histogram(clean, bin_width=5)`
- **File:** `backend/analysis.py`

### `bench_comparison(frame)`

- **Purpose:** Compare counts and attrition rates for employees grouped by bench status.
- **Parameters:** `frame` — cleaned DataFrame.
- **Returns:** The same grouped structure produced by `attrition_by_category` for `EverBenched`.
- **Example:** `bench_rates = bench_comparison(clean)`
- **File:** `backend/analysis.py`

### `analyze_employee_data(frame)`

- **Purpose:** Assemble all aggregates and row data expected by the frontend.
- **Parameters:** `frame` — cleaned employee DataFrame.
- **Returns:** Dashboard dictionary containing KPIs, attrition groupings, joining-year trend, gender/bench counts, age histogram, descriptive statistics, correlations, table rows, and filter values.
- **Example:** `dashboard = analyze_employee_data(clean)`
- **File:** `backend/analysis.py`

## Backend: `backend/export_json.py`

### `convert_for_json(value)`

- **Purpose:** Convert NumPy/pandas scalar values exposing `.item()` into standard Python scalar values for JSON serialization.
- **Parameters:** `value` — value passed by the JSON encoder's `default` handler.
- **Returns:** The converted scalar, or the original value when no `.item()` method exists.
- **Example:** `json.dump(data, output, default=convert_for_json)`
- **File:** `backend/export_json.py`

### `export_dashboard_json(data, output_path)`

- **Purpose:** Write dashboard data to a UTF-8, indented JSON file and create the parent folder if necessary.
- **Parameters:** `data` — serializable dashboard dictionary; `output_path` (`str | pathlib.Path`) — destination.
- **Returns:** The resolved JSON file path (`pathlib.Path`).
- **Example:** `export_dashboard_json(dashboard, "../frontend/data/dashboard_data.json")`
- **File:** `backend/export_json.py`

## Backend: `backend/main.py`

### `run_pipeline(use_full_data=True)`

- **Purpose:** Run load, preprocess, clean-CSV save, analysis, and dashboard JSON export for either full or sample data.
- **Parameters:** `use_full_data` (`bool`) — `True` uses the full raw file; `False` uses the 10-row sample.
- **Returns:** Dictionary with cleaned CSV path, dashboard JSON path, and final row count.
- **Example:** `result = run_pipeline(use_full_data=False)`
- **File:** `backend/main.py`

## Frontend: `frontend/js/dashboard.js`

### `loadDashboard()`

- **Purpose:** Fetch the dashboard JSON, populate the filter controls, and render the initial view.
- **Parameters:** None.
- **Returns:** Promise resolving after JSON loading and initial rendering; rejects on HTTP or parsing errors.
- **Example:** Called once at script startup as `loadDashboard()`.
- **File:** `frontend/js/dashboard.js`

### `populateFilters()`

- **Purpose:** Read filter values from dashboard data and fill the filter selects.
- **Parameters:** None; uses the loaded `dashboardData`.
- **Returns:** `undefined`.
- **Example:** Called by `loadDashboard()`.
- **File:** `frontend/js/dashboard.js`

### `fillSelect(id, values)`

- **Purpose:** Append option elements for the supplied values to a select element.
- **Parameters:** `id` — select element ID; `values` — array of option values.
- **Returns:** `undefined`.
- **Example:** `fillSelect("cityFilter", ["Bangalore", "Pune"])`
- **File:** `frontend/js/dashboard.js`

### `applyFilters()`

- **Purpose:** Filter employee rows using the four dashboard filters, then refresh KPIs, charts, and table.
- **Parameters:** None; reads current select values.
- **Returns:** `undefined`.
- **Example:** Called on filter changes and reset.
- **File:** `frontend/js/dashboard.js`

### `updateKpis(rows)`

- **Purpose:** Recalculate the five displayed KPI values for the currently filtered rows.
- **Parameters:** `rows` — filtered employee row array.
- **Returns:** `undefined`.
- **Example:** `updateKpis(filteredRows)`
- **File:** `frontend/js/dashboard.js`

### `groupedAttrition(rows, column)`

- **Purpose:** Group rows by a field and calculate employee count and attrition percentage.
- **Parameters:** `rows` — employee row array; `column` — grouping key.
- **Returns:** Array of `{key, count, rate}` objects.
- **Example:** `groupedAttrition(rows, "Education")`
- **File:** `frontend/js/dashboard.js`

### `createOrUpdateChart(id, type, labels, datasets, options={})`

- **Purpose:** Destroy any existing chart for a canvas and render an updated Chart.js chart.
- **Parameters:** Canvas `id`, Chart.js `type`, `labels`, `datasets`, and optional chart `options`.
- **Returns:** `undefined`; stores the chart instance in the local chart registry.
- **Example:** `createOrUpdateChart("ageChart", "bar", labels, datasets)`
- **File:** `frontend/js/dashboard.js`

### `renderCharts(rows)`

- **Purpose:** Build the education attrition, joining-year trend, gender split, bench split, and age-distribution charts.
- **Parameters:** `rows` — currently filtered employee rows.
- **Returns:** `undefined`.
- **Example:** Called from `applyFilters()`.
- **File:** `frontend/js/dashboard.js`

### `countValues(rows, column)`

- **Purpose:** Count the occurrences of each value in a row field.
- **Parameters:** `rows` — employee row array; `column` — field to count.
- **Returns:** Object mapping each distinct field value to its count.
- **Example:** `countValues(rows, "Gender")`
- **File:** `frontend/js/dashboard.js`

### `buildAgeHistogram(rows)`

- **Purpose:** Build five-year age-bin counts for the dashboard's filtered rows.
- **Parameters:** `rows` — employee row array.
- **Returns:** Array of `{bin, count}` objects.
- **Example:** `buildAgeHistogram(filteredRows)`
- **File:** `frontend/js/dashboard.js`

### `getSearchRows()`

- **Purpose:** Apply the table search term to the filtered dataset.
- **Parameters:** None; reads the table search input and `filteredRows`.
- **Returns:** Matching employee row array.
- **Example:** Called by `renderTable()`.
- **File:** `frontend/js/dashboard.js`

### `renderTable()`

- **Purpose:** Apply current search and sort settings and render up to 500 table rows.
- **Parameters:** None; reads `sortState` and search input.
- **Returns:** `undefined`.
- **Example:** Called after filtering, search input, and column header clicks.
- **File:** `frontend/js/dashboard.js`

### Inline event callbacks

The script also registers anonymous callbacks for sortable column headers, filter changes, table search input, and the reset button. They update UI state and invoke the documented functions above; they do not have standalone names or public return values.
