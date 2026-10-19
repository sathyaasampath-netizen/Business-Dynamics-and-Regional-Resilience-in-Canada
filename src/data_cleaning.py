
from pathlib import Path
import pandas as pd

# --------------------------------------------------
# DAMO 699: Business Dynamics Data Quality Checks
# --------------------------------------------------

ROOT = Path(__file__).resolve().parents[1]
RAW_FILE = ROOT / "data" / "raw" / "33100270.csv"
OUTPUT_DIR = ROOT / "data" / "processed"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

print("=" * 65)
print("DAMO 699 - DATA QUALITY CHECK")
print("=" * 65)

if not RAW_FILE.exists():
    raise FileNotFoundError(
        f"CSV file not found: {RAW_FILE}\n"
        "Check that 33100270.csv is inside data/raw/."
    )

print("\nLoading original CSV...")
df = pd.read_csv(RAW_FILE, low_memory=False)

print(f"Rows: {len(df):,}")
print(f"Columns: {len(df.columns)}")

# 1. Check required columns
required_columns = [
    "REF_DATE",
    "GEO",
    "Industry",
    "Business dynamics measure",
    "VALUE",
    "STATUS",
]

missing_columns = [
    col for col in required_columns if col not in df.columns
]

if missing_columns:
    raise ValueError(f"Required columns missing: {missing_columns}")

# 2. Column-level missingness
missing_report = pd.DataFrame({
    "column": df.columns,
    "missing_count": [df[c].isna().sum() for c in df.columns],
    "missing_percent": [
        round(df[c].isna().mean() * 100, 2)
        for c in df.columns
    ],
})

missing_report.to_csv(
    OUTPUT_DIR / "missing_values_report.csv",
    index=False
)

print("\nMissing values:")
print(missing_report.to_string(index=False))

# 3. Parse dates and values for diagnostics only
parsed_dates = pd.to_datetime(df["REF_DATE"], errors="coerce")
parsed_values = pd.to_numeric(df["VALUE"], errors="coerce")

date_report = pd.DataFrame([{
    "earliest_date": parsed_dates.min(),
    "latest_date": parsed_dates.max(),
    "invalid_date_count": int(parsed_dates.isna().sum()),
}])

date_report.to_csv(
    OUTPUT_DIR / "date_quality_report.csv",
    index=False
)

# A blank VALUE is not automatically a parsing error.
blank_value = df["VALUE"].isna()

# Nonblank values that fail numeric conversion
value_as_text = df["VALUE"].astype("string").str.strip()
nonblank_value = (
    df["VALUE"].notna()
    & value_as_text.ne("")
)
invalid_numeric = nonblank_value & parsed_values.isna()

print("\nDate coverage:")
print(f"Earliest: {parsed_dates.min()}")
print(f"Latest:   {parsed_dates.max()}")
print(f"Invalid dates: {parsed_dates.isna().sum():,}")

print("\nVALUE diagnostics:")
print(f"Blank/missing values: {blank_value.sum():,}")
print(f"Nonblank, nonnumeric values: {invalid_numeric.sum():,}")
print(f"Valid numeric values: {parsed_values.notna().sum():,}")
print(f"Negative numeric values: {(parsed_values < 0).sum():,}")
print(f"Zero numeric values: {(parsed_values == 0).sum():,}")

# 4. Check exact duplicates
duplicate_count = int(df.duplicated().sum())

print(f"\nExact duplicate rows: {duplicate_count:,}")

# 5. Category summaries
for column in [
    "GEO",
    "Industry",
    "Business dynamics measure",
    "UOM",
    "STATUS",
]:
    if column in df.columns:
        counts = (
            df[column]
            .value_counts(dropna=False)
            .rename_axis(column)
            .reset_index(name="record_count")
        )

        safe_name = (
            column.lower()
            .replace(" ", "_")
            .replace("/", "_")
        )

        counts.to_csv(
            OUTPUT_DIR / f"{safe_name}_counts.csv",
            index=False
        )

        print(f"\n{column}: {df[column].nunique(dropna=True)} unique values")

# 6. VALUE availability by status
status_value_report = (
    df.assign(
        value_is_missing=df["VALUE"].isna(),
        value_is_numeric=parsed_values.notna(),
    )
    .groupby("STATUS", dropna=False)
    .agg(
        record_count=("VALUE", "size"),
        missing_value_count=("value_is_missing", "sum"),
        numeric_value_count=("value_is_numeric", "sum"),
    )
    .reset_index()
)

status_value_report.to_csv(
    OUTPUT_DIR / "status_value_report.csv",
    index=False
)

# 7. Check key combinations for duplicates
key_columns = [
    "REF_DATE",
    "GEO",
    "Industry",
    "Business dynamics measure",
]

key_duplicate_count = int(
    df.duplicated(subset=key_columns).sum()
)

print(
    "\nDuplicate rows using date/geography/industry/measure "
    f"keys: {key_duplicate_count:,}"
)

# 8. Save a compact summary
summary = pd.DataFrame([{
    "row_count": len(df),
    "column_count": len(df.columns),
    "exact_duplicate_rows": duplicate_count,
    "key_duplicate_rows": key_duplicate_count,
    "invalid_dates": int(parsed_dates.isna().sum()),
    "missing_values_in_VALUE": int(blank_value.sum()),
    "nonblank_nonnumeric_VALUES": int(invalid_numeric.sum()),
    "numeric_VALUES": int(parsed_values.notna().sum()),
    "negative_numeric_VALUES": int((parsed_values < 0).sum()),
    "zero_numeric_VALUES": int((parsed_values == 0).sum()),
}])

summary.to_csv(
    OUTPUT_DIR / "data_quality_summary.csv",
    index=False
)

print("\nReports saved to:")
print(OUTPUT_DIR)

print("\nIMPORTANT:")
print("- The original CSV was not modified.")
print("- Missing values were not replaced with zero.")
print("- No rows were deleted.")
print("- Review STATUS definitions before analysis.")
print("\nData quality checks completed.")

# --------------------------------------------------
# 9. Create a preliminary cleaned analytical dataset
# --------------------------------------------------

# Make a copy; never modify the original CSV.
clean_df = df.copy()

# Parse dates and numeric values into appropriate types.
clean_df["REF_DATE"] = pd.to_datetime(
    clean_df["REF_DATE"],
    errors="coerce"
)

clean_df["VALUE"] = pd.to_numeric(
    clean_df["VALUE"],
    errors="coerce"
)

# Keep rows with valid dates.
# Do not drop rows just because VALUE is missing.
clean_df = clean_df.loc[
    clean_df["REF_DATE"].notna()
].copy()

# Save the preliminary cleaned dataset.
# Missing values and STATUS codes are preserved.
cleaned_file = OUTPUT_DIR / "business_dynamics_cleaned.csv"

clean_df.to_csv(cleaned_file, index=False)

print("\nPreliminary cleaned dataset saved to:")
print(cleaned_file)
print(f"Rows retained: {len(clean_df):,}")
print("Missing VALUE entries were not replaced with zero.")
print("STATUS codes were retained for further review.")
