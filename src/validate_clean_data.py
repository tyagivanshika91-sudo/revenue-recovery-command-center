
import pandas as pd

orders = pd.read_csv("data/processed/orders_clean.csv")
items = pd.read_csv("data/processed/order_items_clean.csv")

print("\n========== CLEAN DATA VALIDATION ==========")

print("\n1. DATASET SHAPES")
print("Orders:", orders.shape)
print("Order Items:", items.shape)

print("\n2. UNIQUE ORDER CHECK")
print("Order rows:", len(orders))
print("Unique order IDs:", orders["order_id"].nunique())
print("Duplicate order IDs:", orders["order_id"].duplicated().sum())

print("\n3. ITEM KEY CHECK")
print("Duplicate order-item keys:",
      items.duplicated(["order_id", "order_item_id"]).sum())

print("\n4. MISSING VALUES")
print("Orders missing order_id:", orders["order_id"].isna().sum())
print("Items missing order_id:", items["order_id"].isna().sum())

print("\n5. REVENUE SUMMARY")
print("Total order value:", orders["order_value"].sum())
print("Total amount paid:", orders["amount_paid"].sum())
print("Total refund amount:", items["refund_amount"].sum())

print("\n========== VALIDATION COMPLETE ==========")
