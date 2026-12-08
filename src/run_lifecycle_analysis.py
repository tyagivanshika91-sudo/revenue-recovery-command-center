"""Generate reproducible customer lifecycle, return and cohort analysis outputs."""
from pathlib import Path
import json
import pandas as pd

from src.retention_analytics import (
    build_customer_lifecycle,
    build_churn_drivers,
    build_cohort_retention,
    build_cohort_revenue,
    summarize_returns,
)

BASE_DIR = Path(__file__).resolve().parent.parent
DEMO_MODE = __import__("os").getenv("DEMO_MODE", "0") == "1"

DATA_DIR = BASE_DIR / ("demo_data" if DEMO_MODE else "data") / "processed"
OUTPUT_DIR = (
    BASE_DIR / "demo_data" / "outputs"
    if DEMO_MODE
    else BASE_DIR / "outputs"
)
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def main():
    orders_file = DATA_DIR / "orders_clean.csv"
    items_file = DATA_DIR / "order_items_clean.csv"
    if not orders_file.exists() or not items_file.exists():
        raise FileNotFoundError(
            "Processed CSV files are missing. Run python src/clean_data.py first."
        )

    orders = pd.read_csv(orders_file, low_memory=False)
    items = pd.read_csv(items_file, low_memory=False)

    lifecycle, summary = build_customer_lifecycle(orders)
    drivers = build_churn_drivers(lifecycle)
    retention, cohort_sizes = build_cohort_retention(orders)
    cohort_revenue = build_cohort_revenue(orders)
    returns = summarize_returns(items)

    lifecycle.to_csv(OUTPUT_DIR / "customer_lifecycle.csv", index=False)
    drivers.to_csv(OUTPUT_DIR / "churn_driver_summary.csv", index=False)
    retention.to_csv(OUTPUT_DIR / "cohort_retention_matrix.csv")
    cohort_sizes.to_csv(OUTPUT_DIR / "cohort_sizes.csv", index=False)
    cohort_revenue.to_csv(OUTPUT_DIR / "cohort_revenue_matrix.csv")
    returns["reasons"].to_csv(OUTPUT_DIR / "returns_by_reason.csv", index=False)
    returns["category"].to_csv(OUTPUT_DIR / "returns_by_category.csv", index=False)
    returns["customer_patterns"].to_csv(
        OUTPUT_DIR / "customer_return_patterns.csv", index=False
    )

    serializable = {
        key: (value.isoformat() if hasattr(value, "isoformat") else value)
        for key, value in summary.items()
    }
    (OUTPUT_DIR / "lifecycle_summary.json").write_text(
        json.dumps(serializable, indent=2), encoding="utf-8"
    )

    print("CUSTOMER LIFECYCLE ANALYSIS COMPLETE")
    print(json.dumps(serializable, indent=2))
    print(f"\nOutputs saved to: {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
