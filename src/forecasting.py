
from pathlib import Path
import warnings

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from sklearn.metrics import mean_absolute_error, mean_squared_error
from statsmodels.tsa.holtwinters import ExponentialSmoothing
from statsmodels.tsa.statespace.sarimax import SARIMAX
from statsmodels.tsa.seasonal import seasonal_decompose


warnings.filterwarnings("ignore")

ROOT = Path(__file__).resolve().parents[1]

RAW_PATH = ROOT / "data" / "raw" / "33100270.csv"
CLEAN_PATH = ROOT / "data" / "processed" / "business_dynamics_cleaned.csv"

FIG_DIR = ROOT / "docs" / "figures"
OUT_DIR = ROOT / "outputs" / "forecasting"

FIG_DIR.mkdir(parents=True, exist_ok=True)
OUT_DIR.mkdir(parents=True, exist_ok=True)

TARGET_GEO = "Canada"
TARGET_INDUSTRY = "Business sector industries [T004]"
TARGET_MEASURE = "Active businesses"

TEST_MONTHS = 12
SEASONAL_PERIOD = 12
FORECAST_HORIZONS = [1, 3, 6]

MIN_TRAIN = 60
ORIGIN_STEP = 3


# ---------------------------------------------------------
# 1. LOAD DATA
# ---------------------------------------------------------

def load_source():
    """Load the team's processed dataset or the original source."""

    source = CLEAN_PATH if CLEAN_PATH.exists() else RAW_PATH

    if not source.exists():
        raise FileNotFoundError(
            f"Could not find {CLEAN_PATH} or {RAW_PATH}."
        )

    print(f"Loading: {source}")

    df = pd.read_csv(source, low_memory=False)

    required = {
        "REF_DATE",
        "GEO",
        "Industry",
        "Business dynamics measure",
        "VALUE"
    }

    missing = required - set(df.columns)

    if missing:
        raise ValueError(
            f"Input file is missing columns: {sorted(missing)}"
        )

    return df, source


# ---------------------------------------------------------
# 2. PREPARE MONTHLY SERIES
# ---------------------------------------------------------

def prepare_monthly_series(df):

    selected = df[
        (df["GEO"].astype(str).str.strip() == TARGET_GEO)
        & (
            df["Industry"].astype(str).str.strip()
            == TARGET_INDUSTRY
        )
        & (
            df["Business dynamics measure"].astype(str).str.strip()
            == TARGET_MEASURE
        )
    ].copy()

    if selected.empty:
        raise ValueError(
            "No observations matched the selected geography, "
            "industry and business-dynamics measure."
        )

    selected["REF_DATE"] = pd.to_datetime(
        selected["REF_DATE"], errors="coerce"
    )

    selected["VALUE"] = pd.to_numeric(
        selected["VALUE"], errors="coerce"
    )

    selected = selected.dropna(
        subset=["REF_DATE"]
    ).sort_values("REF_DATE")

    duplicates = selected["REF_DATE"].duplicated().sum()

    if duplicates:
        raise ValueError(
            f"Found {duplicates} duplicate monthly observations."
        )

    series = (
        selected.set_index("REF_DATE")["VALUE"]
        .asfreq("MS")
    )

    status = None

    if "STATUS" in selected.columns:
        status = (
            selected.set_index("REF_DATE")["STATUS"]
            .reindex(series.index)
        )

    print("\nSelected series")
    print(f"Geography: {TARGET_GEO}")
    print(f"Industry: {TARGET_INDUSTRY}")
    print(f"Measure: {TARGET_MEASURE}")
    print(f"Observations: {len(series)}")
    print(f"Date range: {series.index.min().date()} "
          f"to {series.index.max().date()}")
    print(f"Missing values: {series.isna().sum()}")

    if status is not None:
        print("\nStatus counts:")
        print(
            status.fillna("(blank status)")
            .value_counts(dropna=False)
            .to_string()
        )

    if series.isna().any():
        missing_dates = (
            series[series.isna()]
            .index.strftime("%Y-%m")
            .tolist()
        )

        raise ValueError(
            "Missing or suppressed observations found. "
            "Investigate them before modelling: "
            f"{missing_dates}"
        )

    if (series < 0).any():
        raise ValueError(
            "Negative active-business counts were found."
        )

    return series.astype(float), selected, status


# ---------------------------------------------------------
# 3. HISTORICAL PLOT
# ---------------------------------------------------------

def plot_history(series):

    fig, ax = plt.subplots(figsize=(13, 5))

    ax.plot(
        series.index,
        series.values,
        linewidth=1.5
    )

    ax.set(
        title="Monthly Active Businesses in Canada",
        xlabel="Month",
        ylabel="Number of active businesses"
    )

    ax.grid(True, alpha=0.3)

    fig.tight_layout()

    fig.savefig(
        FIG_DIR / "active_business_history.png",
        dpi=200
    )

    plt.close(fig)


# ---------------------------------------------------------
# 4. SEASONAL ANALYSIS
# ---------------------------------------------------------

def seasonal_analysis(series):

    # Statistics Canada data is already seasonally adjusted.
    # These plots show remaining calendar-month variation,
    # not the original unadjusted seasonal effects.

    monthly_profile = series.groupby(
        series.index.month
    ).mean()

    month_names = [
        "Jan", "Feb", "Mar", "Apr",
        "May", "Jun", "Jul", "Aug",
        "Sep", "Oct", "Nov", "Dec"
    ]

    fig, ax = plt.subplots(figsize=(11, 4.5))

    ax.bar(
        month_names,
        monthly_profile.reindex(range(1, 13)).values
    )

    ax.set(
        title="Average Active Businesses by Calendar Month",
        xlabel="Calendar month",
        ylabel="Average active businesses"
    )

    ax.grid(axis="y", alpha=0.3)

    fig.tight_layout()

    fig.savefig(
        FIG_DIR / "active_business_month_of_year.png",
        dpi=200
    )

    plt.close(fig)

    if len(series) >= 2 * SEASONAL_PERIOD:

        decomposition = seasonal_decompose(
            series,
            model="additive",
            period=SEASONAL_PERIOD,
            extrapolate_trend="freq"
        )

        fig = decomposition.plot()
        fig.set_size_inches(13, 8)
        fig.tight_layout()

        fig.savefig(
            FIG_DIR / "active_business_seasonal_decomposition.png",
            dpi=200
        )

        plt.close(fig)


# ---------------------------------------------------------
# 5. FORECASTING MODELS
# ---------------------------------------------------------

def seasonal_naive_forecast(history, steps):

    if len(history) < SEASONAL_PERIOD:
        raise ValueError(
            "At least 12 observations are required."
        )

    values = []

    for i in range(steps):
        values.append(
            history.iloc[-SEASONAL_PERIOD + (i % SEASONAL_PERIOD)]
        )

    return pd.Series(
        values,
        index=pd.date_range(
            history.index[-1] + pd.offsets.MonthBegin(1),
            periods=steps,
            freq="MS"
        )
    )


def fit_forecast(model_name, train, steps):

    if model_name == "ETS":
        fitted = ExponentialSmoothing(
            train,
            trend="add",
            seasonal="add",
            seasonal_periods=SEASONAL_PERIOD,
            initialization_method="estimated"
        ).fit(optimized=True)

        return fitted.forecast(steps)

    elif model_name == "SARIMA":

        fitted = SARIMAX(
            train,
            order=(1, 1, 1),
            seasonal_order=(1, 1, 1, SEASONAL_PERIOD),
            enforce_stationarity=False,
            enforce_invertibility=False
        ).fit(
            disp=False,
            maxiter=500
        )

        if not fitted.mle_retvals.get("converged", False):
            raise RuntimeError(
                "SARIMA optimizer did not converge."
            )

        return fitted.forecast(steps)

    else:
        raise ValueError(
            f"Unknown forecasting model: {model_name}"
        )

# ---------------------------------------------------------
# 6. EVALUATION METRICS
# ---------------------------------------------------------

def metrics(actual, predicted):

    actual = np.asarray(actual, dtype=float)
    predicted = np.asarray(predicted, dtype=float)

    mae = mean_absolute_error(actual, predicted)

    rmse = np.sqrt(
        mean_squared_error(actual, predicted)
    )

    denominator = np.abs(actual) + np.abs(predicted)

    smape = np.mean(
        2 * np.abs(actual - predicted)
        / np.maximum(denominator, 1e-8)
    ) * 100

    return {
        "MAE": mae,
        "RMSE": rmse,
        "sMAPE_pct": smape
    }


# ---------------------------------------------------------
# 7. ROLLING-ORIGIN VALIDATION
# ---------------------------------------------------------

def rolling_origin_validation(
    series,
    horizons=(1, 3, 6),
    min_train=MIN_TRAIN
):

    """
    Expanding-window validation.

    Evaluates each forecast horizon independently.

    At each origin, models forecast the next 1, 3 or 6 months.
    Origins are spaced three months apart.
    """

    rows = []

    for horizon in horizons:

        last_origin = len(series) - horizon

        origins = range(
            min_train,
            last_origin + 1,
            ORIGIN_STEP
        )

        for origin in origins:

            train = series.iloc[:origin]

            actual = series.iloc[
                origin:origin + horizon
            ]

            if len(actual) != horizon:
                continue

            forecasts = {
                "Seasonal Naive": seasonal_naive_forecast(
                    train, horizon
                ).to_numpy()
            }

            for model_name in ["ETS", "SARIMA"]:

                try:

                    forecasts[model_name] = fit_forecast(
                        model_name,
                        train,
                        horizon
                    ).to_numpy()

                except Exception as exc:

                    print(
                        f"Skipping {model_name}; "
                        f"origin={train.index[-1].date()}, "
                        f"horizon={horizon}: {exc}"
                    )

            for model_name, predicted in forecasts.items():

                predicted = np.asarray(
                    predicted, dtype=float
                )

                actual_values = actual.to_numpy(
                    dtype=float
                )

                result_metrics = metrics(
                    actual_values,
                    predicted
                )

                # Store each lead's forecast error.
                # These errors are used to estimate prediction intervals.
                for lead in range(horizon):

                    rows.append({
                        "origin": train.index[-1],
                        "horizon_months": horizon,
                        "lead_month": lead + 1,
                        "model": model_name,
                        "actual": actual_values[lead],
                        "forecast": predicted[lead],
                        "error": (
                            actual_values[lead] - predicted[lead]
                        ),
                        **result_metrics
                    })

    return pd.DataFrame(rows)


# ---------------------------------------------------------
# 8. FINAL 12-MONTH HOLDOUT EVALUATION
# ---------------------------------------------------------

def final_holdout_evaluation(series):

    if len(series) <= TEST_MONTHS + 2 * SEASONAL_PERIOD:

        raise ValueError(
            "Not enough observations for the holdout evaluation."
        )

    train = series.iloc[:-TEST_MONTHS]
    test = series.iloc[-TEST_MONTHS:]

    predictions = {
        "Seasonal Naive": seasonal_naive_forecast(
            train, len(test)
        )
    }

    for model_name in ["ETS", "SARIMA"]:

        predictions[model_name] = fit_forecast(
            model_name,
            train,
            len(test)
        )

        predictions[model_name].index = test.index

    score_rows = []

    for model_name, prediction in predictions.items():

        score_rows.append({
            "model": model_name,
            **metrics(test, prediction)
        })

    scores = (
        pd.DataFrame(score_rows)
        .sort_values("RMSE")
    )

    scores.to_csv(
        OUT_DIR / "holdout_model_metrics.csv",
        index=False
    )

    pred_frame = pd.DataFrame({
        "actual": test
    })

    for model_name, prediction in predictions.items():
        pred_frame[model_name] = prediction

    pred_frame.to_csv(
        OUT_DIR / "holdout_predictions.csv"
    )

    fig, ax = plt.subplots(figsize=(13, 5))

    ax.plot(
        train.index[-24:],
        train.iloc[-24:],
        label="Training (last 24 months)"
    )

    ax.plot(
        test.index,
        test,
        marker="o",
        label="Actual"
    )

    for model_name, prediction in predictions.items():

        ax.plot(
            prediction.index,
            prediction,
            marker="o",
            label=model_name
        )

    ax.set(
        title="12-Month Holdout: Actual vs Forecast",
        xlabel="Month",
        ylabel="Active businesses"
    )

    ax.legend()
    ax.grid(True, alpha=0.3)

    fig.tight_layout()

    fig.savefig(
        FIG_DIR / "forecast_model_comparison.png",
        dpi=200
    )

    plt.close(fig)

    return train, test, predictions, scores


# ---------------------------------------------------------
# 9. FUTURE FORECASTS AND PREDICTION INTERVALS
# ---------------------------------------------------------

def future_forecasts(series, best_models, rolling):

    """
    Generate forecasts separately for 1, 3 and 6 months.

    Empirical 95% prediction intervals are calculated from
    historical rolling-origin forecast errors for the same
    model and forecast lead.

    These intervals are empirical estimates, not guaranteed
    statistical coverage intervals.
    """

    rows = []

    for horizon in FORECAST_HORIZONS:

        model_name = best_models[horizon]

        if model_name == "Seasonal Naive":

            prediction = seasonal_naive_forecast(
                series, horizon
            )

        else:

            prediction = fit_forecast(
                model_name,
                series,
                horizon
            )

            prediction.index = pd.date_range(
                series.index[-1] + pd.offsets.MonthBegin(1),
                periods=horizon,
                freq="MS"
            )

        forecast_value = float(
            prediction.iloc[-1]
        )

        forecast_date = prediction.index[-1]

        # Use validation errors from the matching horizon
        # and matching forecast lead.
        errors = rolling.loc[
            (rolling["model"] == model_name)
            & (rolling["horizon_months"] == horizon)
            & (rolling["lead_month"] == horizon),
            "error"
        ].dropna()

        if len(errors) >= 10:

            lower_error = errors.quantile(0.025)
            upper_error = errors.quantile(0.975)

            lower_bound = max(
                0,
                forecast_value + lower_error
            )

            upper_bound = max(
                lower_bound,
                forecast_value + upper_error
            )

            interval_method = "Empirical 95% error-based interval"

        else:

            lower_bound = np.nan
            upper_bound = np.nan

            interval_method = "Insufficient validation errors"

        rows.append({
            "forecast_month": forecast_date,
            "horizon_months": horizon,
            "model": model_name,
            "forecast_active_businesses": forecast_value,
            "lower_95": lower_bound,
            "upper_95": upper_bound,
            "interval_method": interval_method,
            "training_data_through": series.index[-1]
        })

    result = pd.DataFrame(rows)

    result.to_csv(
        OUT_DIR / "future_active_business_forecasts.csv",
        index=False
    )

    # Forecast visualization
    fig, ax = plt.subplots(figsize=(13, 5))

    ax.plot(
        series.index[-24:],
        series.iloc[-24:],
        label="Historical (last 24 months)"
    )

    for _, row in result.iterrows():

        ax.errorbar(
            row["forecast_month"],
            row["forecast_active_businesses"],
            yerr=[
                [
                    row["forecast_active_businesses"]
                    - row["lower_95"]
                ],
                [
                    row["upper_95"]
                    - row["forecast_active_businesses"]
                ]
            ] if pd.notna(row["lower_95"]) else None,
            fmt="o",
            capsize=4,
            label=(
                f'{row["horizon_months"]}-month: '
                f'{row["model"]}'
            )
        )

    ax.set(
        title=(
            "Future Active-Business Forecasts "
            "(Data Through June 2026)"
        ),
        xlabel="Month",
        ylabel="Active businesses"
    )

    ax.legend()
    ax.grid(True, alpha=0.3)

    fig.tight_layout()

    fig.savefig(
        FIG_DIR / "active_business_forecast.png",
        dpi=200
    )

    plt.close(fig)

    return result


# ---------------------------------------------------------
# 10. MAIN EXECUTION
# ---------------------------------------------------------

def main():

    df, source = load_source()

    series, selected, status = prepare_monthly_series(df)

    print(
        "\nForecasting training data ends on:",
        series.index.max().strftime("%B %Y")
    )

    plot_history(series)

    seasonal_analysis(series)

    # Reserve the final 12 months exclusively for holdout evaluation.
    # Rolling-origin validation uses only the earlier development period.
    development_series = series.iloc[:-TEST_MONTHS]

    rolling = rolling_origin_validation(
        development_series,
        horizons=FORECAST_HORIZONS,
        min_train=MIN_TRAIN
    )

    rolling.to_csv(
        OUT_DIR / "rolling_origin_validation.csv",
        index=False
    )

    if rolling.empty:
        raise ValueError(
            "Rolling-origin validation produced no results."
        )

    rolling_summary = (
        rolling.groupby(
            ["horizon_months", "model"]
        )[["MAE", "RMSE", "sMAPE_pct"]]
        .mean()
        .reset_index()
        .sort_values(
            ["horizon_months", "RMSE"]
        )
    )

    rolling_summary.to_csv(
        OUT_DIR / "rolling_validation_summary.csv",
        index=False
    )

    print("\nRolling-origin validation summary:")
    print(rolling_summary.to_string(index=False))

    # Final 12-month holdout comparison.
    train, test, predictions, holdout_scores = (
        final_holdout_evaluation(series)
    )

    print("\nFinal 12-month holdout scores:")
    print(holdout_scores.to_string(index=False))

    # Select the best model separately for each horizon.
    selection = (
        rolling.groupby(
            ["horizon_months", "model"]
        )["RMSE"]
        .mean()
        .reset_index()
    )

    best_models = {}

    for horizon in FORECAST_HORIZONS:

        horizon_results = selection[
            selection["horizon_months"] == horizon
        ]

        if horizon_results.empty:
            raise ValueError(
                f"No validation results for {horizon}-month horizon."
            )

        best_model = (
            horizon_results
            .sort_values("RMSE")
            .iloc[0]["model"]
        )

        best_models[horizon] = best_model

    print("\nSelected models by forecast horizon:")

    for horizon, model_name in best_models.items():

        print(
            f"{horizon}-month forecast: {model_name}"
        )

    # Future forecasts use all available observations
    # through June 2026.
    future = future_forecasts(
        series,
        best_models,
        rolling
    )

    print("\nFuture forecasts:")
    print(future.to_string(index=False))

    print(
        "\nForecasts are based on data available through "
        f"{series.index.max():%B %Y}."
    )

    print(
        "\nOutputs saved under outputs/forecasting "
        "and docs/figures."
    )

    print(f"Input used: {source}")


if __name__ == "__main__":
    main()
