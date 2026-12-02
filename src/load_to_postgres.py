
import pandas as pd
import psycopg2
from io import StringIO
from getpass import getpass
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent

ORDERS_FILE = BASE / "data" / "processed" / "orders_clean.csv"
ITEMS_FILE = BASE / "data" / "processed" / "order_items_clean.csv"

ORDERS_COLUMNS = [
    "order_id", "order_datetime", "customer_id", "gender", "age",
    "city", "state", "region", "city_tier", "signup_date",
    "is_plus_member", "sale_event", "device", "payment_method",
    "coupon_used", "coupon_discount", "shipping_fee", "cod_fee",
    "items_count", "order_value", "amount_paid", "courier_partner",
    "promised_delivery_days", "shipped_datetime", "delivered_datetime",
    "actual_delivery_days", "is_late_delivery", "order_status",
    "cancel_reason"
]

ITEMS_COLUMNS = [
    "order_id", "order_item_id", "product_id", "category",
    "sub_category", "brand", "is_size_based", "product_avg_rating",
    "product_rating_count", "seller_id", "seller_rating",
    "fulfilled_by", "quantity", "mrp", "discount_pct",
    "selling_price", "item_total", "item_status", "is_returned",
    "review_rating", "return_id", "return_requested_date",
    "days_to_return", "return_reason", "return_status",
    "refund_mode", "refund_amount", "refund_days"
]

BOOLEAN_COLUMNS = {
    "is_plus_member", "coupon_used", "is_size_based",
    "is_returned", "is_late_delivery"
}

INTEGER_COLUMNS = {
    "age", "items_count", "promised_delivery_days",
    "order_item_id", "product_rating_count", "quantity",
    "days_to_return", "refund_days"
}


def to_boolean(value):
    if pd.isna(value):
        return None

    value = str(value).strip().lower()

    if value in ("true", "1", "1.0", "t", "yes"):
        return True

    if value in ("false", "0", "0.0", "f", "no"):
        return False

    raise ValueError(f"Unexpected Boolean value: {value}")


def load_csv(cursor, file_path, table, columns):
    total = 0

    for chunk in pd.read_csv(
        file_path,
        usecols=columns,
        chunksize=10000
    ):
        chunk = chunk[columns].copy()

        for col in BOOLEAN_COLUMNS.intersection(columns):
            chunk[col] = chunk[col].map(to_boolean)

        for col in INTEGER_COLUMNS.intersection(columns):
            numeric = pd.to_numeric(chunk[col], errors="coerce")

            if not (numeric.dropna() % 1 == 0).all():
                raise ValueError(
                    f"Non-integer values found in {col}"
                )

            chunk[col] = numeric.astype("Int64")

        buffer = StringIO()

        chunk.to_csv(
            buffer,
            index=False,
            header=True,
            na_rep="__NULL__",
            lineterminator="\n"
        )

        buffer.seek(0)

        column_sql = ", ".join(
            f'"{column}"' for column in columns
        )

        copy_sql = (
            f"COPY {table} ({column_sql}) "
            "FROM STDIN WITH "
            "(FORMAT CSV, HEADER TRUE, NULL '__NULL__')"
        )

        cursor.copy_expert(copy_sql, buffer)

        total += len(chunk)

        print(f"{table}: {total:,} rows loaded")

    return total


def main():
    if not ORDERS_FILE.exists():
        raise FileNotFoundError(ORDERS_FILE)

    if not ITEMS_FILE.exists():
        raise FileNotFoundError(ITEMS_FILE)

    password = getpass("PostgreSQL password: ")

    conn = psycopg2.connect(
        host="127.0.0.1",
        port=5432,
        dbname="revenue_recovery_db",
        user="postgres",
        password=password,
        options="-c search_path=revenue_recovery,public"
    )

    try:
        with conn:
            with conn.cursor() as cursor:

                cursor.execute("SELECT COUNT(*) FROM orders")
                if cursor.fetchone()[0] != 0:
                    raise RuntimeError(
                        "Orders table is not empty. Stopping."
                    )

                cursor.execute(
                    "SELECT COUNT(*) FROM order_items"
                )
                if cursor.fetchone()[0] != 0:
                    raise RuntimeError(
                        "Order items table is not empty. Stopping."
                    )

                print("\nLoading orders...")

                orders_count = load_csv(
                    cursor,
                    ORDERS_FILE,
                    "orders",
                    ORDERS_COLUMNS
                )

                print("\nLoading order items...")

                items_count = load_csv(
                    cursor,
                    ITEMS_FILE,
                    "order_items",
                    ITEMS_COLUMNS
                )

                cursor.execute("SELECT COUNT(*) FROM orders")
                db_orders = cursor.fetchone()[0]

                cursor.execute(
                    "SELECT COUNT(*) FROM order_items"
                )
                db_items = cursor.fetchone()[0]

                print("\n--- DATABASE VERIFICATION ---")
                print(f"Orders loaded: {orders_count:,}")
                print(f"Orders in database: {db_orders:,}")
                print(f"Items loaded: {items_count:,}")
                print(f"Items in database: {db_items:,}")

                if db_orders != orders_count:
                    raise RuntimeError("Orders count mismatch!")

                if db_items != items_count:
                    raise RuntimeError("Items count mismatch!")

                print("\nSUCCESS: Both datasets verified!")

    finally:
        conn.close()


if __name__ == "__main__":
    main()
