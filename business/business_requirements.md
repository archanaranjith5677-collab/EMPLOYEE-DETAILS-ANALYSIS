# Business Requirements

## Project Objective

Analyze employee data to identify patterns associated with employees leaving the company and present those findings through a dashboard.

## Scope

- Use `Employee.csv` as the complete dataset (4,653 rows x 9 columns).
- Use `sample_employee_10.csv` only for development and demonstration.
- Use `LeaveOrNot` as the target variable.
- Drop exact duplicate rows during preprocessing, based on stakeholder confirmation.
- Produce cleaned data, analytical summaries, charts, JSON dashboard data, and reporting documentation.

## Stakeholder Requirements

- Primary stakeholders: HR, management, and finance.
- HR will use the analysis to identify employee groups and retention risks.
- Management will use the findings for workforce planning and policy decisions.
- Finance will use the KPIs for workforce-cost and retention planning.

- Retain the original raw data without modification.
- Validate data types, allowed categories, duplicates, and missing values.
- Analyze attrition by education, joining year, city, payment tier, age, gender, bench status, and current-domain experience.
- Use 2026 as the reference year for tenure calculations.
- Use age bands of Under 25, 25-29, 30-34, 35-39, and 40+.
- Use experience bands of 0-2, 3-5, 6-8, and 9+ years.
- Report outliers without removing or capping values.
- Create one-hot encoded analysis fields for categorical variables.
- Keep the dashboard simple, readable, responsive, and usable through a local web server.
- Preserve traceability from raw data to cleaned data and exported dashboard data.

## Functional Requirements

- Load raw and sample CSV files with clear error handling.
- Profile row count, column types, nulls, duplicates, and category values.
- Drop exact duplicates and export cleaned records.
- Generate attrition and descriptive KPI values using pandas.
- Export dashboard aggregates to structured JSON.
- Render KPI cards, filters, charts, and a searchable, sortable table.
- Generate reporting charts and an executive insights report.

## Non-Functional Requirements

- Keep processing modular and reusable.
- Use comments and docstrings for maintainability.
- Provide clear console summaries and error messages.
- Generate static assets that work locally without a backend server.
- Document setup, data flow, functions, and final run instructions.

## KPIs

- Overall attrition rate: left employees / total employees.
- Average age of employees.
- Average tenure: 2026 minus JoiningYear.
- Bench rate: benched employees / total employees.
- Payment-tier distribution: employee count and percentage by tier.
- Attrition rate by education, city, gender, tier, bench status, joining year, age band, and experience band.

## Success Criteria

- The complete pipeline runs successfully after the CSV files are available.
- Duplicate handling, row counts, and data-quality checks are documented.
- Dashboard JSON contains all values needed by the frontend.
- Generated insights can be explained directly from aggregated results.
