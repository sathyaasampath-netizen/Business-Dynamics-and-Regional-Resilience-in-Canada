# Business Dynamics and Regional Resilience in Canada

## Project Overview

This project examines business openings, closures, and active-business trends across Canadian provinces, territories, and census metropolitan areas (CMAs) from January 2015 to June 2026.

Using explanatory and predictive analytics, the study investigates regional and temporal differences in business activity, evaluates regional business resilience following periods of elevated closures, and explores short-term forecasting of active-business levels.

## Research Question

To what extent can variation in business activity across Canadian regions from 2015 to 2026 be explained by temporal and regional differences in business openings, closures, and active businesses, and how effectively can historical patterns be used to assess regional resilience and forecast short-term business activity?

## Data Source

**Statistics Canada – Table 33-10-0270-01**

Experimental estimates for business openings and closures for Canada, provinces and territories, and census metropolitan areas, seasonally adjusted.

Dataset: [Statistics Canada Table 33-10-0270-01](https://www150.statcan.gc.ca/t1/tbl1/en/tv.action?pid=3310027001)

The project uses publicly available aggregate business-dynamics data. Raw and processed datasets are excluded from Git tracking because of their large file sizes. Users must obtain the dataset from Statistics Canada and place it in the appropriate local data directory before running the analysis.

## Project Structure

```text
Business-Dynamics-and-Regional-Resilience-in-Canada/
│
├── data/
│   ├── raw/                 # Original datasets (not tracked in Git)
│   └── processed/           # Cleaned datasets (not tracked in Git)
│
├── docs/
│   ├── notebooks/           # Analysis notebooks and figures
│   ├── figures/             # Project visualizations
│   ├── reports/             # Project reports and documentation
│   └── data_dictionary/     # Dataset documentation
│
├── src/                     # Data cleaning and analytical scripts
│
└── README.md
```

*Note: The folder structure above describes the intended organization. Some folders may be created locally as the project develops.*

## Analytical Methods

- Data cleaning and quality assessment
- Exploratory data analysis (EDA)
- Regional and temporal comparisons
- Business opening and closure rate analysis
- Active-business growth and recovery analysis
- Correlation and sensitivity analysis
- Short-term time-series forecasting
- Data visualization and reporting

## Research Components

- **H1 – Regional Differences:** Examines differences in business opening and closure rates across Canadian regions.
- **H2 – Temporal Differences:** Investigates changes in business activity over time, including the COVID-19 pandemic period.
- **H3 – Regional Resilience:** Examines the association between net business opening activity and active-business recovery across metropolitan areas.
- **H4 – Recovery After Elevated Closures:** Investigates the relationship between net business opening activity during high-closure episodes and subsequent active-business recovery.

## Team Responsibilities

| Team Member | Responsibility |
|---|---|
| Anisha | Data cleaning and quality checks |
| Akila | Exploratory analysis and statistical testing |
| Sathiya | Resilience and recovery analysis |
| Abijit | Forecasting |
| Resma | Data visualization and poster preparation |

## Tools and Technologies

- Python
- Pandas and NumPy
- Matplotlib and Seaborn
- Scikit-learn
- Jupyter Notebook
- Power BI
- Git and GitHub

## Repository Notes

- Raw and processed datasets are excluded from Git tracking.
- Analysis notebooks, documentation, scripts, and approved visualizations are maintained in the repository.
- Analytical results should be interpreted in consideration of data coverage, missing observations, and the experimental nature of the source estimates.

## Project Team

**Group 4 – DAMO 699 Capstone Project**  
Master of Data Analytics  
University of Niagara Falls, Canada
