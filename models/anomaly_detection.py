
import os
import numpy as np
import pandas as pd
import joblib
from pathlib import Path

from urllib.parse import quote_plus
from sqlalchemy import create_engine, text
from sklearn.impute import SimpleImputer
from sklearn.ensemble import IsolationForest

# --------------------------------------------------
# ORDER ANOMALY DETECTION - ISOLATION FOREST
# --------------------------------------------------

print("=" * 60)
print("ORDER ANOMALY DETECTION - ISOLATION FOREST")
print("=" * 60)

BASE_DIR = Path(__file__).resolve().parent.parent
DEMO_MODE = os.getenv("DEMO_MODE", "0") == "1"

DATA_DIR = BASE_DIR / ("demo_data" if DEMO_MODE else "data") / "processed"
OUTPUT_DIR = (
    BASE_DIR / "demo_data" / "outputs"
    if DEMO_MODE
    else BASE_DIR / "outputs"
)
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

OUTPUT_FILE = str(OUTPUT_DIR / "order_anomalies.csv")
SUMMARY_FILE = str(OUTPUT_DIR / "anomaly_summary.csv")
MODEL_FILE = str(OUTPUT_DIR / "anomaly_detection_model.joblib")

# --------------------------------------------------
# DATABASE CONNECTION WITH LOCAL CSV FALLBACK
# --------------------------------------------------

db_user = os.getenv("DB_USER", "postgres")
db_password = os.getenv("DB_PASSWORD")
db_host = os.getenv("DB_HOST", "127.0.0.1")
db_port = os.getenv("DB_PORT", "5432")
db_name = os.getenv("DB_NAME", "revenue_recovery_db")

orders_file = DATA_DIR / "orders_clean.csv"

query = """
    SELECT
        order_id,
        customer_id,
        order_datetime,
        order_status,
        order_value,
        amount_paid,
        coupon_discount,
        shipping_fee,
        cod_fee,
        items_count,
        promised_delivery_days,
        actual_delivery_days
    FROM revenue_recovery.orders
    WHERE LOWER(COALESCE(order_status, '')) NOT IN (
          'cancelled', 'rto', 'rto (returned to origin)'
      )
      AND order_value > 0
"""

df = None
if db_password and not DEMO_MODE:
    connection_url = (
        f"postgresql+psycopg2://{quote_plus(db_user)}:"
        f"{quote_plus(db_password)}@{db_host}:{db_port}/{db_name}"
    )
    try:
        print("\nLoading order data from PostgreSQL...")
        engine = create_engine(connection_url, pool_pre_ping=True)
        try:
            with engine.connect() as connection:
                df = pd.read_sql(text(query), connection)
        finally:
            engine.dispose()
    except Exception as error:
        print(f"PostgreSQL unavailable; using local CSV instead: {error}")

if df is None:
    if not orders_file.exists():
        raise FileNotFoundError(
            f"Processed orders file not found: {orders_file}. "
            "Run python src\\clean_data.py first."
        )
    print("\nLoading order data from local CSV...")
    df = pd.read_csv(
        orders_file,
        usecols=[
            "order_id", "customer_id", "order_datetime", "order_status",
            "order_value", "amount_paid", "coupon_discount", "shipping_fee",
            "cod_fee", "items_count", "promised_delivery_days",
            "actual_delivery_days",
        ],
        low_memory=False,
    )
    status = df["order_status"].astype(str).str.strip().str.lower()
    df = df[
        ~status.isin(["cancelled", "rto", "rto (returned to origin)"])
        & (pd.to_numeric(df["order_value"], errors="coerce") > 0)
    ].copy()

df["order_datetime"] = pd.to_datetime(df["order_datetime"], errors="coerce")
print(f"Eligible orders loaded: {len(df):,}")

if len(df) < 100:
    raise ValueError("Not enough eligible orders for anomaly detection.")

# --------------------------------------------------
# DATA PREPARATION
# --------------------------------------------------

print("\nPreparing anomaly detection features...")

numeric_columns = [
    "order_value",
    "amount_paid",
    "coupon_discount",
    "shipping_fee",
    "cod_fee",
    "items_count",
    "promised_delivery_days",
    "actual_delivery_days"
]

for column in numeric_columns:
    df[column] = pd.to_numeric(df[column], errors="coerce")

# Track whether delivery data exists
df["has_delivery_data"] = (
    df["actual_delivery_days"].notna().astype(int)
)

# Payment gap is a diagnostic feature, not confirmed recoverable revenue
df["payment_gap_ratio"] = (
    (df["order_value"] - df["amount_paid"])
    / df["order_value"].replace(0, np.nan)
)

feature_columns = [
    "order_value",
    "amount_paid",
    "coupon_discount",
    "shipping_fee",
    "cod_fee",
    "items_count",
    "promised_delivery_days",
    "actual_delivery_days",
    "has_delivery_data",
    "payment_gap_ratio"
]

features = df[feature_columns].copy()

features = features.replace([np.inf, -np.inf], np.nan)

# Log-transform highly skewed non-negative variables
log_columns = [
    "order_value",
    "amount_paid",
    "coupon_discount",
    "shipping_fee",
    "cod_fee",
    "items_count",
    "promised_delivery_days",
    "actual_delivery_days"
]

for column in log_columns:
    features[column] = np.log1p(
        features[column].clip(lower=0)
    )

# Fill missing values with the median
imputer = SimpleImputer(strategy="median")

X = imputer.fit_transform(features)

# --------------------------------------------------
# TRAIN ISOLATION FOREST
# --------------------------------------------------

print("\nTraining Isolation Forest model...")

CONTAMINATION = 0.02

model = IsolationForest(
    n_estimators=200,
    contamination=CONTAMINATION,
    random_state=42,
    n_jobs=-1
)

model.fit(X)

# --------------------------------------------------
# DETECT ANOMALIES
# --------------------------------------------------

print("Detecting unusual order patterns...")

predictions = model.predict(X)
decision_scores = model.decision_function(X)

df["anomaly_flag"] = np.where(
    predictions == -1,
    "Anomaly",
    "Normal"
)

# Higher score = more unusual
df["anomaly_score"] = -decision_scores

df = df.sort_values(
    "anomaly_score",
    ascending=False
)

# --------------------------------------------------
# SAVE ORDER-LEVEL RESULTS
# --------------------------------------------------

output_columns = [
    "order_id",
    "customer_id",
    "order_datetime",
    "order_status",
    "order_value",
    "amount_paid",
    "payment_gap_ratio",
    "actual_delivery_days",
    "promised_delivery_days",
    "anomaly_score",
    "anomaly_flag"
]

df[output_columns].to_csv(
    OUTPUT_FILE,
    index=False
)

# --------------------------------------------------
# ANOMALY SUMMARY
# --------------------------------------------------

summary = (
    df.groupby("anomaly_flag", as_index=False)
    .agg(
        total_orders=("order_id", "nunique"),
        avg_order_value=("order_value", "mean"),
        avg_amount_paid=("amount_paid", "mean"),
        avg_anomaly_score=("anomaly_score", "mean")
    )
)

summary.to_csv(SUMMARY_FILE, index=False)

# --------------------------------------------------
# SAVE MODEL AND PREPROCESSOR
# --------------------------------------------------

joblib.dump(
    {
        "model": model,
        "imputer": imputer,
        "feature_columns": feature_columns,
        "log_columns": log_columns,
        "contamination": CONTAMINATION
    },
    MODEL_FILE
)

# --------------------------------------------------
# RESULTS
# --------------------------------------------------

anomaly_count = (df["anomaly_flag"] == "Anomaly").sum()
normal_count = (df["anomaly_flag"] == "Normal").sum()

print("\nANOMALY DETECTION RESULTS")
print(f"Total eligible orders: {len(df):,}")
print(f"Normal orders: {normal_count:,}")
print(f"Anomalous orders: {anomaly_count:,}")
print(
    f"Anomaly rate: {anomaly_count / len(df) * 100:.2f}%"
)

print("\nANOMALY SUMMARY")
print(summary.to_string(index=False))

print("\nTOP 10 UNUSUAL ORDERS")
print(
    df[output_columns]
    .head(10)
    .to_string(index=False)
)

print("\nOUTPUT FILES SAVED:")
print(os.path.abspath(OUTPUT_FILE))
print(os.path.abspath(SUMMARY_FILE))
print(os.path.abspath(MODEL_FILE))

print("\nSUCCESS: ANOMALY DETECTION COMPLETE!")
