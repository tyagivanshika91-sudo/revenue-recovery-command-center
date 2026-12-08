
from pathlib import Path
import numpy as np
import pandas as pd

# Reproducible demo data. No original Kaggle records are used.
SEED = 42
rng = np.random.default_rng(SEED)

ROOT = Path(__file__).resolve().parent.parent
OUTPUT_DIR = ROOT / "demo_data" / "processed"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

START_DATE = pd.Timestamp("2024-01-01")
END_DATE = pd.Timestamp("2026-09-30")

N_CUSTOMERS = 2000
N_ORDERS = 5000

regions = {
    "North": ["Delhi", "Jaipur", "Lucknow", "Chandigarh"],
    "South": ["Bengaluru", "Chennai", "Hyderabad", "Kochi"],
    "West": ["Mumbai", "Pune", "Ahmedabad", "Surat"],
    "East": ["Kolkata", "Patna", "Bhubaneswar", "Ranchi"],
}

categories = {
    "Electronics": ["Mobiles", "Accessories", "Computers"],
    "Fashion": ["Clothing", "Footwear", "Bags"],
    "Home": ["Kitchen", "Furniture", "Decor"],
    "Beauty": ["Skincare", "Makeup", "Personal Care"],
    "Grocery": ["Food", "Beverages", "Household"],
}

genders = ["Female", "Male", "Other"]
devices = ["Android", "iOS", "Desktop", "Mobile Web"]
payments = ["UPI", "Credit Card", "Debit Card", "COD", "Net Banking"]
couriers = ["Delhivery", "Blue Dart", "Ekart", "XpressBees"]
statuses = ["delivered", "shipped", "processing", "cancelled", "rto"]
return_reasons = [
    "Damaged product",
    "Wrong item",
    "Size issue",
    "Quality issue",
    "Changed mind",
]

# Create customer profiles independently of the source dataset.
customers = {}

city_records = [
    (region, city)
    for region, cities in regions.items()
    for city in cities
]

for i in range(N_CUSTOMERS):
    region, city = city_records[int(rng.integers(len(city_records)))]
    customers[f"DEMO-CUST-{i + 1:05d}"] = {
        "gender": str(rng.choice(genders, p=[0.48, 0.49, 0.03])),
        "age": int(rng.integers(18, 66)),
        "city": city,
        "state": {
            "Delhi": "Delhi", "Jaipur": "Rajasthan",
            "Lucknow": "Uttar Pradesh", "Chandigarh": "Chandigarh",
            "Bengaluru": "Karnataka", "Chennai": "Tamil Nadu",
            "Hyderabad": "Telangana", "Kochi": "Kerala",
            "Mumbai": "Maharashtra", "Pune": "Maharashtra",
            "Ahmedabad": "Gujarat", "Surat": "Gujarat",
            "Kolkata": "West Bengal", "Patna": "Bihar",
            "Bhubaneswar": "Odisha", "Ranchi": "Jharkhand",
        }[city],
        "region": region,
        "city_tier": str(rng.choice(["Tier 1", "Tier 2", "Tier 3"],
                                    p=[0.35, 0.40, 0.25])),
        "is_plus_member": bool(rng.random() < 0.30),
        "device": str(rng.choice(devices)),
        "payment_method": str(rng.choice(payments)),
    }

customer_ids = list(customers)

# Generate customer order histories over the demo period.
order_counts = rng.multinomial(
    N_ORDERS,
    np.full(N_CUSTOMERS, 1 / N_CUSTOMERS)
)

order_rows = []
item_rows = []
order_number = 0
item_number = 0

for customer_id, count in zip(customer_ids, order_counts):
    if count == 0:
        continue

    profile = customers[customer_id]
    first_date = START_DATE + pd.Timedelta(
        days=int(rng.integers(0, 700))
    )

    dates = sorted(
        first_date + pd.Timedelta(days=int(x))
        for x in rng.integers(0, 650, size=int(count))
    )

    for order_date in dates:
        if order_date > END_DATE:
            order_date = END_DATE - pd.Timedelta(
                days=int(rng.integers(0, 30))
            )

        order_number += 1
        order_id = f"DEMO-ORD-{order_number:06d}"

        order_status = str(rng.choice(
            statuses, p=[0.78, 0.08, 0.05, 0.05, 0.04]
        ))

        item_count = int(rng.integers(1, 4))
        order_items = []
        order_value = 0.0

        for _ in range(item_count):
            item_number += 1
            category = str(rng.choice(list(categories.keys())))
            sub_category = str(rng.choice(categories[category]))

            quantity = int(rng.integers(1, 4))
            mrp = round(float(rng.uniform(250, 12000)), 2)
            discount_pct = round(float(rng.uniform(0, 35)), 2)
            selling_price = round(mrp * (1 - discount_pct / 100), 2)
            item_total = round(selling_price * quantity, 2)
            order_value += item_total

            is_returned = (
                order_status == "delivered" and rng.random() < 0.14
            )

            item_status = (
                "returned" if is_returned else
                order_status
            )

            refund_amount = item_total if is_returned else 0.0

            item_rows.append({
                "order_id": order_id,
                "order_item_id": f"DEMO-ITEM-{item_number:07d}",
                "customer_id": customer_id,
                "product_id": f"DEMO-PROD-{int(rng.integers(1, 1800)):04d}",
                "category": category,
                "sub_category": sub_category,
                "brand": f"Demo Brand {int(rng.integers(1, 31)):02d}",
                "seller_id": f"DEMO-SELLER-{int(rng.integers(1, 101)):03d}",
                "quantity": quantity,
                "mrp": mrp,
                "discount_pct": discount_pct,
                "selling_price": selling_price,
                "item_total": item_total,
                "item_status": item_status,
                "is_returned": bool(is_returned),
                "review_rating": (
                    int(rng.integers(1, 6))
                    if order_status == "delivered" else np.nan
                ),
                "return_reason": (
                    str(rng.choice(return_reasons))
                    if is_returned else None
                ),
                "refund_mode": (
                    str(rng.choice(["Original Payment", "Wallet"]))
                    if is_returned else None
                ),
                "refund_amount": round(refund_amount, 2),
                "return_requested_date": (
                    order_date + pd.Timedelta(days=int(rng.integers(1, 15)))
                    if is_returned else pd.NaT
                ),
            })

        shipping_fee = round(float(rng.choice([0, 40, 60, 80])), 2)
        cod_fee = 25.0 if profile["payment_method"] == "COD" else 0.0
        coupon_discount = round(
            order_value * float(rng.choice([0, 0.05, 0.10, 0.15])),
            2
        )

        amount_paid = (
            max(0, order_value - coupon_discount + shipping_fee + cod_fee)
            if order_status not in ["cancelled", "rto"] else 0.0
        )

        shipped_date = (
            order_date + pd.Timedelta(days=int(rng.integers(1, 4)))
            if order_status in ["shipped", "delivered", "rto"] else pd.NaT
        )

        delivered_date = (
            shipped_date + pd.Timedelta(days=int(rng.integers(1, 8)))
            if order_status == "delivered" else pd.NaT
        )

        actual_days = (
            (delivered_date - order_date).days
            if pd.notna(delivered_date) else np.nan
        )
        promised_days = int(rng.integers(2, 7))

        order_rows.append({
            "order_id": order_id,
            "order_datetime": order_date,
            "customer_id": customer_id,
            **profile,
            "sale_event": str(rng.choice(
                ["Regular", "Festival Sale", "Flash Sale"],
                p=[0.65, 0.25, 0.10]
            )),
            "coupon_used": bool(coupon_discount > 0),
            "coupon_discount": coupon_discount,
            "shipping_fee": shipping_fee,
            "cod_fee": cod_fee,
            "items_count": item_count,
            "order_value": round(order_value, 2),
            "amount_paid": round(amount_paid, 2),
            "courier_partner": str(rng.choice(couriers)),
            "promised_delivery_days": promised_days,
            "shipped_datetime": shipped_date,
            "delivered_datetime": delivered_date,
            "actual_delivery_days": actual_days,
            "is_late_delivery": (
                bool(actual_days > promised_days)
                if pd.notna(actual_days) else False
            ),
            "order_status": order_status,
            "cancel_reason": (
                str(rng.choice(["Payment issue", "Customer cancelled",
                                "Stock unavailable"]))
                if order_status == "cancelled" else None
            ),
        })

orders = pd.DataFrame(order_rows)
items = pd.DataFrame(item_rows)

orders.to_csv(OUTPUT_DIR / "orders_clean.csv", index=False)
items.to_csv(OUTPUT_DIR / "order_items_clean.csv", index=False)

print("SUCCESS: Synthetic demo data generated.")
print(f"Orders: {len(orders):,}")
print(f"Customers: {orders['customer_id'].nunique():,}")
print(f"Order items: {len(items):,}")
print(f"Date range: {orders['order_datetime'].min()} to "
      f"{orders['order_datetime'].max()}")
print(f"Saved to: {OUTPUT_DIR}")
print("NOTICE: These records are independently generated demo data.")
