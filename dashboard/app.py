import os
import sys
from pathlib import Path
from urllib.parse import quote_plus

import pandas as pd
import plotly.express as px
import streamlit as st
from sqlalchemy import create_engine, text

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
# DATABASE CONNECTION
# --------------------------------------------------
st.sidebar.header("Database Connection")

db_user = os.getenv("DB_USER", "postgres")
db_password = os.getenv("DB_PASSWORD")
db_host = os.getenv("DB_HOST", "127.0.0.1")
db_port = os.getenv("DB_PORT", "5432")
db_name = os.getenv("DB_NAME", "revenue_recovery_db")

if not db_password:
    st.error(
        "Database password not configured. Set DB_PASSWORD "
        "as an environment variable in PowerShell before starting the app."
    )
    st.stop()


@st.cache_resource
def get_engine(user, password, host, port, database):
    connection_url = (
        f"postgresql+psycopg2://{quote_plus(user)}:"
        f"{quote_plus(password)}@{host}:{port}/{database}"
    )
    return create_engine(connection_url, pool_pre_ping=True)


try:
    engine = get_engine(db_user, db_password, db_host, db_port, db_name)
    with engine.connect() as connection:
        connection.execute(text("SELECT 1"))
except Exception as error:
    st.error(f"Database connection failed: {error}")
    st.stop()

# --------------------------------------------------
# DATA LOADING
# --------------------------------------------------
@st.cache_data(ttl=300)
def load_data():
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
            return_reason, refund_mode, refund_amount
        FROM revenue_recovery.order_items
    """
    orders = pd.read_sql(orders_query, engine)
    items = pd.read_sql(items_query, engine)
    orders["order_datetime"] = pd.to_datetime(
        orders["order_datetime"], errors="coerce"
    )
    return orders, items


try:
    orders, items = load_data()
except Exception as error:
    st.error(f"Data loading failed: {error}")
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
        returned_items=("is_returned", lambda x: x.eq(True).sum()),
        refund_amount=("refund_amount", "sum")
    )
)
category_data["return_rate_pct"] = (
    category_data["returned_items"]
    / category_data["total_items"].replace(0, pd.NA) * 100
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
# AI BUSINESS ANALYST ASSISTANT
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
