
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


def load_source():
    """Load the team's processed data when available; otherwise use raw StatsCan CSV."""
    source = CLEAN_PATH if CLEAN_PATH.exists() else RAW_PATH
    if not source.exists():
        raise FileNotFoundError(
            f"Could not find {CLEAN_PATH} or {RAW_PATH}. "
            "Place the shared CSV in data/processed or the original CSV in data/raw."
        )
    print(f"Loading: {source}")
    df = pd.read_csv(source, low_memory=False)
    required = {"REF_DATE", "GEO", "Industry", "Business dynamics measure", "VALUE"}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"Input file is missing required columns: {sorted(missing)}")
    return df, source


def prepare_monthly_series(df):
    """Filter one consistent national series and preserve missing/suppressed values."""
    selected = df[
        (df["GEO"].astype(str).str.strip() == TARGET_GEO)
        & (df["Industry"].astype(str).str.strip() == TARGET_INDUSTRY)
        & (df["Business dynamics measure"].astype(str).str.strip() == TARGET_MEASURE)
    ].copy()

    if selected.empty:
        raise ValueError(
            "No rows matched the requested series. Check exact GEO, Industry and measure labels."
        )

    selected["REF_DATE"] = pd.to_datetime(selected["REF_DATE"], errors="coerce")
    selected["VALUE"] = pd.to_numeric(selected["VALUE"], errors="coerce")
    selected = selected.dropna(subset=["REF_DATE"]).sort_values("REF_DATE")

    duplicates = selected["REF_DATE"].duplicated().sum()
    if duplicates:
        raise ValueError(f"Found {duplicates} duplicate monthly observations for the selected series.")

    # Keep all calendar months visible. Missing/suppressed values remain NaN; never turn them into zero.
    series = selected.set_index("REF_DATE")["VALUE"].asfreq("MS")
    status = None
    if "STATUS" in selected.columns:
        status = selected.set_index("REF_DATE")["STATUS"].reindex(series.index)

    print("\nSelected series")
    print(f"Geography: {TARGET_GEO}")
    print(f"Industry: {TARGET_INDUSTRY}")
    print(f"Measure: {TARGET_MEASURE}")
    print(f"Rows: {len(selected)}")
    print(f"Date range: {series.index.min().date()} to {series.index.max().date()}")
    print(f"Missing VALUE months: {series.isna().sum()}")
    if status is not None:
        print("Status counts:")
        print(status.fillna("(blank status)").value_counts(dropna=False).to_string())

    if series.isna().any():
        missing_dates = series[series.isna()].index.strftime("%Y-%m").tolist()
        raise ValueError(
            "The selected monthly series contains missing/suppressed values. "
            "Do not replace them with zero or silently interpolate. Investigate the "
            f"following months and apply the team's approved data-quality policy: {missing_dates}"
        )

    if (series < 0).any():
        raise ValueError("Negative active-business counts were found; investigate before modelling.")

    return series.astype(float), selected, status


def plot_history(series):
    fig, ax = plt.subplots(figsize=(13, 5))
    ax.plot(series.index, series.values, linewidth=1.5)
    ax.set(title="Monthly Active Businesses in Canada",
           xlabel="Month", ylabel="Number of active businesses")
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "active_business_history.png", dpi=200)
    plt.close(fig)


def seasonal_analysis(series):
    """Plot month-of-year profile and additive seasonal decomposition."""
    monthly_profile = series.groupby(series.index.month).mean()
    month_names = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
                   "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

    fig, ax = plt.subplots(figsize=(11, 4.5))
    ax.bar(month_names, monthly_profile.reindex(range(1, 13)).values)
    ax.set(title="Average Active Businesses by Calendar Month",
           xlabel="Calendar month", ylabel="Average active businesses")
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "active_business_month_of_year.png", dpi=200)
    plt.close(fig)

    if len(series) >= 2 * SEASONAL_PERIOD:
        decomposition = seasonal_decompose(
            series, model="additive", period=SEASONAL_PERIOD, extrapolate_trend="freq"
        )
        fig = decomposition.plot()
        fig.set_size_inches(13, 8)
        fig.tight_layout()
        fig.savefig(FIG_DIR / "active_business_seasonal_decomposition.png", dpi=200)
        plt.close(fig)


def seasonal_naive_forecast(history, steps):
    """Forecast each month using the value 12 months earlier."""
    if len(history) < SEASONAL_PERIOD:
        raise ValueError("At least 12 months are required for seasonal-naive forecasting.")
    vals = []
    for i in range(steps):
        vals.append(history.iloc[-SEASONAL_PERIOD + (i % SEASONAL_PERIOD)])
    return pd.Series(vals, index=pd.date_range(
        history.index[-1] + pd.offsets.MonthBegin(1), periods=steps, freq="MS"
    ))


def fit_forecast(model_name, train, steps):
    if model_name == "ETS":
        fit = ExponentialSmoothing(
            train, trend="add", seasonal="add",
            seasonal_periods=SEASONAL_PERIOD,
            initialization_method="estimated"
        ).fit(optimized=True)
        return fit.forecast(steps)

    if model_name == "SARIMA":
        fit = SARIMAX(
            train,
            order=(1, 1, 1),
            seasonal_order=(1, 1, 1, SEASONAL_PERIOD),
            enforce_stationarity=False,
            enforce_invertibility=False
        ).fit(disp=False)
        if not fit.mle_retvals.get("converged", True):
            print("Warning: SARIMA optimizer did not report convergence.")
        return fit.forecast(steps)

    raise ValueError(f"Unknown model: {model_name}")


def metrics(actual, predicted):
    actual = np.asarray(actual, dtype=float)
    predicted = np.asarray(predicted, dtype=float)
    mae = mean_absolute_error(actual, predicted)
    rmse = np.sqrt(mean_squared_error(actual, predicted))
    denom = np.abs(actual) + np.abs(predicted)
    smape = np.mean(2 * np.abs(actual - predicted) / np.maximum(denom, 1e-8)) * 100
    return {"MAE": mae, "RMSE": rmse, "sMAPE_pct": smape}


def rolling_origin_validation(series, horizon=3, min_train=60):
    """
    Expanding-window validation. At each origin, predict the next `horizon` months.
    Model settings are fixed in advance; this avoids tuning on the final holdout.
    """
    rows = []
    last_origin = len(series) - horizon
    origins = range(min_train, last_origin + 1, 3)  # evaluate every third month
    for origin in origins:
        train = series.iloc[:origin]
        actual = series.iloc[origin:origin + horizon]
        if len(actual) != horizon:
            continue

        forecasts = {
            "Seasonal Naive": seasonal_naive_forecast(train, horizon).to_numpy()
        }
        for name in ["ETS", "SARIMA"]:
            try:
                forecasts[name] = fit_forecast(name, train, horizon).to_numpy()
            except Exception as exc:
                print(f"Skipping {name} at origin {train.index[-1].date()}: {exc}")
                continue

        for name, pred in forecasts.items():
            m = metrics(actual, pred)
            rows.append({
                "origin": train.index[-1],
                "horizon_months": horizon,
                "model": name,
                **m
            })
    return pd.DataFrame(rows)


def final_holdout_evaluation(series):
    if len(series) <= TEST_MONTHS + 2 * SEASONAL_PERIOD:
        raise ValueError("Not enough observations for a 12-month holdout and seasonal models.")

    train = series.iloc[:-TEST_MONTHS]
    test = series.iloc[-TEST_MONTHS:]

    predictions = {
        "Seasonal Naive": seasonal_naive_forecast(train, len(test))
    }
    for name in ["ETS", "SARIMA"]:
        predictions[name] = fit_forecast(name, train, len(test))
        predictions[name].index = test.index

    score_rows = []
    for name, pred in predictions.items():
        score_rows.append({"model": name, **metrics(test, pred)})

    scores = pd.DataFrame(score_rows).sort_values("RMSE")
    scores.to_csv(OUT_DIR / "holdout_model_metrics.csv", index=False)

    pred_frame = pd.DataFrame({"actual": test})
    for name, pred in predictions.items():
        pred_frame[name] = pred
    pred_frame.to_csv(OUT_DIR / "holdout_predictions.csv")

    fig, ax = plt.subplots(figsize=(13, 5))
    ax.plot(train.index[-24:], train.iloc[-24:], label="Training (last 24 months)")
    ax.plot(test.index, test, marker="o", label="Actual")
    for name, pred in predictions.items():
        ax.plot(pred.index, pred, marker="o", label=name)
    ax.set(title="12-Month Holdout: Actual vs Forecast",
           xlabel="Month", ylabel="Active businesses")
    ax.legend()
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "forecast_model_comparison.png", dpi=200)
    plt.close(fig)

    return train, test, predictions, scores


def future_forecasts(series, model_name):
    """Refit selected model once and report the 1-, 3- and 6-month forecast points."""
    max_horizon = max(FORECAST_HORIZONS)
    if model_name == "Seasonal Naive":
        full_prediction = seasonal_naive_forecast(series, max_horizon)
    else:
        full_prediction = fit_forecast(model_name, series, max_horizon)
        full_prediction.index = pd.date_range(
            series.index[-1] + pd.offsets.MonthBegin(1),
            periods=max_horizon, freq="MS"
        )

    rows = []
    for horizon in FORECAST_HORIZONS:
        date = full_prediction.index[horizon - 1]
        value = full_prediction.iloc[horizon - 1]
        rows.append({
            "forecast_month": date,
            "horizon_months": horizon,
            "model": model_name,
            "forecast_active_businesses": value
        })
    result = pd.DataFrame(rows)
    result.to_csv(OUT_DIR / "future_active_business_forecasts.csv", index=False)

    fig, ax = plt.subplots(figsize=(13, 5))
    ax.plot(series.index[-24:], series.iloc[-24:], label="Historical (last 24 months)")
    ax.plot(result["forecast_month"], result["forecast_active_businesses"],
            marker="o", linestyle="--", label=f"{model_name} future forecast")
    ax.set(title=f"Future Active-Business Forecast – {model_name}",
           xlabel="Month", ylabel="Active businesses")
    ax.legend()
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "active_business_forecast.png", dpi=200)
    plt.close(fig)
    return result


def main():
    df, source = load_source()
    series, selected, status = prepare_monthly_series(df)
    plot_history(series)
    seasonal_analysis(series)

    # Rolling-origin validation compares models across multiple historical forecast origins.
    rolling = rolling_origin_validation(series, horizon=3, min_train=60)
    rolling.to_csv(OUT_DIR / "rolling_origin_validation.csv", index=False)
    if not rolling.empty:
        rolling_summary = (
            rolling.groupby("model")[["MAE", "RMSE", "sMAPE_pct"]]
            .mean().sort_values("RMSE")
        )
        rolling_summary.to_csv(OUT_DIR / "rolling_validation_summary.csv")
        print("\nRolling-origin validation summary (3-month horizon):")
        print(rolling_summary)

    train, test, predictions, holdout_scores = final_holdout_evaluation(series)
    print("\nFinal 12-month holdout scores:")
    print(holdout_scores.to_string(index=False))

    # Choose model by rolling validation RMSE when available; otherwise use holdout result.
    if not rolling.empty:
        selection = rolling.groupby("model")["RMSE"].mean().sort_values()
        best_model = selection.index[0]
    else:
        best_model = holdout_scores.iloc[0]["model"]

    print(f"\nSelected model for future forecasts: {best_model}")
    future = future_forecasts(series, best_model)
    print("\nFuture forecasts:")
    print(future.to_string(index=False))

    print("\nOutputs saved under outputs/forecasting and docs/figures.")
    print(f"Input used: {source}")


if __name__ == "__main__":
    main()
