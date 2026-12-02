
import pandas as pd

file_path = "data/raw/india_ecommerce_orders_returns.csv"
df = pd.read_csv(file_path, low_memory=False)

print("\n========== BUSINESS DATA PROFILE ==========")

# Unique entities
print("\n1. UNIQUE COUNTS")
for col in ["order_id", "customer_id", "product_id", "seller_id"]:
    print(f"{col}: {df[col].nunique():,}")

# Order status
print("\n2. ORDER STATUS")
print(df["order_status"].value_counts(dropna=False))

# Payment methods
print("\n3. PAYMENT METHODS")
print(df["payment_method"].value_counts())

# Returns
print("\n4. RETURN ANALYSIS")
print("Returned item rows:", df["is_returned"].sum())
print("Return reasons:")
print(df["return_reason"].value_counts())

# Categories
print("\n5. TOP PRODUCT CATEGORIES")
print(df["category"].value_counts().head(10))

# Date range
print("\n6. DATE RANGE")
dates = pd.to_datetime(df["order_datetime"], errors="coerce")
print("First order:", dates.min())
print("Last order:", dates.max())

# Check order-level repeated values
print("\n7. ORDER-LEVEL CONSISTENCY")
for col in ["order_value", "amount_paid"]:
    inconsistent = (df.groupby("order_id")[col].nunique() > 1).sum()
    print(f"{col} inconsistent orders: {inconsistent:,}")

# Duplicate item keys
print("\n8. DUPLICATE ORDER ITEM KEYS")
print(df.duplicated(["order_id", "order_item_id"]).sum())

print("\n========== PROFILE COMPLETE ==========")
