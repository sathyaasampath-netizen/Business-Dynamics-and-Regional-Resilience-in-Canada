# Data Quality Report

## 1. Dataset Overview

- **Source:** Statistics Canada, Table 33-10-0270-01
- **Dataset:** Experimental estimates for business openings and closures for Canada, provinces and territories, and census metropolitan areas.
- **Observation period:** January 2015 to June 2026
- **Number of rows:** 1,726,656
- **Number of columns:** 16
- **Geographies:** 49
- **Industry categories:** 32
- **Business dynamics measures:** 8

## 2. Data Quality Checks

The data-quality script checked required columns, missing values, date validity, numeric values, exact duplicate rows, duplicate key combinations, and category distributions.

| Check | Result |
|---|---|
| Invalid dates | 0 |
| Exact duplicate rows | 0 |
| Duplicate date-geography-industry-measure combinations | 0 |
| Blank or missing VALUE entries | 1,494,597 (86.56%) |
| Valid numeric VALUE entries | 232,059 |
| Nonblank, nonnumeric VALUE entries | 0 |
| Negative numeric values | 0 |
| Zero numeric values | 0 |

## 3. Missing Values and Status Codes

The VALUE column contains a high proportion of missing entries. Missing values were not replaced with zero because unavailable or suppressed estimates do not necessarily represent zero business activity.

The original STATUS information was retained. The official Statistics Canada metadata identifies `x` as a confidentiality suppression symbol, `E` as a caution flag, and `..` as indicating that data are not available for a specific reference period.

The meaning of each status must be considered before using an observation in analysis. Recent exit estimates may be unavailable because exit measurement requires additional data.

## 4. Cleaning Decisions

- The original source CSV was preserved.
- No records were removed during the preliminary cleaning process.
- Missing VALUE entries were not replaced with zero.
- Dates were parsed into a date format.
- VALUE entries were converted to numeric form where possible.
- STATUS information was retained.
- A preliminary cleaned CSV and diagnostic reports were saved under `data/processed/`.

## 5. Output Files

The data-quality script generated reports including:

- `data_quality_summary.csv`
- `missing_values_report.csv`
- `date_quality_report.csv`
- `status_value_report.csv`
- `geo_counts.csv`
- `industry_counts.csv`
- `business_dynamics_measure_counts.csv`
- `uom_counts.csv`
- `status_counts.csv`

The preliminary cleaned dataset is `business_dynamics_cleaned.csv`.

## 6. Limitations and Next Steps

The high proportion of missing VALUE entries requires further investigation before analytical modelling. The preliminary cleaned dataset has not yet been fully validated for each planned analysis. Further work should confirm which observations are suitable for resilience analysis and forecasting, review the official definitions of all relevant status codes, and verify the availability of each measure over time.

**Source:** Statistics Canada, Table 33-10-0270-01 and its associated metadata.