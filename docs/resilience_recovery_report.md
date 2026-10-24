# 1. Resilience and Recovery Analysis

## 2. Analytical Objective

This analysis examines whether business opening activity relative to closure activity is associated with stronger maintenance or recovery of active-business levels across Canadian regions.

Regional business resilience is defined as a region's ability to maintain or recover its active-business base following periods of elevated business closures.

The analysis evaluates recovery over 3-month, 6-month, and 12-month horizons.

## 3. Data Preparation

The dataset was filtered to the overall industry category, **Business sector industries [T004]**. The analysis uses monthly, seasonally adjusted business-dynamics estimates.

The following measures were examined:

- Active businesses
- Opening businesses
- Closing businesses
- Reopening businesses
- Entrants
- Exits
- Temporary closures

Missing, suppressed, or unavailable observations were not treated as zero. Nunavut was excluded from analyses requiring opening and closure values because these values were unavailable in the selected subset.

## 4. Methodology

### 4.1 Business Activity Indicators

The following indicators were used:

- **Net Opening Count:** Opening businesses minus closing businesses.
- **Opening-to-Closure Ratio:** Opening businesses divided by closing businesses, where the closure count is non-zero.
- **Closure Rate (%):** Closing businesses divided by active businesses, multiplied by 100.
- **Net Opening Rate:** Opening rate minus closure rate, using a consistent denominator as defined in the analysis notebook.

### 4.2 Identification of High-Closure Periods

A region-specific 90th-percentile closure-rate threshold was used to identify periods of elevated closure activity.

Consecutive high-closure months must be consolidated consistently if they are described as episodes. Otherwise, they should be referred to as high-closure observations.

### 4.3 Recovery Measurement

Recovery was measured as the percentage change in active businesses at a future horizon relative to the selected pre-shock baseline.

\[
\text{Recovery}_{h}(\%) =
\frac{\text{Active Businesses}_{t+h}-\text{Baseline Active Businesses}}
{\text{Baseline Active Businesses}}\times100
\]

The recovery horizons were 3 months, 6 months, and 12 months.

### 4.4 Statistical Analysis

Pearson correlation was used to assess linear relationships, while Spearman rank correlation was used to assess monotonic relationships.

These analyses identify associations and do not establish causal relationships.

## 5. Findings

### 5.1 Correlation by Recovery Horizon

| Recovery Horizon | Valid Observations | Pearson Correlation | Pearson p-value | Spearman Correlation | Spearman p-value |
|---|---:|---:|---:|---:|---:|
| 3 months | 575 | 0.460 | <0.001 | 0.463 | <0.001 |
| 6 months | 535 | 0.254 | <0.001 | 0.410 | <0.001 |
| 12 months | 478 | 0.057 | 0.214 | 0.069 | 0.130 |

The preliminary results show the strongest association between net opening activity and recovery at the 3-month horizon. The association is weaker at 6 months and close to zero at 12 months.

### 5.2 Metropolitan-Level Analysis

| Analysis | Number of Metropolitan Areas | Pearson Correlation | Pearson p-value | Spearman Correlation | Spearman p-value |
|---|---:|---:|---:|---:|---:|
| All metropolitan areas | 35 | 0.133 | 0.447 | 0.454 | 0.006 |
| Excluding Windsor and Halifax (sensitivity analysis) | 33 | 0.418 | 0.016 | 0.558 | <0.001 |

Across all 35 metropolitan areas, Spearman correlation indicates a positive monotonic association between net opening activity and average 3-month recovery. Pearson correlation does not show a statistically significant linear relationship in the primary analysis.

The sensitivity analysis excluding Windsor and Halifax produces stronger correlations. However, the primary result includes all 35 metropolitan areas; the exclusion analysis is supplementary only.

### 5.3 Regional Mean Correlation Results

| Geography Group | Recovery Horizon | n | Pearson r (p-value) | Spearman ρ (p-value) |
|---|---|---:|---:|---:|
| All geographies | 3 months | 48 | -0.108 (0.464) | 0.291 (0.045) |
| All geographies | 6 months | 48 | -0.218 (0.137) | -0.110 (0.456) |
| All geographies | 12 months | 48 | -0.307 (0.034) | -0.350 (0.015) |
| Metropolitan areas | 3 months | 35 | 0.133 (0.447) | 0.454 (0.006) |
| Metropolitan areas | 6 months | 35 | -0.033 (0.851) | -0.039 (0.824) |
| Metropolitan areas | 12 months | 35 | -0.120 (0.492) | -0.284 (0.098) |

The all-geographies analysis includes overlapping geographic units, such as Canada-wide, provincial, and metropolitan estimates. These results should therefore be interpreted cautiously.

### 5.4 Outlier Sensitivity Analysis

| Recovery Horizon | Original Pearson r | Sensitivity Pearson r | Observations Retained |
|---|---:|---:|---:|
| 3 months | 0.460 | 0.513 | 563 / 575 |
| 6 months | 0.254 | 0.253 | 523 / 535 |
| 12 months | 0.057 | 0.022 | 468 / 478 |

Removing observations outside the 1st–99th percentile range of recovery values modestly increases the 3-month correlation. The 6-month correlation remains similar, while the 12-month correlation remains close to zero.

## 6. Interpretation

The preliminary findings suggest that higher net opening activity is associated with stronger short-term recovery in active-business levels. The evidence is clearer for a monotonic relationship at 3 months than for a linear relationship.

The association weakens over longer recovery horizons. Business recovery may also be influenced by industry composition, region size, seasonality, and wider economic conditions, which are not fully isolated by these correlation analyses.

## 7. Limitations

- **Preliminary results:** All reported statistics must be checked against a clean run of the final notebook.
- **Episode definition:** Consecutive high-closure months must be consolidated consistently if the analysis uses the term “episode.”
- **Missing data:** Some opening and closure observations are unavailable or suppressed. Missing values were not treated as zero.
- **Regional comparability:** Business counts vary with regional size; rates and consistent denominators are needed.
- **Temporal dependence:** Monthly observations may be autocorrelated and seasonal.
- **Overlapping geographies:** Canada-wide, provincial, and metropolitan observations are not independent.
- **Outlier sensitivity:** Some regional results are sensitive to influential observations.
- **Causality:** Correlation does not establish that business openings cause recovery.
- **Experimental estimates:** Statistics Canada status codes must be considered when interpreting the data.

## 8. Recommendations for Further Analysis

- Restart the notebook kernel and run all cells from beginning to end.
- Confirm that the net opening-rate denominator is defined and used consistently.
- Verify the baseline and episode-construction method used for recovery calculations.
- Recalculate all reported statistics from the final notebook.
- Retain all metropolitan areas in the primary analysis and label exclusions as sensitivity checks.
- Consider region effects, seasonality, and temporal dependence if the project scope permits.

## 9. Conclusion

The preliminary analysis indicates a positive association between net opening activity and short-term active-business recovery, particularly in the metropolitan rank-based analysis. The relationship is weaker or unclear at longer horizons, and results depend on the correlation method and influential regions.

These findings are exploratory rather than causal. A clean notebook rerun and consistent episode definitions are required before the results can be treated as final.