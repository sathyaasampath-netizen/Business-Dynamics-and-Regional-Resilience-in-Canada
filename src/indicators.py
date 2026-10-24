
"""Calculate business resilience and recovery indicators.

Run from the project root. Missing or suppressed values are not
replaced with zero.
"""

import numpy as np
import pandas as pd

DATE = "REF_DATE"
GEO = "GEO"
INDUSTRY = "Industry"
MEASURE = "Business dynamics measure"
VALUE = "VALUE"

ACTIVE = "Active businesses"
OPENINGS = "Opening businesses"
CLOSURES = "Closing businesses"
REOPENINGS = "Reopening businesses"


def prepare_business_data(df):
    """Validate columns and prepare dates and values."""
    required = [DATE, GEO, INDUSTRY, MEASURE, VALUE]
    missing = [column for column in required if column not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns: {missing}")

    result = df.copy()
    result[DATE] = pd.to_datetime(result[DATE], errors="coerce")
    result[VALUE] = pd.to_numeric(result[VALUE], errors="coerce")
    result = result.dropna(subset=[DATE])
    result["year"] = result[DATE].dt.year
    result["month"] = result[DATE].dt.month
    return result


def make_measure_wide(df, industry=None):
    """Create one row per date and geography with measures as columns."""
    data = prepare_business_data(df)

    if industry is not None:
        data = data[data[INDUSTRY] == industry]

    # Do not sum across industries or geographies: they may overlap.
    data = data[data[INDUSTRY].notna()]
    data = data.drop_duplicates(
        subset=[DATE, GEO, INDUSTRY, MEASURE]
    )

    wide = data.pivot(
        index=[DATE, GEO, INDUSTRY],
        columns=MEASURE,
        values=VALUE,
    ).reset_index()

    wide.columns.name = None
    return wide


def calculate_resilience_indicators(wide):
    """Calculate descriptive activity and active-business change indicators."""
    result = wide.copy()

    # These are descriptive ratios, not official Statistics Canada rates.
    if OPENINGS in result.columns and CLOSURES in result.columns:
        denominator = result[CLOSURES].where(result[CLOSURES] != 0)
        result["opening_to_closure_ratio"] = (
            result[OPENINGS] / denominator
        )

    if ACTIVE in result.columns:
        result = result.sort_values([GEO, INDUSTRY, DATE])
        group = result.groupby([GEO, INDUSTRY], dropna=False)
        result["active_business_change"] = group[ACTIVE].diff()
        result["active_business_pct_change"] = (
            group[ACTIVE].pct_change(fill_method=None) * 100
        )

    if OPENINGS in result.columns and CLOSURES in result.columns:
        result["opening_minus_closure"] = (
            result[OPENINGS] - result[CLOSURES]
        )

    return result


def add_recovery_indicators(wide, baseline_months=12):
    """Compare active businesses with their level 12 months earlier.

    This is a year-over-year comparison, not by itself proof of recovery
    from a closure shock. Recovery episodes must be defined separately.
    """
    if baseline_months < 1:
        raise ValueError("baseline_months must be at least 1")

    result = wide.copy().sort_values([GEO, INDUSTRY, DATE])
    if ACTIVE not in result.columns:
        raise ValueError(f"Required measure not found: {ACTIVE}")

    group = result.groupby([GEO, INDUSTRY], dropna=False)
    result["active_business_baseline"] = group[ACTIVE].shift(
        baseline_months
    )
    baseline = result["active_business_baseline"].where(
        result["active_business_baseline"] != 0
    )
    result["active_business_change_vs_baseline_pct"] = (
        (result[ACTIVE] - baseline) / baseline * 100
    )

    result["active_business_at_or_above_baseline"] = np.where(
        result[ACTIVE].isna() | baseline.isna(),
        np.nan,
        result[ACTIVE] >= baseline,
    )

    return result
