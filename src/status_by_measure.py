
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA_FILE = ROOT / "data" / "raw" / "33100270.csv"
OUTPUT_DIR = ROOT / "data" / "processed"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

print("Loading data...")
df = pd.read_csv(DATA_FILE, low_memory=False)

# Summarize values and status codes for each business measure
summary = (
    df.groupby(["Business dynamics measure", "STATUS"], dropna=False)
    .agg(
        record_count=("VALUE", "size"),
        missing_values=("VALUE", lambda s: s.isna().sum()),
        numeric_values=("VALUE", lambda s: pd.to_numeric(
            s, errors="coerce"
        ).notna().sum()),
    )
    .reset_index()
)

summary.to_csv(
    OUTPUT_DIR / "status_by_business_measure.csv",
    index=False
)

print(summary.to_string(index=False))
print("\nReport saved to data/processed/status_by_business_measure.csv")
