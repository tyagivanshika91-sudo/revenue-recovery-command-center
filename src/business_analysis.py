
import pandas as pd

# Load cleaned datasets
orders = pd.read_csv(
    "data/processed/orders_clean.csv",
    low_memory=False
)

items = pd.read_csv(
    "data/processed/order_items_clean.csv",
    low_memory=False
)

print("\n========== REVENUE RECOVERY BUSINESS ANALYSIS ==========")

# 1. Overall Business KPIs
print("\n1. OVERALL BUSINESS KPIs")
print("Total Orders:", orders["order_id"].nunique())
print("Total Customers:", orders["customer_id"].nunique())
print("Total Order Value:", round(orders["order_value"].sum(), 2))
print("Total Amount Paid:", round(orders["amount_paid"].sum(), 2))
print("Total Refunds:", round(items["refund_amount"].sum(), 2))

# 2. Order Status
print("\n2. ORDER STATUS DISTRIBUTION")
print(orders["order_status"].value_counts(dropna=False))

# 3. Payment Methods
print("\n3. PAYMENT METHOD DISTRIBUTION")
print(orders["payment_method"].value_counts(dropna=False))

# 4. Return Analysis
print("\n4. RETURN ANALYSIS")
print("Returned Items:", items["is_returned"].sum())

print("\nReturn Reasons:")
print(items["return_reason"].value_counts().head(10))

# 5. Refunds by Category
print("\n5. REFUNDS BY CATEGORY")
refunds = (
    items.groupby("category")["refund_amount"]
    .sum()
    .sort_values(ascending=False)
)
print(refunds)

# 6. Delivery Performance
print("\n6. DELIVERY PERFORMANCE")

late_delivery_rate = orders["is_late_delivery"].mean() * 100

print("Late Delivery Rate (%):", round(late_delivery_rate, 2))

# 7. Cancellation Analysis
print("\n7. CANCELLATION REASONS")
print(orders["cancel_reason"].value_counts().head(10))

print("\n========== ANALYSIS COMPLETE ==========")
