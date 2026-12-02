
import os
import pandas as pd

# --------------------------------------------------
# CUSTOMER RECOVERY PRIORITY ENGINE
# --------------------------------------------------

print("=" * 60)
print("EXPLAINABLE CUSTOMER RECOVERY PRIORITY ENGINE")
print("=" * 60)

INPUT_FILE = "outputs/customer_segments.csv"
OUTPUT_FILE = "outputs/customer_recovery_priority.csv"
SUMMARY_FILE = "outputs/recovery_priority_summary.csv"

if not os.path.exists(INPUT_FILE):
    raise FileNotFoundError(
        f"Input file not found: {INPUT_FILE}. "
        "Run customer_segmentation.py first."
    )

print("\nLoading customer RFM data...")

df = pd.read_csv(INPUT_FILE)

required_columns = [
    "customer_id", "recency", "frequency", "monetary"
]

missing = [col for col in required_columns if col not in df.columns]

if missing:
    raise ValueError(f"Missing required columns: {missing}")

df = df.dropna(subset=required_columns).copy()

# --------------------------------------------------
# COMPONENT SCORES
# Percentile ranking gives each customer a relative
# score compared with other customers in this dataset.
# --------------------------------------------------

print("Calculating priority component scores...")

df["recency_score"] = (
    df["recency"].rank(pct=True) * 100
)

df["monetary_score"] = (
    df["monetary"].rank(pct=True) * 100
)

df["frequency_score"] = (
    df["frequency"].rank(pct=True) * 100
)

# --------------------------------------------------
# WEIGHTED PRIORITY SCORE
# --------------------------------------------------

df["priority_score"] = (
    df["recency_score"] * 0.40
    + df["monetary_score"] * 0.35
    + df["frequency_score"] * 0.25
).round(2)

# --------------------------------------------------
# PRIORITY CLASSIFICATION
# --------------------------------------------------

def assign_priority(score):
    if score >= 70:
        return "High"
    elif score >= 40:
        return "Medium"
    return "Low"


df["priority"] = df["priority_score"].apply(assign_priority)

# --------------------------------------------------
# EXPLAINABLE BUSINESS REASONS
# --------------------------------------------------

def generate_reasons(row):
    reasons = []

    if row["recency_score"] >= 70:
        reasons.append("Long time since last purchase")

    if row["monetary_score"] >= 70:
        reasons.append("High historical spending")

    if row["frequency_score"] >= 70:
        reasons.append("Strong previous purchase frequency")

    if not reasons:
        reasons.append("No standout historical engagement signal")

    return " | ".join(reasons)


df["priority_reasons"] = df.apply(generate_reasons, axis=1)

# --------------------------------------------------
# SORT AND SAVE CUSTOMER RESULTS
# --------------------------------------------------

df = df.sort_values(
    "priority_score",
    ascending=False
)

output_columns = [
    "customer_id",
    "recency",
    "frequency",
    "monetary",
    "recency_score",
    "monetary_score",
    "frequency_score",
    "priority_score",
    "priority",
    "priority_reasons"
]

df[output_columns].to_csv(OUTPUT_FILE, index=False)

# --------------------------------------------------
# PRIORITY SUMMARY
# --------------------------------------------------

summary = (
    df.groupby("priority", as_index=False)
    .agg(
        customers=("customer_id", "nunique"),
        avg_priority_score=("priority_score", "mean"),
        avg_recency=("recency", "mean"),
        avg_frequency=("frequency", "mean"),
        avg_monetary=("monetary", "mean")
    )
)

priority_order = ["High", "Medium", "Low"]

summary["priority"] = pd.Categorical(
    summary["priority"],
    categories=priority_order,
    ordered=True
)

summary = summary.sort_values("priority")

summary["priority"] = summary["priority"].astype(str)

summary.to_csv(SUMMARY_FILE, index=False)

# --------------------------------------------------
# RESULTS
# --------------------------------------------------

print("\nPRIORITY DISTRIBUTION")
print(
    df["priority"]
    .value_counts()
    .reindex(priority_order, fill_value=0)
    .to_string()
)

print("\nPRIORITY SUMMARY")
print(summary.to_string(index=False))

print("\nTOP 10 HIGH-PRIORITY CUSTOMERS")
print(
    df[output_columns]
    .head(10)
    .to_string(index=False)
)

print("\nOUTPUT FILES SAVED:")
print(os.path.abspath(OUTPUT_FILE))
print(os.path.abspath(SUMMARY_FILE))

print("\nSUCCESS: RECOVERY PRIORITY ENGINE COMPLETE!")

# --------------------------------------------------
# EXPLAINABLE CUSTOMER RECOVERY PRIORITY
# --------------------------------------------------
st.divider()
st.header("🎯 Explainable Customer Recovery Priority")

st.caption(
    "Ranks customers for potential re-engagement using historical "
    "inactivity, spending and purchase frequency. "
    "This is a prioritisation score, not a prediction of recovered revenue."
)

PRIORITY_FILE = "outputs/customer_recovery_priority.csv"

if os.path.exists(PRIORITY_FILE):

    @st.cache_data(ttl=300)
    def load_recovery_priority():
        return pd.read_csv(PRIORITY_FILE)

    priority_data = load_recovery_priority()

    # Apply the current dashboard customer filters
    eligible_priority_orders = filtered_orders[
        (~filtered_orders["order_status"].isin(["Cancelled", "RTO"]))
        & (filtered_orders["amount_paid"] > 0)
    ].copy()

    eligible_priority_customers = (
        eligible_priority_orders["customer_id"]
        .dropna()
        .astype(str)
        .unique()
    )

    priority_view = priority_data[
        priority_data["customer_id"].astype(str).isin(
            eligible_priority_customers
        )
    ].copy()

    if priority_view.empty:
        st.warning(
            "No recovery priority records match the current filters."
        )
    else:
        # Priority KPIs
        priority_counts = priority_view["priority"].value_counts()

        high_count = priority_counts.get("High", 0)
        medium_count = priority_counts.get("Medium", 0)
        low_count = priority_counts.get("Low", 0)

        p1, p2, p3, p4 = st.columns(4)

        p1.metric("Scored Customers", f"{len(priority_view):,}")
        p2.metric("High Priority", f"{high_count:,}")
        p3.metric("Medium Priority", f"{medium_count:,}")
        p4.metric("Low Priority", f"{low_count:,}")

        # Priority distribution
        st.subheader("Recovery Priority Distribution")

        priority_distribution = (
            priority_view["priority"]
            .value_counts()
            .reindex(["High", "Medium", "Low"], fill_value=0)
            .rename_axis("Priority")
            .reset_index(name="Customers")
        )

        c1, c2 = st.columns(2)

        with c1:
            fig = px.pie(
                priority_distribution,
                names="Priority",
                values="Customers",
                hole=0.45,
                title="Customer Priority Distribution"
            )
            st.plotly_chart(fig, use_container_width=True)

        with c2:
            fig = px.bar(
                priority_distribution,
                x="Priority",
                y="Customers",
                color="Priority",
                title="Customers by Recovery Priority",
                category_orders={
                    "Priority": ["High", "Medium", "Low"]
                }
            )
            st.plotly_chart(fig, use_container_width=True)

        # Score analysis
        st.subheader("Customer Priority Score Analysis")

        fig = px.histogram(
            priority_view,
            x="priority_score",
            color="priority",
            nbins=25,
            title="Distribution of Customer Priority Scores",
            labels={
                "priority_score": "Priority Score",
                "priority": "Priority Level"
            }
        )
        st.plotly_chart(fig, use_container_width=True)

        # Component explanation
        st.subheader("How the Priority Score Works")

        st.markdown(
            """
            | Component | Weight | Business meaning |
            |---|---:|---|
            | Recency score | 40% | Longer inactivity receives a higher score |
            | Monetary score | 35% | Higher historical spending receives a higher score |
            | Frequency score | 25% | More previous purchases receive a higher score |
            
            **Classification:** High = 70 or above; Medium = 40–69.99;
            Low = below 40.
            """
        )

        # Customer explorer
        st.subheader("Recovery Priority Customer Explorer")

        selected_priority = st.selectbox(
            "Filter by Priority",
            ["All", "High", "Medium", "Low"],
            key="recovery_priority_filter"
        )

        customer_priority_view = priority_view.copy()

        if selected_priority != "All":
            customer_priority_view = customer_priority_view[
                customer_priority_view["priority"] == selected_priority
            ]

        customer_search = st.text_input(
            "Search Customer ID",
            placeholder="Enter customer ID...",
            key="recovery_customer_search"
        )

        if customer_search:
            customer_priority_view = customer_priority_view[
                customer_priority_view["customer_id"]
                .astype(str)
                .str.contains(customer_search, case=False, na=False)
            ]

        st.dataframe(
            customer_priority_view.sort_values(
                "priority_score", ascending=False
            )[
                [
                    "customer_id",
                    "recency",
                    "frequency",
                    "monetary",
                    "priority_score",
                    "priority",
                    "priority_reasons"
                ]
            ].style.format({
                "recency": "{:.0f} days",
                "frequency": "{:.0f}",
                "monetary": "₹{:,.2f}",
                "priority_score": "{:.2f}"
            }),
            use_container_width=True,
            hide_index=True
        )

        st.caption(
            "Scores are calculated on the full customer dataset using "
            "the RFM reference date. Dashboard filters select customers "
            "but do not recalculate their original scores. "
            "High priority indicates a potential re-engagement opportunity, "
            "not confirmed recoverable revenue."
        )

else:
    st.warning(
        "Recovery priority file not found. "
        "Run python models\\recovery_priority.py first."
    )
