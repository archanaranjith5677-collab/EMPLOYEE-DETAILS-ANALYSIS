# Employee Attrition Insights Report

## Executive Summary

After dropping exact duplicate records, the analysis covers **2,764 distinct records**. There are **1,088 records marked as having left**, for an observed attrition rate of **39.36%**. Average age is **30.95 years**, average tenure at the 2026 reference year is **10.91 years**, and **13.06%** of records are marked as ever benched.

These are descriptive associations from the supplied data; they do not establish that any attribute caused an employee to leave.

## Key Findings

- The highest observed attrition among education categories was **Masters** at **48.51%** (309 of 637 employees).
- The highest observed attrition among city categories was **Pune** at **50.94%** (408 of 801 employees).
- The highest observed attrition among gender categories was **Female** at **49.72%** (614 of 1235 employees).
- The highest observed attrition among payment tier categories was **2** at **60.18%** (343 of 570 employees).
- The highest observed attrition among bench status categories was **Yes** at **44.04%** (159 of 361 employees).
- The highest observed attrition among joining-year cohort categories was **2018** at **97.91%** (234 of 239 employees).
- The highest observed attrition among age group categories was **Under 25** at **46.35%** (108 of 233 employees).
- The highest observed attrition among experience band categories was **0-2** at **39.97%** (560 of 1401 employees).

- The joining-year cohort with the highest measured attrition was **2018** at **97.91%** (234 of 239 records).
- The full dataset has **4,653 source rows**. **1,889 exact duplicate rows** were removed under the approved policy, leaving **2,764 records** for these statistics.
- Payment-tier breakdown:

| Payment tier | Employees | Left | Attrition rate |
|---:|---:|---:|---:|
| 1 | 218 | 77 | 35.32% |
| 2 | 570 | 343 | 60.18% |
| 3 | 1976 | 668 | 33.81% |

## Charts

![Attrition by category](charts/attrition_by_category.png)

![Attrition by joining year](charts/joining_year_attrition.png)

![Age distribution](charts/age_distribution.png)

![Attrition by experience band](charts/experience_attrition.png)

## Business Recommendations

1. Review high-attrition groups shown in the charts with HR and local managers; validate causes through exit interviews and employee feedback before selecting interventions.
2. Compare assignment availability and support for employees who have been benched. Pilot timely project matching and manager check-ins, then measure attrition in comparable cohorts.
3. Use joining-year patterns to examine onboarding, role expectations, and cohort-specific workplace changes; avoid treating small cohort rates as conclusive.
4. Review retention and career-development options across payment tiers, education, and experience groups while checking for role, location, and tenure differences.
5. Track the same KPI definitions over time and evaluate retention initiatives against a baseline rather than relying on cross-sectional comparisons alone.

## Limitations

- Results are based on the deduplicated data. The 1,889 removed rows were exact matches across all nine source fields; without an employee identifier, it cannot be determined whether each duplicate is a repeated record or a distinct employee with identical attributes.
- The source contains no employee identifier, exit date, salary amount, job role, manager, or exit reason; root causes and employee-level histories cannot be established.
- Group attrition rates may be unstable for small cohorts. Group sizes are included in charts and supporting summaries for context.
- Correlation and group comparisons are descriptive and do not demonstrate causality.
- Tenure uses a fixed reference year of 2026, and the reported groups reflect the supplied extract rather than a live workforce view.
- IQR outliers were reported but retained; data-validity rules were applied separately.
