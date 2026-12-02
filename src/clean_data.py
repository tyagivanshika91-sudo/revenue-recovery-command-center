
import pandas as pd
from pathlib import Path

# Load raw dataset
input_file = "data/raw/india_ecommerce_orders_returns.csv"
df = pd.read_csv(input_file, low_memory=False)

print("Starting data cleaning...")
print("Original rows:", len(df))

# Convert date columns
date_columns = [
    "order_datetime",
    "signup_date",
    "shipped_datetime",
    "delivered_datetime",
    "return_requested_date"
]

for col in date_columns:
    df[col] = pd.to_datetime(df[col], errors="coerce")

# Check whether order-level fields are consistent
order_columns = [
    "order_datetime",
    "customer_id",
    "payment_method",
    "order_value",
    "amount_paid",
    "shipping_fee",
    "cod_fee",
    "items_count",
    "order_status"
]

print("\nChecking order-level consistency:")
for col in order_columns:
    conflicts = (df.groupby("order_id")[col].nunique(dropna=False) > 1).sum()
    print(f"{col}: {conflicts:,} inconsistent orders")

# Create one-row-per-order dataset
orders = (
    df.sort_values(["order_id", "order_item_id"])
      .drop_duplicates(subset="order_id", keep="first")
      .copy()
)

# Save both datasets
Path("data/processed").mkdir(parents=True, exist_ok=True)

orders.to_csv("data/processed/orders_clean.csv", index=False)
df.to_csv("data/processed/order_items_clean.csv", index=False)

print("\nCleaning complete!")
print("Unique orders:", len(orders))
print("Order item rows:", len(df))
print("\nFiles saved in data/processed/")
