# Data Quality Report

## 1. Purpose

This report documents the initial quality checks performed on the Statistics Canada business openings and closures dataset for the DAMO 699 capstone project.

## 2. Dataset Overview

- **Rows:** 1,726,656
- **Columns:** 16
- **Earliest reference date:** January 2015
- **Latest reference date:** June 2026
- **Unique geographic categories:** 49
- **Unique industry categories:** 32
- **Business-dynamics measures:** 8
- **Exact duplicate rows:** 0

## 3. Missing-Value Findings

The `VALUE` column contains:

- Missing values: 1,494,597 (86.56%)
- Numeric values: 232,059
- Nonblank, nonnumeric values: 0

The `STATUS` column contains 227,042 blank entries. The `SYMBOL` and `TERMINATED` columns are entirely missing in the downloaded file.

These findings describe the downloaded file; they do not establish that every missing estimate is an error.

### Missing values and symbols

The Statistics Canada table's symbol legend defines `..` as “not available for a specific reference period.” Therefore, records with unavailable estimates must not automatically be interpreted as zero. The data-cleaning process preserves missing values and status information until the relevant definitions have been verified. The meanings of other status codes, including `x` and `E`, require confirmation from the official metadata before further analytical decisions are made.

## 4. Date and Duplicate Checks

All reference dates were successfully parsed, with no invalid dates reported. The data covers January 2015 through June 2026.

No exact duplicate rows were detected. The initial check also found no duplicate combinations of reference date, geography, industry, and business-dynamics measure.

## 5. Status-by-Measure Analysis

The script `src/status_by_measure.py` generated `data/processed/status_by_business_measure.csv`. This report summarizes record counts, missing values, and numeric values for each business-dynamics measure and status category.

The report shows that missing-value patterns differ by measure. In particular, many records marked `x` have missing estimates, while records marked `E` have numeric estimates. Records marked `..` appear for exits and temporary closures in the current report.

The official definitions and implications of these status codes must be verified against Statistics Canada's metadata before final analysis decisions are made.

## 6. Data-Handling Decisions

- The original CSV was not modified.
- Missing values were not replaced with zero.
- No rows were deleted during the initial quality checks.
- Diagnostic reports were saved separately in `data/processed/`.
- Raw and generated data files are excluded from Git version control.

## 7. Limitations and Follow-up Checks

The high proportion of missing values requires further investigation. Before analysis, the team should examine missingness by reference month, geography, industry, and measure; verify status definitions and units; and check whether the chosen measures have sufficient observations for the intended comparisons.

Rates should only be calculated after confirming the validity of their numerator and denominator. National, provincial, and metropolitan categories must not be combined in ways that double-count business activity.

### Official Statistics Canada status symbols

The official metadata for Table 33-10-0270-01 defines the following symbols:

- `x`: Suppressed to meet the confidentiality requirements of the Statistics Act.
- `E`: Use with caution.
- `..`: Not available for a specific reference period.
- `F`: Too unreliable to be published.
- `A`, `B`, `C`, and `D`: Data-quality ratings ranging from excellent to acceptable.

Missing or suppressed estimates must not automatically be replaced with zero. The cleaning process retains the `STATUS` information so that analysts can distinguish unavailable or suppressed observations from published numerical estimates.

The metadata also explains that exits are not published for the most recent six months because determining exits can require up to 24 months of data. The definition of temporary closures is the difference between closures and exits.

**Source:** Statistics Canada, Table 33-10-0270-01, *Experimental estimates for business openings and closures for Canada, provinces and territories, census metropolitan areas, seasonally adjusted*, and its associated metadata file.

## 8. Reproducibility

Run the initial data-quality checks from the project root:

```powershell
py src/data_cleaning.py
```

Run the status-by-measure summary:

```powershell
py src/status_by_measure.py
```

The reports are written to `data/processed/`.