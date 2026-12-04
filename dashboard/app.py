import os
import sys
from pathlib import Path
from urllib.parse import quote_plus

import pandas as pd
import plotly.express as px
import streamlit as st
from sqlalchemy import create_engine

# --------------------------------------------------
# PAGE CONFIG
# --------------------------------------------------
st.set_page_config(
    page_title="Revenue Recovery Command Center",
    page_icon="📊",
    layout="wide"
)

PROJECT_ROOT = Path(__file__).resolve().parent.parent
OUTPUTS_DIR = PROJECT_ROOT / "outputs"

# --------------------------------------------------
# FUTURISTIC 3D VISUAL THEME (presentation only)
# --------------------------------------------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

:root {
    --cyan: #00e5ff;
    --blue: #4776ff;
    --purple: #a855f7;
}

.stApp {
    background:
        radial-gradient(ellipse at 12% 8%, rgba(71,118,255,.20), transparent 38%),
        radial-gradient(ellipse at 88% 18%, rgba(168,85,247,.16), transparent 36%),
        radial-gradient(ellipse at 50% 95%, rgba(0,229,255,.10), transparent 42%),
        #070b18;
    color: #edf4ff;
    font-family: 'Inter', sans-serif;
}
[data-testid="stHeader"] { background: rgba(7,11,24,.78); }
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #111b37, #090e20);
    border-right: 1px solid rgba(0,229,255,.22);
}
[data-testid="stSidebar"] * { color: #e5edff; }
h1 {
    font-weight: 800 !important;
    background: linear-gradient(90deg, #fff, #00e5ff, #a855f7);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    letter-spacing: -1px;
}
h2, h3 { color: #dceaff !important; font-weight: 700 !important; }
p, label, [data-testid="stCaptionContainer"] { color: #a9bad8; }

[data-testid="stMetric"] {
    background: linear-gradient(145deg, rgba(30,45,82,.92), rgba(12,20,42,.96));
    border: 1px solid rgba(0,229,255,.24);
    border-radius: 18px;
    padding: 20px;
    box-shadow: 0 12px 30px rgba(0,0,0,.30), inset 0 1px 0 rgba(255,255,255,.08);
    transition: transform .3s ease, box-shadow .3s ease, border-color .3s ease;
}
[data-testid="stMetric"]:hover {
    transform: perspective(900px) translateY(-7px) rotateX(3deg) scale(1.015);
    border-color: var(--cyan);
    box-shadow: 0 18px 38px rgba(0,229,255,.16), 0 0 20px rgba(71,118,255,.18);
}
[data-testid="stMetricLabel"] { color: #a8c5e9 !important; font-weight: 600; }
[data-testid="stMetricValue"] { color: #fff !important; font-weight: 800; }

[data-testid="stPlotlyChart"] {
    background: rgba(16,25,49,.70);
    border: 1px solid rgba(112,145,220,.20);
    border-radius: 18px;
    padding: 8px;
    box-shadow: 0 12px 28px rgba(0,0,0,.20);
    transition: transform .3s ease, border-color .3s ease, box-shadow .3s ease;
}
[data-testid="stPlotlyChart"]:hover {
    transform: translateY(-4px);
    border-color: rgba(0,229,255,.48);
    box-shadow: 0 15px 35px rgba(0,229,255,.11);
}
[data-testid="stDataFrame"] {
    border: 1px solid rgba(0,229,255,.20);
    border-radius: 14px;
    overflow: hidden;
}
.stButton > button, .stDownloadButton > button {
    background: linear-gradient(110deg, #2563eb, #7c3aed);
    color: white;
    border: 1px solid rgba(255,255,255,.16);
    border-radius: 11px;
    font-weight: 700;
    transition: all .25s ease;
}
.stButton > button:hover, .stDownloadButton > button:hover {
    transform: translateY(-3px);
    box-shadow: 0 8px 25px rgba(71,118,255,.40);
    border-color: var(--cyan);
}
[data-baseweb="select"] > div, [data-baseweb="input"] > div,
[data-baseweb="textarea"] > div {
    background: rgba(20,30,58,.90);
    border-color: rgba(0,229,255,.25);
    border-radius: 10px;
}
hr { border-color: rgba(0,229,255,.18); }
@keyframes glowPulse {
    0%, 100% { box-shadow: 0 0 10px rgba(0,229,255,.05); }
    50% { box-shadow: 0 0 22px rgba(0,229,255,.13); }
}
[data-testid="stMetric"] { animation: glowPulse 5s ease-in-out infinite; }
footer { visibility: hidden; }
</style>
""", unsafe_allow_html=True)

st.markdown("""
<style>
/* FUTURISTIC 3D VISUAL UPGRADE */
/* FUTURISTIC 3D VISUAL UPGRADE */

@keyframes aurora {
    0%, 100% { background-position: 0% 50%; }
    50% { background-position: 100% 50%; }
}

.stApp {
    background-size: 200% 200%;
    animation: aurora 18s ease infinite;
}

[data-testid="stMetric"] {
    background: linear-gradient(145deg, rgba(38,58,105,.96), rgba(10,17,40,.98)) !important;
    border: 1px solid rgba(0,229,255,.48) !important;
    border-radius: 22px !important;
    padding: 22px !important;
    box-shadow: 0 15px 35px rgba(0,0,0,.4), inset 0 1px 0 rgba(255,255,255,.12);
    transition: all .35s ease !important;
}

[data-testid="stMetric"]:hover {
    transform: perspective(900px) rotateX(4deg) rotateY(-4deg) translateY(-9px) scale(1.025);
    border-color: #00e5ff !important;
    box-shadow: 0 22px 45px rgba(0,229,255,.25), 0 0 28px rgba(168,85,247,.2);
}

[data-testid="stMetricValue"] {
    text-shadow: 0 0 18px rgba(0,229,255,.35);
}

[data-testid="stPlotlyChart"],
[data-testid="stDataFrame"] {
    border: 1px solid rgba(0,229,255,.3);
    border-radius: 20px;
    box-shadow: 0 14px 35px rgba(0,0,0,.3);
    transition: all .3s ease;
}

[data-testid="stPlotlyChart"]:hover {
    transform: translateY(-5px);
    border-color: #00e5ff;
    box-shadow: 0 18px 40px rgba(0,229,255,.16);
}

.stButton > button {
    transition: all .3s ease !important;
}

.stButton > button:hover {
    transform: translateY(-4px) scale(1.02);
    box-shadow: 0 10px 28px rgba(0,229,255,.3);
}

h1 {
    text-shadow: 0 0 25px rgba(0,229,255,.25);
}
</style>
""", unsafe_allow_html=True)

st.title("📊 Revenue Recovery Command Center")
st.caption("Business performance  •  Returns  •  Refunds  •  Delivery  •  Customer opportunities")

# --------------------------------------------------
# DATABASE CONNECTION + LOCAL CSV FALLBACK
# --------------------------------------------------
st.sidebar.header("Data Source")

db_user = os.getenv("DB_USER", "postgres")
db_password = os.getenv("DB_PASSWORD")
db_host = os.getenv("DB_HOST", "127.0.0.1")
db_port = os.getenv("DB_PORT", "5432")
db_name = os.getenv("DB_NAME", "revenue_recovery_db")


@st.cache_data(ttl=300)
def load_local_csv_data():
    orders_file = PROJECT_ROOT / "data" / "processed" / "orders_clean.csv"
    items_file = PROJECT_ROOT / "data" / "processed" / "order_items_clean.csv"

    if not orders_file.exists() or not items_file.exists():
        raise FileNotFoundError(
            "Local processed CSV files were not found. Run "
            "python src\\clean_data.py first."
        )

    local_orders = pd.read_csv(orders_file, low_memory=False)
    local_items = pd.read_csv(items_file, low_memory=False)
    local_orders["order_datetime"] = pd.to_datetime(
        local_orders["order_datetime"], errors="coerce"
    )
    for column in ["shipped_datetime", "delivered_datetime"]:
        if column in local_orders.columns:
            local_orders[column] = pd.to_datetime(
                local_orders[column], errors="coerce"
            )
    if "return_requested_date" in local_items.columns:
        local_items["return_requested_date"] = pd.to_datetime(
            local_items["return_requested_date"], errors="coerce"
        )
    return local_orders, local_items


@st.cache_data(ttl=300)
def load_database_data(connection_url):
    # Create a short-lived engine from the configured connection URL.
    database_engine = create_engine(connection_url, pool_pre_ping=True)
    try:
        orders_query = """
            SELECT
                order_id, order_datetime, customer_id, gender, age,
                city, state, region, city_tier, is_plus_member,
                sale_event, device, payment_method, coupon_used,
                coupon_discount, shipping_fee, cod_fee, items_count,
                order_value, amount_paid, courier_partner,
                promised_delivery_days, shipped_datetime,
                delivered_datetime, actual_delivery_days,
                is_late_delivery, order_status, cancel_reason
            FROM revenue_recovery.orders
        """
        items_query = """
            SELECT
                order_id, order_item_id, product_id, category,
                sub_category, brand, seller_id, quantity,
                mrp, discount_pct, selling_price, item_total,
                item_status, is_returned, review_rating,
                return_reason, refund_mode, refund_amount,
                return_requested_date
            FROM revenue_recovery.order_items
        """
        database_orders = pd.read_sql(orders_query, database_engine)
        database_items = pd.read_sql(items_query, database_engine)
        database_orders["order_datetime"] = pd.to_datetime(
            database_orders["order_datetime"], errors="coerce"
        )
        database_items["return_requested_date"] = pd.to_datetime(
            database_items["return_requested_date"], errors="coerce"
        )
        return database_orders, database_items
    finally:
        database_engine.dispose()


if db_password:
    try:
        connection_url = (
            f"postgresql+psycopg2://{quote_plus(db_user)}:"
            f"{quote_plus(db_password)}@{db_host}:{db_port}/{db_name}"
        )
        orders, items = load_database_data(connection_url)
        st.sidebar.success("Connected to PostgreSQL")
    except Exception as database_error:
        st.sidebar.warning(
            "PostgreSQL connection failed. Using the local processed CSV files "
            f"instead. Details: {database_error}"
        )
        try:
            orders, items = load_local_csv_data()
            st.sidebar.info("Data source: local processed CSV files")
        except Exception as csv_error:
            st.error(f"Data loading failed: {csv_error}")
            st.stop()
else:
    try:
        orders, items = load_local_csv_data()
        st.sidebar.info("Data source: local processed CSV files")
    except Exception as csv_error:
        st.error(f"Data loading failed: {csv_error}")
        st.stop()

# --------------------------------------------------
# SIDEBAR FILTERS
# --------------------------------------------------
st.sidebar.divider()
st.sidebar.subheader("Dashboard Filters")

regions = sorted(orders["region"].dropna().unique())
selected_regions = st.sidebar.multiselect("Region", regions, default=regions)

statuses = sorted(orders["order_status"].dropna().unique())
selected_statuses = st.sidebar.multiselect(
    "Order Status", statuses, default=statuses
)

payments = sorted(orders["payment_method"].dropna().unique())
selected_payments = st.sidebar.multiselect(
    "Payment Method", payments, default=payments
)

categories = sorted(items["category"].dropna().unique())
selected_categories = st.sidebar.multiselect(
    "Product Category", categories, default=categories
)

date_min = orders["order_datetime"].min().date()
date_max = orders["order_datetime"].max().date()
date_range = st.sidebar.date_input(
    "Order Date Range",
    value=(date_min, date_max),
    min_value=date_min,
    max_value=date_max
)

if isinstance(date_range, (tuple, list)) and len(date_range) == 2:
    start_date, end_date = date_range
else:
    start_date, end_date = date_min, date_max

filtered_orders = orders[
    orders["region"].isin(selected_regions)
    & orders["order_status"].isin(selected_statuses)
    & orders["payment_method"].isin(selected_payments)
    & orders["order_datetime"].dt.date.between(start_date, end_date)
].copy()

filtered_items = items[
    items["category"].isin(selected_categories)
    & items["order_id"].isin(filtered_orders["order_id"])
].copy()

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.retention_analytics import (
    build_customer_lifecycle,
    build_churn_drivers,
    build_cohort_retention,
    build_cohort_revenue,
    summarize_returns,
)

# Lifecycle and cohort calculations use the full available history so that
# dashboard date filters do not accidentally reset a customer's first purchase.
lifecycle_data, lifecycle_summary = build_customer_lifecycle(orders, churn_days=90)
return_summary = summarize_returns(filtered_items)

if filtered_orders.empty:
    st.warning("No orders match the selected filters.")
    st.stop()

# --------------------------------------------------
# EXECUTIVE OVERVIEW
# --------------------------------------------------
total_orders = len(filtered_orders)
total_customers = filtered_orders["customer_id"].nunique()
order_value = filtered_orders["order_value"].sum()
amount_paid = filtered_orders["amount_paid"].sum()
refunds = filtered_items["refund_amount"].sum()
avg_order_value = filtered_orders["order_value"].mean()

st.subheader("Executive Overview")
k1, k2, k3 = st.columns(3)
k1.metric("Total Orders", f"{total_orders:,}")
k2.metric("Unique Customers", f"{total_customers:,}")
k3.metric("Average Order Value", f"₹{avg_order_value:,.0f}")

k4, k5, k6 = st.columns(3)
k4.metric("Order Value", f"₹{order_value / 10000000:.2f} Cr")
k5.metric("Amount Paid", f"₹{amount_paid / 10000000:.2f} Cr")
k6.metric("Recorded Refunds", f"₹{refunds / 10000000:.2f} Cr")

st.caption(
    "Refunds are calculated from item-level records. Order value and amount "
    "paid are calculated from order-level records."
)

k7, k8, k9, k10, k11, k12 = st.columns(6)
k7.metric("90-Day Churn Rate", f"{lifecycle_summary['churn_rate_pct']:.1f}%")
k8.metric("90-Day Retention", f"{lifecycle_summary['retention_rate_pct']:.1f}%")
k9.metric("Return Rate", f"{return_summary['return_rate_pct']:.1f}%")
k10.metric(
    "Revenue at Risk (12M)",
    f"₹{lifecycle_summary['revenue_at_risk_12m'] / 10000000:.2f} Cr"
)
k11.metric("Recovered Revenue", "Not tracked")
k12.metric("Paid Less Refunds", f"₹{(amount_paid - refunds) / 10000000:.2f} Cr")

st.caption(
    "Churn = mature customers with no eligible paid order for 90+ days as of "
    "the latest dataset date. Revenue at Risk is a historical exposure proxy: "
    "paid revenue in the trailing 365 days from those inactive customers; it "
    "is not a forecast. Return rate uses returned items / delivered-or-returned "
    "items. Realized recovered revenue is not available in the supplied data."
)
st.divider()

# --------------------------------------------------
# REVENUE TREND
# --------------------------------------------------
st.subheader("📈 Monthly Revenue Performance")
monthly = (
    filtered_orders.dropna(subset=["order_datetime"])
    .assign(month=lambda x: x["order_datetime"].dt.to_period("M").astype(str))
    .groupby("month", as_index=False)
    .agg(
        order_value=("order_value", "sum"),
        amount_paid=("amount_paid", "sum"),
        orders=("order_id", "nunique")
    )
)
monthly_long = monthly.melt(
    id_vars="month",
    value_vars=["order_value", "amount_paid"],
    var_name="Metric",
    value_name="Amount"
)
fig = px.line(
    monthly_long, x="month", y="Amount", color="Metric",
    markers=True, title="Monthly Order Value vs Amount Paid",
    template="plotly_dark"
)
fig.update_layout(
    yaxis_title="Amount (₹)", xaxis_title="Month",
    paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
    legend_title_text=""
)
st.plotly_chart(fig, use_container_width=True)

# --------------------------------------------------
# ORDER STATUS AND PAYMENT
# --------------------------------------------------
left, right = st.columns(2)
with left:
    st.subheader("Order Status Distribution")
    status_data = (
        filtered_orders["order_status"].value_counts()
        .rename_axis("Status").reset_index(name="Orders")
    )
    fig = px.pie(
        status_data, names="Status", values="Orders", hole=0.48,
        template="plotly_dark"
    )
    fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", font_color="#eaf2ff")
    st.plotly_chart(fig, use_container_width=True)

with right:
    st.subheader("Payment Method Distribution")
    payment_data = (
        filtered_orders["payment_method"].value_counts()
        .rename_axis("Payment Method").reset_index(name="Orders")
    )
    fig = px.bar(
        payment_data, x="Payment Method", y="Orders",
        color="Payment Method", template="plotly_dark"
    )
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        showlegend=False, font_color="#eaf2ff"
    )
    st.plotly_chart(fig, use_container_width=True)

# --------------------------------------------------
# CATEGORY ANALYSIS
# --------------------------------------------------
st.divider()
st.subheader("📦 Category-wise Returns and Refunds")
category_data = (
    filtered_items.groupby("category", as_index=False)
    .agg(
        total_items=("order_item_id", "count"),
        eligible_items=(
            "item_status",
            lambda x: x.astype(str).str.strip().str.lower()
            .isin(["delivered", "returned"]).sum()
        ),
        returned_items=("is_returned", lambda x: x.eq(True).sum()),
        refund_amount=("refund_amount", "sum")
    )
)
category_data["return_rate_pct"] = (
    category_data["returned_items"]
    / category_data["eligible_items"].replace(0, pd.NA) * 100
).fillna(0)

c1, c2 = st.columns(2)
with c1:
    fig = px.bar(
        category_data.sort_values("refund_amount", ascending=False),
        x="category", y="refund_amount",
        title="Recorded Refund Amount by Category",
        labels={"refund_amount": "Refund Amount (₹)", "category": "Category"},
        template="plotly_dark"
    )
    fig.update_layout(
        xaxis_tickangle=-35, paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)", font_color="#eaf2ff"
    )
    st.plotly_chart(fig, use_container_width=True)
with c2:
    fig = px.bar(
        category_data.sort_values("return_rate_pct", ascending=False),
        x="category", y="return_rate_pct",
        title="Return Rate by Category (%)",
        labels={"return_rate_pct": "Return Rate (%)", "category": "Category"},
        template="plotly_dark"
    )
    fig.update_layout(
        xaxis_tickangle=-35, paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)", font_color="#eaf2ff"
    )
    st.plotly_chart(fig, use_container_width=True)

st.dataframe(
    category_data.sort_values("refund_amount", ascending=False),
    use_container_width=True, hide_index=True
)

# --------------------------------------------------
# DELIVERY PERFORMANCE
# --------------------------------------------------
st.divider()
st.subheader("🚚 Delivery Performance")
delivery_data = filtered_orders[filtered_orders["is_late_delivery"].notna()]

if not delivery_data.empty:
    late_orders = delivery_data["is_late_delivery"].eq(True).sum()
    late_rate = late_orders / len(delivery_data) * 100
    d1, d2, d3 = st.columns(3)
    d1.metric("Orders with Delivery Data", f"{len(delivery_data):,}")
    d2.metric("Late Orders", f"{late_orders:,}")
    d3.metric("Late Delivery Rate", f"{late_rate:.2f}%")

    courier_data = (
        delivery_data.groupby("courier_partner", as_index=False)
        .agg(
            total_orders=("order_id", "nunique"),
            late_orders=("is_late_delivery", lambda x: x.eq(True).sum())
        )
    )
    courier_data["late_rate_pct"] = (
        courier_data["late_orders"] / courier_data["total_orders"] * 100
    )
    fig = px.bar(
        courier_data.sort_values("late_rate_pct", ascending=False),
        x="courier_partner", y="late_rate_pct",
        title="Late Delivery Rate by Courier Partner",
        template="plotly_dark"
    )
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font_color="#eaf2ff"
    )
    st.plotly_chart(fig, use_container_width=True)
else:
    st.info("No delivery records available for the selected filters.")

# --------------------------------------------------
# RETURN REASONS
# --------------------------------------------------
st.subheader("↩️ Return Reasons")
return_reasons = (
    filtered_items[filtered_items["is_returned"].eq(True)]
    .groupby("return_reason", as_index=False)
    .agg(
        returned_items=("order_item_id", "count"),
        refund_amount=("refund_amount", "sum")
    )
    .sort_values("returned_items", ascending=False)
)
if not return_reasons.empty:
    fig = px.bar(
        return_reasons, x="returned_items", y="return_reason",
        orientation="h", title="Most Common Return Reasons",
        template="plotly_dark"
    )
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font_color="#eaf2ff"
    )
    st.plotly_chart(fig, use_container_width=True)
    st.dataframe(return_reasons, use_container_width=True, hide_index=True)

# --------------------------------------------------
# CUSTOMER OPPORTUNITY ANALYSIS
# --------------------------------------------------
st.divider()
st.subheader("👥 Customer-level Unpaid Value Gap")
customer_data = (
    filtered_orders.groupby("customer_id", as_index=False)
    .agg(
        total_orders=("order_id", "nunique"),
        total_order_value=("order_value", "sum"),
        total_amount_paid=("amount_paid", "sum")
    )
)
customer_data["unpaid_value_gap"] = (
    customer_data["total_order_value"] - customer_data["total_amount_paid"]
)
customer_data = customer_data.sort_values("unpaid_value_gap", ascending=False)

st.caption(
    "This is an order value minus amount paid gap, not confirmed recoverable "
    "revenue. It may include discounts, payment timing, cancellations or other "
    "business conditions."
)
st.dataframe(
    customer_data.head(20).style.format({
        "total_order_value": "₹{:,.2f}",
        "total_amount_paid": "₹{:,.2f}",
        "unpaid_value_gap": "₹{:,.2f}"
    }),
    use_container_width=True, hide_index=True
)

# --------------------------------------------------
# AI CUSTOMER SEGMENTATION - RFM + K-MEANS
# --------------------------------------------------
st.divider()
st.header("🤖 AI Customer Segmentation & RFM Analysis")
st.caption(
    "Customer groups generated using RFM metrics and K-Means clustering. "
    "Segment results are based on the trained model."
)

SEGMENT_FILE = OUTPUTS_DIR / "customer_segments.csv"
if SEGMENT_FILE.exists():

    @st.cache_data(ttl=300)
    def load_customer_segments():
        return pd.read_csv(SEGMENT_FILE)

    segments = load_customer_segments()
    eligible_orders = filtered_orders[
        (~filtered_orders["order_status"].isin(["Cancelled", "RTO"]))
        & (filtered_orders["amount_paid"] > 0)
    ].copy()
    eligible_customers = eligible_orders["customer_id"].dropna().unique()
    segment_view = segments[
        segments["customer_id"].isin(eligible_customers)
    ].copy()

    if segment_view.empty:
        st.warning("No customer segmentation records match the selected filters.")
    else:
        segment_counts = segment_view["segment"].value_counts()
        total_segmented = len(segment_view)
        champion_count = segment_counts.get("Champions", 0)
        loyal_count = segment_counts.get("Loyal Customers", 0)
        risk_count = segment_counts.get("At Risk / Low Engagement", 0)

        s1, s2, s3, s4 = st.columns(4)
        s1.metric("Segmented Customers", f"{total_segmented:,}")
        s2.metric("Champions", f"{champion_count:,}")
        s3.metric("Loyal Customers", f"{loyal_count:,}")
        s4.metric("At Risk Customers", f"{risk_count:,}")

        st.subheader("Customer Segment Distribution")
        distribution = (
            segment_view["segment"].value_counts()
            .rename_axis("Segment").reset_index(name="Customers")
        )
        c1, c2 = st.columns(2)
        with c1:
            fig = px.pie(
                distribution, names="Segment", values="Customers",
                hole=0.48, title="Customer Distribution", template="plotly_dark"
            )
            fig.update_layout(paper_bgcolor="rgba(0,0,0,0)")
            st.plotly_chart(fig, use_container_width=True)
        with c2:
            fig = px.bar(
                distribution, x="Segment", y="Customers", color="Segment",
                title="Customers by Segment", template="plotly_dark"
            )
            fig.update_layout(
                paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)"
            )
            st.plotly_chart(fig, use_container_width=True)

        st.subheader("Revenue Contribution by RFM Segment")
        segment_orders = filtered_orders.merge(
            segment_view[["customer_id", "segment"]],
            on="customer_id",
            how="inner",
        )
        segment_revenue = (
            segment_orders.groupby("segment", as_index=False)
            .agg(
                customers=("customer_id", "nunique"),
                orders=("order_id", "nunique"),
                order_value=("order_value", "sum"),
                amount_paid=("amount_paid", "sum"),
            )
            .sort_values("amount_paid", ascending=False)
        )
        fig = px.bar(
            segment_revenue,
            x="segment",
            y="amount_paid",
            color="segment",
            hover_data=["customers", "orders", "order_value"],
            title="Recorded Paid Revenue by Customer Segment",
            labels={"segment": "RFM Segment", "amount_paid": "Amount Paid (₹)"},
            template="plotly_dark",
        )
        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
        )
        st.plotly_chart(fig, use_container_width=True)
        st.dataframe(
            segment_revenue.style.format({
                "order_value": "₹{:,.0f}",
                "amount_paid": "₹{:,.0f}",
            }),
            use_container_width=True,
            hide_index=True,
        )

        st.subheader("RFM Segment Profiles")
        segment_profile = (
            segment_view.groupby("segment", as_index=False)
            .agg(
                customers=("customer_id", "nunique"),
                avg_recency=("recency", "mean"),
                avg_frequency=("frequency", "mean"),
                avg_monetary=("monetary", "mean")
            )
        )
        st.dataframe(
            segment_profile.style.format({
                "avg_recency": "{:.1f} days",
                "avg_frequency": "{:.2f}",
                "avg_monetary": "₹{:,.2f}"
            }),
            use_container_width=True, hide_index=True
        )

        st.subheader("Customer Behaviour Analysis")
        fig = px.scatter(
            segment_view, x="recency", y="frequency", color="segment",
            size="monetary", hover_data=["customer_id", "monetary"],
            title="Recency vs Frequency (Bubble Size = Monetary Value)",
            template="plotly_dark"
        )
        fig.update_layout(
            xaxis_title="Recency (Days)", yaxis_title="Purchase Frequency",
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)"
        )
        st.plotly_chart(fig, use_container_width=True)

        fig = px.bar(
            segment_profile.sort_values("avg_monetary", ascending=False),
            x="segment", y="avg_monetary", color="segment",
            title="Average Customer Monetary Value by Segment",
            labels={"avg_monetary": "Average Monetary Value (₹)",
                    "segment": "Customer Segment"},
            template="plotly_dark"
        )
        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)"
        )
        st.plotly_chart(fig, use_container_width=True)

        st.subheader("Customer Segment Explorer")
        selected_segment = st.selectbox(
            "Select Customer Segment",
            ["All Segments"] + sorted(segment_view["segment"].unique())
        )
        if selected_segment == "All Segments":
            customer_view = segment_view.copy()
        else:
            customer_view = segment_view[
                segment_view["segment"] == selected_segment
            ].copy()

        segment_search_customer = st.text_input(
            "Search Customer ID", placeholder="Enter customer ID...",
            key="segment_customer_search"
        )
        if segment_search_customer:
            customer_view = customer_view[
                customer_view["customer_id"].astype(str).str.contains(
                    segment_search_customer, case=False, na=False
                )
            ]
        st.dataframe(
            customer_view.sort_values("monetary", ascending=False).style.format({
                "recency": "{:.0f} days",
                "frequency": "{:.0f}",
                "monetary": "₹{:,.2f}"
            }),
            use_container_width=True, hide_index=True
        )
        st.caption(
            "RFM definitions: Recency = days since last purchase; Frequency = "
            "eligible distinct orders; Monetary = recorded amount paid. Segment "
            "labels are behavioural interpretations, not guaranteed predictions."
        )
else:
    st.warning(
        "Customer segmentation file not found. "
        "Run python models\\customer_segmentation.py first."
    )

# --------------------------------------------------
# ORDER ANOMALY DETECTION - ISOLATION FOREST
# --------------------------------------------------
st.divider()
st.header("🚨 Order Anomaly Detection")
st.caption(
    "Isolation Forest identifies unusual order patterns for further investigation. "
    "An anomaly is not automatically fraud or an error."
)

@st.cache_data(ttl=300)
def load_anomaly_data():
    anomaly_path = OUTPUTS_DIR / "order_anomalies.csv"
    if not anomaly_path.exists():
        return pd.DataFrame()
    return pd.read_csv(anomaly_path)

anomaly_data = load_anomaly_data()
if anomaly_data.empty:
    st.warning("Anomaly data not found. Run: python models\\anomaly_detection.py")
else:
    anomaly_view = anomaly_data.copy()
    if "order_datetime" in anomaly_view.columns:
        anomaly_view["order_datetime"] = pd.to_datetime(
            anomaly_view["order_datetime"], errors="coerce"
        )
    if "order_id" in filtered_orders.columns:
        allowed_order_ids = set(filtered_orders["order_id"].astype(str))
        anomaly_view = anomaly_view[
            anomaly_view["order_id"].astype(str).isin(allowed_order_ids)
        ]

    total_analyzed = len(anomaly_view)
    anomaly_count = (
        anomaly_view["anomaly_flag"].eq("Anomaly").sum()
        if "anomaly_flag" in anomaly_view.columns else 0
    )
    normal_count = total_analyzed - anomaly_count
    anomaly_rate = anomaly_count / total_analyzed * 100 if total_analyzed else 0

    st.subheader("Anomaly Overview")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Orders Analyzed", f"{total_analyzed:,}")
    c2.metric("Unusual Orders", f"{anomaly_count:,}")
    c3.metric("Normal Orders", f"{normal_count:,}")
    c4.metric("Anomaly Rate", f"{anomaly_rate:.2f}%")

    if total_analyzed == 0:
        st.info("No anomaly records match the current dashboard filters.")
    else:
        anomaly_only = anomaly_view[
            anomaly_view["anomaly_flag"] == "Anomaly"
        ].copy()
        st.subheader("Normal vs Anomalous Orders")
        distribution = pd.DataFrame({
            "Order Type": ["Normal", "Anomaly"],
            "Orders": [normal_count, anomaly_count]
        })
        col1, col2 = st.columns(2)
        with col1:
            fig = px.pie(
                distribution, names="Order Type", values="Orders",
                hole=0.55, title="Order Distribution", template="plotly_dark"
            )
            fig.update_layout(paper_bgcolor="rgba(0,0,0,0)")
            st.plotly_chart(fig, use_container_width=True)
        with col2:
            fig = px.bar(
                distribution, x="Order Type", y="Orders", color="Order Type",
                title="Order Count by Detection Result", text="Orders",
                template="plotly_dark"
            )
            fig.update_layout(
                paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)"
            )
            st.plotly_chart(fig, use_container_width=True)

        if "anomaly_score" in anomaly_view.columns:
            st.subheader("Anomaly Score Distribution")
            fig = px.histogram(
                anomaly_view, x="anomaly_score", color="anomaly_flag",
                nbins=40, title="Isolation Forest Anomaly Scores",
                template="plotly_dark"
            )
            fig.update_layout(
                paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)"
            )
            st.plotly_chart(fig, use_container_width=True)

        if not anomaly_only.empty:
            st.subheader("Unusual Order Explorer")
            if "order_value" in anomaly_only.columns:
                anomaly_only["order_value"] = pd.to_numeric(
                    anomaly_only["order_value"], errors="coerce"
                )
            display_columns = [
                col for col in [
                    "order_id", "customer_id", "order_datetime", "order_status",
                    "order_value", "amount_paid", "payment_gap_ratio",
                    "actual_delivery_days", "promised_delivery_days", "anomaly_score"
                ] if col in anomaly_only.columns
            ]
            if "anomaly_score" in anomaly_only.columns and "order_value" in anomaly_only.columns:
                hover_cols = [
                    c for c in ["order_id", "customer_id"]
                    if c in anomaly_only.columns
                ]
                fig = px.scatter(
                    anomaly_only, x="order_value", y="anomaly_score",
                    color="order_status" if "order_status" in anomaly_only.columns else None,
                    hover_data=hover_cols,
                    title="Unusual Orders: Value vs Anomaly Score",
                    template="plotly_dark"
                )
                fig.update_layout(
                    paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)"
                )
                st.plotly_chart(fig, use_container_width=True)
            if display_columns:
                sort_cols = ["anomaly_score"] if "anomaly_score" in display_columns else display_columns[:1]
                st.dataframe(
                    anomaly_only[display_columns].sort_values(
                        sort_cols, ascending=False
                    ),
                    use_container_width=True, hide_index=True
                )
        st.caption(
            "Method: Isolation Forest. The model flags unusual patterns based on "
            "its trained feature set. These records require human review; they do "
            "not establish fraud, loss, or recoverable revenue. Results are loaded "
            "from the latest saved model output."
        )

# --------------------------------------------------
# EXPLAINABLE CUSTOMER RECOVERY PRIORITY
# --------------------------------------------------
st.divider()
st.header("🎯 Explainable Customer Recovery Priority")
st.caption(
    "Rule-based customer prioritization using historical RFM behaviour. "
    "Scores are business-priority indicators, not predicted recovery."
)

@st.cache_data(ttl=300)
def load_recovery_priority():
    path = OUTPUTS_DIR / "customer_recovery_priority.csv"
    return pd.read_csv(path)

try:
    priority_df = load_recovery_priority()
    visible_customers = filtered_orders["customer_id"].dropna().unique()
    priority_view = priority_df[
        priority_df["customer_id"].isin(visible_customers)
    ].copy()

    if priority_view.empty:
        st.info("No recovery-priority records match the current dashboard filters.")
    else:
        high_count = (priority_view["priority"] == "High").sum()
        medium_count = (priority_view["priority"] == "Medium").sum()
        low_count = (priority_view["priority"] == "Low").sum()

        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Customers Evaluated", f"{len(priority_view):,}")
        c2.metric("High Priority", f"{high_count:,}")
        c3.metric("Medium Priority", f"{medium_count:,}")
        c4.metric("Low Priority", f"{low_count:,}")

        st.subheader("Recovery Priority Distribution")
        priority_order = ["High", "Medium", "Low"]
        distribution = (
            priority_view["priority"].value_counts()
            .reindex(priority_order, fill_value=0)
            .rename_axis("Priority").reset_index(name="Customers")
        )
        col1, col2 = st.columns(2)
        with col1:
            fig = px.pie(
                distribution, names="Priority", values="Customers",
                hole=0.45, title="Customer Priority Mix", template="plotly_dark"
            )
            fig.update_layout(paper_bgcolor="rgba(0,0,0,0)")
            st.plotly_chart(fig, use_container_width=True)
        with col2:
            fig = px.bar(
                distribution, x="Priority", y="Customers", color="Priority",
                title="Customers by Priority", template="plotly_dark"
            )
            fig.update_layout(
                paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)"
            )
            st.plotly_chart(fig, use_container_width=True)

        st.subheader("Priority Score Analysis")
        fig = px.histogram(
            priority_view, x="priority_score", color="priority",
            nbins=30, title="Distribution of Customer Priority Scores",
            template="plotly_dark"
        )
        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)"
        )
        st.plotly_chart(fig, use_container_width=True)

        st.subheader("Customer Recovery Priority Explorer")
        selected_priority = st.multiselect(
            "Filter by priority", options=priority_order, default=priority_order
        )
        filtered_priority = priority_view[
            priority_view["priority"].isin(selected_priority)
        ].copy()
        recovery_search_customer = st.text_input(
            "Search Customer ID", placeholder="Enter customer ID...",
            key="recovery_priority_customer_search"
        )
        if recovery_search_customer:
            filtered_priority = filtered_priority[
                filtered_priority["customer_id"].astype(str).str.contains(
                    recovery_search_customer, case=False, na=False
                )
            ]
        filtered_priority = filtered_priority.sort_values(
            "priority_score", ascending=False
        )
        st.dataframe(
            filtered_priority, use_container_width=True, hide_index=True
        )
        st.download_button(
            "Download Recovery Priority Data",
            data=filtered_priority.to_csv(index=False).encode("utf-8"),
            file_name="customer_recovery_priority_filtered.csv",
            mime="text/csv"
        )
        st.info(
            "Priority score uses historical recency, monetary value and purchase "
            "frequency. High priority does not guarantee that a customer will "
            "respond or that revenue will be recovered."
        )
except FileNotFoundError:
    st.warning(
        "Recovery priority output not found. Run "
        "python models\\recovery_priority.py first."
    )
except Exception as error:
    st.error(f"Could not load recovery priority data: {error}")

# --------------------------------------------------
# CHURN INTELLIGENCE & WIN-BACK
# --------------------------------------------------
st.divider()
st.header("🧭 Churn Intelligence & Win-Back")
st.caption(
    "A 90-day inactivity proxy identifies mature customers who may need "
    "re-engagement. Group differences are descriptive associations, not causes."
)

churned_customers = lifecycle_data[
    lifecycle_data["is_churned"]
].copy()

ci1, ci2, ci3, ci4 = st.columns(4)
ci1.metric("Mature Customers", f"{lifecycle_summary['mature_customers']:,}")
ci2.metric("Churn-Risk Customers", f"{lifecycle_summary['churned_customers']:,}")
ci3.metric("Churn Rate", f"{lifecycle_summary['churn_rate_pct']:.2f}%")
ci4.metric(
    "Historical Revenue Exposure",
    f"₹{lifecycle_summary['revenue_at_risk_12m']:,.0f}"
)

churn_drivers = build_churn_drivers(lifecycle_data)
if not churn_drivers.empty:
    st.subheader("Customer Groups with Higher Inactivity")
    driver_view = churn_drivers.sort_values(
        "vs_overall_pp", ascending=False
    ).head(12).copy()
    driver_view["group_label"] = (
        driver_view["dimension"].astype(str) + ": " + driver_view["group"].astype(str)
    )
    fig = px.bar(
        driver_view.sort_values("churn_rate_pct"),
        x="churn_rate_pct",
        y="group_label",
        color="dimension",
        orientation="h",
        hover_data=["customers", "churned_customers", "vs_overall_pp"],
        title="90-Day Inactivity Rate by Customer Attribute",
        labels={
            "churn_rate_pct": "Inactivity / Churn Proxy Rate (%)",
            "group_label": "Customer Group",
            "dimension": "Attribute",
        },
        template="plotly_dark",
    )
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        yaxis_title="",
    )
    st.plotly_chart(fig, use_container_width=True)
    st.dataframe(
        churn_drivers.head(25).style.format({
            "churn_rate_pct": "{:.1f}%",
            "vs_overall_pp": "{:+.1f} pp",
        }),
        use_container_width=True,
        hide_index=True,
    )
else:
    st.info("Not enough customer records to calculate descriptive churn groups.")

st.subheader("Win-Back Customer List")
st.caption(
    "Prioritised using inactivity, historical paid revenue and purchase frequency. "
    "This is a review queue, not a prediction that an offer will succeed."
)
winback_columns = [
    "customer_id", "recency_days", "frequency", "lifetime_revenue",
    "revenue_last_365d", "winback_priority_score", "suggested_action",
]
available_winback_columns = [
    column for column in winback_columns if column in churned_customers.columns
]
winback = churned_customers.sort_values(
    "winback_priority_score", ascending=False
).head(100)[available_winback_columns].copy()
if not winback.empty:
    st.dataframe(
        winback.style.format({
            "recency_days": "{:.0f} days",
            "lifetime_revenue": "₹{:,.0f}",
            "revenue_last_365d": "₹{:,.0f}",
            "winback_priority_score": "{:.1f}",
        }),
        use_container_width=True,
        hide_index=True,
    )
    st.download_button(
        "Download Win-Back Customer List",
        data=winback.to_csv(index=False).encode("utf-8"),
        file_name="winback_customer_list.csv",
        mime="text/csv",
    )
else:
    st.info("No customers currently meet the 90-day churn proxy.")

# --------------------------------------------------
# RETURNS INTELLIGENCE DEEP DIVE
# --------------------------------------------------
st.divider()
st.header("↩️ Returns Intelligence")
ri1, ri2, ri3, ri4 = st.columns(4)
ri1.metric("Items Analysed", f"{return_summary['total_items']:,}")
ri2.metric("Eligible Fulfilled Items", f"{return_summary['eligible_items']:,}")
ri3.metric("Returned Items", f"{return_summary['returned_items']:,}")
ri4.metric("Recorded Refund Value", f"₹{return_summary['refund_amount']:,.0f}")

reason_data = return_summary["reasons"]
category_return_data = return_summary["category"]
left, right = st.columns(2)
with left:
    st.subheader("Return Reasons")
    if not reason_data.empty:
        fig = px.bar(
            reason_data.sort_values("returned_items"),
            x="returned_items",
            y="return_reason",
            orientation="h",
            color="refund_amount",
            title="Returned Items by Recorded Reason",
            template="plotly_dark",
        )
        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            yaxis_title="",
        )
        st.plotly_chart(fig, use_container_width=True)
        st.dataframe(reason_data, use_container_width=True, hide_index=True)
    else:
        st.info("No recorded return reasons in the selected data.")
with right:
    st.subheader("Return Rate by Category")
    if not category_return_data.empty:
        fig = px.bar(
            category_return_data.sort_values("return_rate_pct"),
            x="return_rate_pct",
            y="category",
            orientation="h",
            color="return_rate_pct",
            title="Return Rate by Product Category",
            labels={"return_rate_pct": "Return Rate (%)", "category": "Category"},
            template="plotly_dark",
        )
        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            yaxis_title="",
        )
        st.plotly_chart(fig, use_container_width=True)
        st.dataframe(
            category_return_data.style.format({
                "return_rate_pct": "{:.2f}%",
                "refund_amount": "₹{:,.0f}",
            }),
            use_container_width=True,
            hide_index=True,
        )
    else:
        st.info("No category-level return records are available.")

customer_return_patterns = return_summary["customer_patterns"]
if not customer_return_patterns.empty:
    st.subheader("Repeat Returner Review")
    st.caption(
        "Customers are ranked by recorded returned item count. This is a "
        "descriptive review list, not evidence of misuse or abuse."
    )
    st.dataframe(
        customer_return_patterns.head(20).style.format({
            "refund_amount": "₹{:,.0f}",
        }),
        use_container_width=True,
        hide_index=True,
    )

if "return_requested_date" in filtered_items.columns:
    dated_returns = filtered_items[
        filtered_items["is_returned"].astype(str).str.lower().isin(
            {"true", "1", "1.0", "yes"}
        )
    ].copy()
    dated_returns["return_requested_date"] = pd.to_datetime(
        dated_returns["return_requested_date"], errors="coerce"
    )
    dated_returns = dated_returns.dropna(subset=["return_requested_date"])
    if not dated_returns.empty:
        dated_returns["return_month"] = (
            dated_returns["return_requested_date"].dt.to_period("M").astype(str)
        )
        return_trend = (
            dated_returns.groupby("return_month", as_index=False)
            .agg(
                returned_items=("order_item_id", "count"),
                refund_amount=("refund_amount", "sum"),
            )
        )
        fig = px.line(
            return_trend,
            x="return_month",
            y="returned_items",
            markers=True,
            title="Monthly Return Requests",
            template="plotly_dark",
        )
        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            xaxis_title="Return Request Month",
            yaxis_title="Returned Items",
        )
        st.plotly_chart(fig, use_container_width=True)

# --------------------------------------------------
# RETENTION COHORTS
# --------------------------------------------------
st.divider()
st.header("📅 Retention Cohorts")
st.caption(
    "Cohorts are assigned using each customer's first eligible paid purchase. "
    "A customer is retained in a month when at least one eligible paid order "
    "is recorded in that cohort-relative month."
)

cohort_matrix, cohort_sizes = build_cohort_retention(orders)
if not cohort_matrix.empty:
    fig = px.imshow(
        cohort_matrix,
        aspect="auto",
        text_auto=True,
        color_continuous_scale="Blues",
        labels={
            "x": "Months Since First Purchase",
            "y": "Acquisition Cohort",
            "color": "Retention (%)",
        },
        title="Monthly Customer Retention Heatmap",
    )
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        font_color="#eaf2ff",
    )
    st.plotly_chart(fig, use_container_width=True)
    st.subheader("Cohort Sizes")
    st.dataframe(cohort_sizes, use_container_width=True, hide_index=True)

    cohort_revenue = build_cohort_revenue(orders)
    if not cohort_revenue.empty:
        st.subheader("Revenue by Acquisition Cohort")
        revenue_fig = px.imshow(
            cohort_revenue,
            aspect="auto",
            color_continuous_scale="Viridis",
            labels={
                "x": "Months Since First Purchase",
                "y": "Acquisition Cohort",
                "color": "Paid Revenue (₹)",
            },
            title="Recorded Paid Revenue by Cohort and Cohort Month",
        )
        revenue_fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            font_color="#eaf2ff",
        )
        st.plotly_chart(revenue_fig, use_container_width=True)
        st.download_button(
            "Download Cohort Revenue Matrix",
            data=cohort_revenue.to_csv().encode("utf-8"),
            file_name="cohort_revenue_matrix.csv",
            mime="text/csv",
        )

    st.download_button(
        "Download Cohort Retention Matrix",
        data=cohort_matrix.to_csv().encode("utf-8"),
        file_name="cohort_retention_matrix.csv",
        mime="text/csv",
    )
else:
    st.info("Cohort retention cannot be calculated from the available paid-order data.")

st.caption(
    "Lifecycle, churn and cohort metrics use full customer history. "
    "Transaction filters above apply to the executive and returns analysis, "
    "but do not truncate customer histories used for lifecycle calculations."
)

# --------------------------------------------------
# BUSINESS ANALYST ASSISTANT
# --------------------------------------------------
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

try:
    from src.business_analyst_assistant import render_business_analyst_assistant

    st.divider()
    render_business_analyst_assistant(
        orders=orders,
        items=items,
        filtered_orders=filtered_orders,
        outputs_dir=OUTPUTS_DIR
    )
except Exception as error:
    st.error(
        "Business Analyst Assistant could not be loaded. "
        "Check src/business_analyst_assistant.py. "
        f"Details: {error}"
    )

# --------------------------------------------------
# FOOTER
# --------------------------------------------------
st.divider()
st.caption(
    "Revenue Recovery Command Center  |  SQL + Python + PostgreSQL + Streamlit"
)
st.caption(
    "Data refresh: cached for 5 minutes. Use Refresh in the Streamlit menu to reload."
)
