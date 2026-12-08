
import os
from pathlib import Path
import pandas as pd

# --------------------------------------------------
# CUSTOMER RECOVERY PRIORITY ENGINE
# --------------------------------------------------

print("=" * 60)
print("EXPLAINABLE CUSTOMER RECOVERY PRIORITY ENGINE")
print("=" * 60)

BASE_DIR = Path(__file__).resolve().parent.parent
DEMO_MODE = os.getenv("DEMO_MODE", "0") == "1"

OUTPUT_DIR = (
    BASE_DIR / "demo_data" / "outputs"
    if DEMO_MODE
    else BASE_DIR / "outputs"
)
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

INPUT_FILE = str(OUTPUT_DIR / "customer_segments.csv")
OUTPUT_FILE = str(OUTPUT_DIR / "customer_recovery_priority.csv")
SUMMARY_FILE = str(OUTPUT_DIR / "recovery_priority_summary.csv")

if not os.path.exists(INPUT_FILE):
    raise FileNotFoundError(
        f"Input file not found: {INPUT_FILE}. "
        "Run customer_segmentation.py first."
    )

print("\nLoading customer RFM data...")

df = pd.read_csv(INPUT_FILE)

required_columns = [
    "customer_id", "recency", "frequency", "monetary"
]

missing = [col for col in required_columns if col not in df.columns]

if missing:
    raise ValueError(f"Missing required columns: {missing}")

df = df.dropna(subset=required_columns).copy()

# --------------------------------------------------
# COMPONENT SCORES
# Percentile ranking gives each customer a relative
# score compared with other customers in this dataset.
# --------------------------------------------------

print("Calculating priority component scores...")

df["recency_score"] = (
    df["recency"].rank(pct=True) * 100
)

df["monetary_score"] = (
    df["monetary"].rank(pct=True) * 100
)

df["frequency_score"] = (
    df["frequency"].rank(pct=True) * 100
)

# --------------------------------------------------
# WEIGHTED PRIORITY SCORE
# --------------------------------------------------

df["priority_score"] = (
    df["recency_score"] * 0.40
    + df["monetary_score"] * 0.35
    + df["frequency_score"] * 0.25
).round(2)

# --------------------------------------------------
# PRIORITY CLASSIFICATION
# --------------------------------------------------

def assign_priority(score):
    if score >= 70:
        return "High"
    elif score >= 40:
        return "Medium"
    return "Low"


df["priority"] = df["priority_score"].apply(assign_priority)

# --------------------------------------------------
# EXPLAINABLE BUSINESS REASONS
# --------------------------------------------------

def generate_reasons(row):
    reasons = []

    if row["recency_score"] >= 70:
        reasons.append("Long time since last purchase")

    if row["monetary_score"] >= 70:
        reasons.append("High historical spending")

    if row["frequency_score"] >= 70:
        reasons.append("Strong previous purchase frequency")

    if not reasons:
        reasons.append("No standout historical engagement signal")

    return " | ".join(reasons)


df["priority_reasons"] = df.apply(generate_reasons, axis=1)

# --------------------------------------------------
# SORT AND SAVE CUSTOMER RESULTS
# --------------------------------------------------

df = df.sort_values(
    "priority_score",
    ascending=False
)

output_columns = [
    "customer_id",
    "recency",
    "frequency",
    "monetary",
    "recency_score",
    "monetary_score",
    "frequency_score",
    "priority_score",
    "priority",
    "priority_reasons"
]

df[output_columns].to_csv(OUTPUT_FILE, index=False)

# --------------------------------------------------
# PRIORITY SUMMARY
# --------------------------------------------------

summary = (
    df.groupby("priority", as_index=False)
    .agg(
        customers=("customer_id", "nunique"),
        avg_priority_score=("priority_score", "mean"),
        avg_recency=("recency", "mean"),
        avg_frequency=("frequency", "mean"),
        avg_monetary=("monetary", "mean")
    )
)

priority_order = ["High", "Medium", "Low"]

summary["priority"] = pd.Categorical(
    summary["priority"],
    categories=priority_order,
    ordered=True
)

summary = summary.sort_values("priority")

summary["priority"] = summary["priority"].astype(str)

summary.to_csv(SUMMARY_FILE, index=False)

# --------------------------------------------------
# RESULTS
# --------------------------------------------------

print("\nPRIORITY DISTRIBUTION")
print(
    df["priority"]
    .value_counts()
    .reindex(priority_order, fill_value=0)
    .to_string()
)

print("\nPRIORITY SUMMARY")
print(summary.to_string(index=False))

print("\nTOP 10 HIGH-PRIORITY CUSTOMERS")
print(
    df[output_columns]
    .head(10)
    .to_string(index=False)
)

print("\nOUTPUT FILES SAVED:")
print(os.path.abspath(OUTPUT_FILE))
print(os.path.abspath(SUMMARY_FILE))

print("\nSUCCESS: RECOVERY PRIORITY ENGINE COMPLETE!")
