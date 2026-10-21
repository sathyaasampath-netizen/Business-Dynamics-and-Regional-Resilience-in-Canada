# Data Dictionary

## 1. Purpose

This data dictionary describes the 16 columns in the Statistics Canada business openings and closures dataset used for the DAMO 699 capstone project, *Business Dynamics and Regional Resilience in Canada*.

**Data source:** Statistics Canada, Table 33-10-0270-01.

## 2. Dataset Overview

- Total records: 1,726,656
- Total columns: 16
- Reference period: January 2015 to June 2026
- Geographic categories: 49
- Industry categories: 32
- Business-dynamics measures: 8

## 3. Column Definitions

| Column | Description |
|---|---|
| `REF_DATE` | Reference month of the observation. |
| `GEO` | Geographic area associated with the observation, such as Canada, a province, territory, or census metropolitan area. |
| `DGUID` | Standard geographic identifier used by Statistics Canada. |
| `Industry` | Industry category associated with the observation. |
| `Business dynamics measure` | Type of business activity measured, such as openings, closures, or active businesses. |
| `UOM` | Unit of measurement used for the observation. |
| `UOM_ID` | Statistics Canada identifier for the unit of measurement. |
| `SCALAR_FACTOR` | Scaling factor associated with the reported values. |
| `SCALAR_ID` | Identifier for the scaling factor. |
| `VECTOR` | Statistics Canada identifier for the statistical time series. |
| `COORDINATE` | Coordinate identifying a particular combination of table dimensions. |
| `VALUE` | Published numerical estimate for the observation; may be missing or unavailable. |
| `STATUS` | Observation-status or data-quality symbol indicating conditions affecting the published estimate. |
| `SYMBOL` | Additional symbol field, if populated. |
| `TERMINATED` | Indicates whether a statistical series has been terminated, where applicable. |
| `DECIMALS` | Number of decimal places associated with the published observation. |

## 4. Missing Values and Status Codes

The dataset contains missing numerical observations in the `VALUE` column. These must not automatically be interpreted as zero.

Relevant Statistics Canada symbols include:

- `x`: Suppressed to meet confidentiality requirements.
- `E`: Use with caution.
- `..`: Not available for a specific reference period.
- `F`: Too unreliable to be published.

The cleaning process preserves missing values and status information.

## 5. Data Preparation Notes

- Original downloaded data are preserved without modification.
- Missing numerical observations are not replaced with zero.
- The initial cleaning process retains all records.
- Geographic and industry categories must be checked for overlap before aggregation.
- Only sufficiently complete and comparable series should be selected for statistical analysis and forecasting.

## 6. Reproducibility

The source dataset is stored locally at `data/raw/33100270.csv`.

Run the cleaning script from the project root:

```powershell
py src/data_cleaning.py
```

The generated cleaned dataset is saved as:

`data/processed/business_dynamics_cleaned.csv`

## 7. Reference

Statistics Canada. Table 33-10-0270-01. *Experimental estimates for business openings and closures for Canada, provinces and territories, census metropolitan areas, seasonally adjusted.*

Column descriptions should be checked against the official table metadata before final submission.
