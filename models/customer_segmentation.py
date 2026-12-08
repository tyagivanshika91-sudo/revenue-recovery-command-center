
import os
from pathlib import Path
from urllib.parse import quote_plus

import joblib
import pandas as pd
from sqlalchemy import create_engine, text
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler


# --------------------------------------------------
# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent
DEMO_MODE = os.getenv("DEMO_MODE", "0") == "1"

DATA_DIR = BASE_DIR / ("demo_data" if DEMO_MODE else "data") / "processed"

OUTPUT_DIR = (
    BASE_DIR / "demo_data" / "outputs"
    if DEMO_MODE
    else BASE_DIR / "outputs"
)
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

N_CLUSTERS = 4
RANDOM_STATE = 42

DB_USER = os.getenv("DB_USER", "postgres")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_HOST = os.getenv("DB_HOST", "127.0.0.1")
DB_PORT = os.getenv("DB_PORT", "5432")
DB_NAME = os.getenv("DB_NAME", "revenue_recovery_db")


# --------------------------------------------------
# DATABASE CONNECTION
# --------------------------------------------------

def connect_database():

    if not DB_PASSWORD:
        raise ValueError(
        orders_file = DATA_DIR / "orders_clean.csv"
            "DB_PASSWORD is missing. Set it in PowerShell first."
        )

    connection_url = (
        f"postgresql+psycopg2://{quote_plus(DB_USER)}:"
        f"{quote_plus(DB_PASSWORD)}@{DB_HOST}:"
        f"{DB_PORT}/{DB_NAME}"
    )

    return create_engine(connection_url, pool_pre_ping=True)


# --------------------------------------------------
# LOAD CUSTOMER ORDER DATA
# --------------------------------------------------

def load_customer_data(engine=None):

    if engine is None:
        orders_file = DATA_DIR / "orders_clean.csv"
        if not orders_file.exists():
            raise FileNotFoundError(
                f"Processed orders file not found: {orders_file}. "
                "Run python src\\clean_data.py first."
            )
        print("\nLoading customer order data from local CSV...")
        orders = pd.read_csv(
            orders_file,
            usecols=[
                "order_id", "customer_id", "order_datetime",
                "order_status", "amount_paid"
            ],
            low_memory=False,
        )
    else:
        query = """
            SELECT
                order_id,
                customer_id,
                order_datetime,
                order_status,
                amount_paid
            FROM revenue_recovery.orders
            WHERE customer_id IS NOT NULL
        """
    print("\nLoading customer order data from PostgreSQL...")
        orders = pd.read_sql(query, engine)

    if orders.empty:
        raise ValueError("No order records found in the database.")

    orders["order_datetime"] = pd.to_datetime(
        orders["order_datetime"], errors="coerce"
    )

    orders["amount_paid"] = pd.to_numeric(
        orders["amount_paid"], errors="coerce"
    )

    orders = orders.dropna(
        subset=["customer_id", "order_datetime", "amount_paid"]
    )

    # Exclude cancelled and RTO orders from RFM.
    excluded_statuses = [
        "cancelled",
        "rto (returned to origin)"
    ]

    orders["status_clean"] = (
        orders["order_status"].astype(str).str.strip().str.lower()
    )

    orders = orders[
        ~orders["status_clean"].isin(excluded_statuses)
        & (orders["amount_paid"] > 0)
    ].copy()

    if orders.empty:
        raise ValueError("No eligible paid orders available for RFM.")

    print(f"Eligible orders: {len(orders):,}")
    print(f"Unique customers: {orders['customer_id'].nunique():,}")

    return orders


# --------------------------------------------------
# RFM CALCULATION
# --------------------------------------------------

def calculate_rfm(orders):

    print("\nCalculating RFM metrics...")

    reference_date = (
        orders["order_datetime"].max().normalize()
        + pd.Timedelta(days=1)
    )

    rfm = (
        orders.groupby("customer_id")
        .agg(
            last_order_date=("order_datetime", "max"),
            frequency=("order_id", "nunique"),
            monetary=("amount_paid", "sum")
        )
        .reset_index()
    )

    rfm["recency"] = (
        reference_date - rfm["last_order_date"]
    ).dt.days

    rfm = rfm[
        ["customer_id", "recency", "frequency", "monetary"]
    ].copy()

    rfm = rfm[
        (rfm["recency"] >= 0)
        & (rfm["frequency"] > 0)
        & (rfm["monetary"] > 0)
    ].dropna()

    if len(rfm) < N_CLUSTERS:
        raise ValueError("Not enough customers for four clusters.")

    print(f"Customers included in RFM: {len(rfm):,}")

    return rfm, reference_date


# --------------------------------------------------
# PREPARE FEATURES AND TRAIN K-MEANS
# --------------------------------------------------

def train_model(rfm):

    print("\nPreparing machine learning features...")

    feature_columns = ["recency", "frequency", "monetary"]

    # Log transformation reduces the effect of extreme values.
    features = rfm[feature_columns].copy()

    features = features.apply(lambda column: __import__("numpy").log1p(column))

    scaler = StandardScaler()
    scaled_features = scaler.fit_transform(features)

    print("\nTraining K-Means model...")

    model = KMeans(
        n_clusters=N_CLUSTERS,
        random_state=RANDOM_STATE,
        n_init=20
    )

    rfm["cluster"] = model.fit_predict(scaled_features)

    if rfm["cluster"].nunique() < 2:
        raise ValueError("K-Means did not produce multiple clusters.")

    sample_size = min(5000, len(rfm) - 1)

    score = silhouette_score(
        scaled_features,
        rfm["cluster"],
        sample_size=sample_size if len(rfm) > sample_size else None,
        random_state=RANDOM_STATE
    )

    print(f"Silhouette Score: {score:.4f}")

    return rfm, scaler, model, feature_columns, score


# --------------------------------------------------
# ASSIGN BUSINESS-FRIENDLY SEGMENT NAMES
# --------------------------------------------------

def name_segments(rfm):

    cluster_summary = (
        rfm.groupby("cluster")
        .agg(
            customers=("customer_id", "count"),
            avg_recency=("recency", "mean"),
            avg_frequency=("frequency", "mean"),
            avg_monetary=("monetary", "mean")
        )
        .reset_index()
    )

    # Higher score means better overall customer activity/value.
    cluster_summary["business_score"] = (
        cluster_summary["avg_recency"].rank(pct=True, ascending=False)
        + cluster_summary["avg_frequency"].rank(pct=True)
        + cluster_summary["avg_monetary"].rank(pct=True)
    )

    ranked_clusters = cluster_summary.sort_values(
        "business_score", ascending=False
    )["cluster"].tolist()

    segment_names = [
        "Champions",
        "Loyal Customers",
        "Potential Customers",
        "At Risk / Low Engagement"
    ]

    name_mapping = {
        cluster: segment_names[index]
        for index, cluster in enumerate(ranked_clusters)
    }

    rfm["segment"] = rfm["cluster"].map(name_mapping)
    cluster_summary["segment"] = (
        cluster_summary["cluster"].map(name_mapping)
    )

    cluster_summary = cluster_summary.sort_values(
        "business_score", ascending=False
    )

    return rfm, cluster_summary, name_mapping


# --------------------------------------------------
# SAVE OUTPUTS
# --------------------------------------------------

def save_outputs(
    rfm,
    cluster_summary,
    scaler,
    model,
    feature_columns,
    reference_date,
    silhouette
):

    customer_file = OUTPUT_DIR / "customer_segments.csv"
    summary_file = OUTPUT_DIR / "customer_segment_summary.csv"
    model_file = OUTPUT_DIR / "customer_segmentation_model.joblib"

    rfm.to_csv(customer_file, index=False)
    cluster_summary.to_csv(summary_file, index=False)

    model_artifact = {
        "scaler": scaler,
        "model": model,
        "feature_columns": feature_columns,
        "reference_date": reference_date,
        "segment_names": (
            rfm[["cluster", "segment"]]
            .drop_duplicates()
            .set_index("cluster")["segment"]
            .to_dict()
        ),
        "silhouette_score": silhouette
    }

    joblib.dump(model_artifact, model_file)

    print("\nOutput files saved:")
    print(customer_file)
    print(summary_file)
    print(model_file)


# --------------------------------------------------
# MAIN EXECUTION
# --------------------------------------------------

def main():

    print("=" * 55)
    print("AI CUSTOMER SEGMENTATION - RFM + K-MEANS")
    print("=" * 55)

    engine = None
    if DB_PASSWORD and not DEMO_MODE:
        try:
            engine = connect_database()
        except Exception as error:
            print(f"PostgreSQL unavailable; using local CSV instead: {error}")
    else:
        print("DB_PASSWORD is not set; using local CSV data.")

    try:
        orders = load_customer_data(engine)

        rfm, reference_date = calculate_rfm(orders)

        (
            rfm,
            scaler,
            model,
            feature_columns,
            silhouette
        ) = train_model(rfm)

        rfm, cluster_summary, name_mapping = name_segments(rfm)

        save_outputs(

            rfm,
            cluster_summary,
            scaler,
            model,
            feature_columns,
            reference_date,
            silhouette
        )

        print("\nCUSTOMER SEGMENT SUMMARY")
        print(cluster_summary.to_string(index=False))

        print("\nSEGMENT DISTRIBUTION")
        print(rfm["segment"].value_counts().to_string())

        print("\nMODEL INFORMATION")
        print(f"Number of clusters: {N_CLUSTERS}")
        print(f"Silhouette Score: {silhouette:.4f}")
        print(f"Reference Date: {reference_date.date()}")

        print("\nSUCCESS: CUSTOMER SEGMENTATION COMPLETE!")

    finally:
        if engine is not None:
            engine.dispose()


if __name__ == "__main__":
    main()
