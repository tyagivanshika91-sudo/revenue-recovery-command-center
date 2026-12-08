"""Customer lifecycle, churn, returns and cohort analytics.

All metrics are descriptive and use explicit, documented definitions.
No synthetic churn labels or inferred return reasons are created here.
"""
from __future__ import annotations

import pandas as pd


EXCLUDED_ORDER_STATUSES = {"cancelled", "rto", "rto (returned to origin)"}


def _eligible_orders(orders: pd.DataFrame) -> pd.DataFrame:
    required = {"order_id", "customer_id", "order_datetime", "amount_paid"}
    missing = required.difference(orders.columns)
    if missing:
        raise ValueError(f"Orders data is missing required columns: {sorted(missing)}")

    data = orders.copy()
    data["order_datetime"] = pd.to_datetime(data["order_datetime"], errors="coerce")
    data["amount_paid"] = pd.to_numeric(data["amount_paid"], errors="coerce").fillna(0)
    data = data.dropna(subset=["order_id", "customer_id", "order_datetime"])

    if "order_status" in data.columns:
        status = data["order_status"].astype(str).str.strip().str.lower()
        data = data[~status.isin(EXCLUDED_ORDER_STATUSES)]

    data = data[data["amount_paid"] > 0].copy()
    return data


def build_customer_lifecycle(
    orders: pd.DataFrame,
    churn_days: int = 90,
    at_risk_days: int = 60,
) -> tuple[pd.DataFrame, dict]:
    """Return customer-level lifecycle data and transparent KPI definitions.

    Churn is a proxy: a mature customer (first eligible purchase at least
    churn_days before the dataset end) with no eligible purchase in the last
    churn_days. This is not an observed cancellation/churn label.
    """
    if churn_days <= 0 or at_risk_days <= 0 or at_risk_days >= churn_days:
        raise ValueError("Require 0 < at_risk_days < churn_days.")

    data = _eligible_orders(orders)
    if data.empty:
        empty = pd.DataFrame()
        return empty, {
            "dataset_end": None,
            "eligible_customers": 0,
            "mature_customers": 0,
            "churned_customers": 0,
            "churn_rate_pct": 0.0,
            "retention_rate_pct": 0.0,
            "revenue_at_risk_12m": 0.0,
            "churn_days": churn_days,
        }

    data_end = data["order_datetime"].max().normalize()
    cutoff_365 = data_end - pd.Timedelta(days=364)
    mature_cutoff = data_end - pd.Timedelta(days=churn_days)

    data = data.sort_values("order_datetime")
    agg = (
        data.groupby("customer_id", as_index=False)
        .agg(
            first_order_date=("order_datetime", "min"),
            last_order_date=("order_datetime", "max"),
            frequency=("order_id", "nunique"),
            lifetime_revenue=("amount_paid", "sum"),
        )
    )
    recent_revenue = (
        data[data["order_datetime"] >= cutoff_365]
        .groupby("customer_id")["amount_paid"]
        .sum()
        .rename("revenue_last_365d")
    )
    agg = agg.merge(recent_revenue, on="customer_id", how="left")
    agg["revenue_last_365d"] = agg["revenue_last_365d"].fillna(0.0)
    agg["recency_days"] = (data_end - agg["last_order_date"].dt.normalize()).dt.days
    agg["is_mature_customer"] = agg["first_order_date"].dt.normalize() <= mature_cutoff
    agg["is_churned"] = (
        agg["is_mature_customer"] & (agg["recency_days"] >= churn_days)
    )

    agg["lifecycle_status"] = "Active"
    agg.loc[agg["recency_days"] >= at_risk_days, "lifecycle_status"] = "At Risk"
    agg.loc[~agg["is_mature_customer"], "lifecycle_status"] = "New"
    agg.loc[agg["is_churned"], "lifecycle_status"] = "Churned"

    # Attach latest known customer attributes for descriptive driver analysis.

    # Attach latest known customer attributes for descriptive driver analysis.
    attribute_columns = [
        c for c in [
            "gender",
            "age",
            "region",
            "state",
            "city_tier",
            "is_plus_member",
            "device",
            "payment_method",
        ]
        if c in data.columns
    ]

    if attribute_columns:
        latest = (
            data.sort_values("order_datetime")
            .groupby("customer_id", as_index=False)
            .tail(1)[["customer_id"] + attribute_columns]
        )
        agg = agg.merge(latest, on="customer_id", how="left")

    mature = agg[agg["is_mature_customer"]]
    mature_count = int(mature["customer_id"].nunique())
    churned_count = int(mature["is_churned"].sum())
    churn_rate = (churned_count / mature_count * 100) if mature_count else 0.0
    revenue_at_risk = float(
        agg.loc[agg["is_churned"], "revenue_last_365d"].sum()
    )

    summary = {
        "dataset_end": data_end,
        "eligible_customers": int(agg["customer_id"].nunique()),
        "mature_customers": mature_count,
        "churned_customers": churned_count,
        "churn_rate_pct": churn_rate,
        "retention_rate_pct": 100.0 - churn_rate if mature_count else 0.0,
        "revenue_at_risk_12m": revenue_at_risk,
        "churn_days": churn_days,
        "at_risk_days": at_risk_days,
    }


    # Transparent win-back ranking heuristic.
    # This score prioritises customers for review; it is not a
    # prediction of campaign response or recovered revenue.
    for col in ["recency_days", "lifetime_revenue", "frequency"]:
        rank = agg[col].rank(pct=True) * 100
        agg[f"{col}_score"] = rank.fillna(0)

    agg["winback_priority_score"] = (
        0.50 * agg["recency_days_score"]
        + 0.30 * agg["lifetime_revenue_score"]
        + 0.20 * agg["frequency_score"]
    ).round(2)

    # Calculate the high-value threshold using churned customers only.
    churned_customers = agg[agg["is_churned"]]
    high_value_cutoff = (
        churned_customers["lifetime_revenue"].quantile(0.75)
        if not churned_customers.empty
        else float("inf")
    )

    def recovery_action(row):
        if not row["is_churned"]:
            if row["lifecycle_status"] == "At Risk":
                return "Early engagement message"
            return "Continue regular engagement"

        if row["lifetime_revenue"] >= high_value_cutoff:
            return "Personalised high-value win-back offer"

        if row["frequency"] >= 2:
            return "Loyalty or repeat-purchase incentive"

        return "Low-cost reactivation reminder"

    agg["suggested_action"] = agg.apply(recovery_action, axis=1)

    return agg.sort_values(
        ["is_churned", "winback_priority_score"],
        ascending=[False, False],
    ).reset_index(drop=True), summary


def build_churn_drivers(
    lifecycle: pd.DataFrame,
    min_customers: int = 30,
) -> pd.DataFrame:
    """Descriptive churn-rate differences by available customer attributes."""
    if lifecycle.empty or "is_mature_customer" not in lifecycle.columns:
        return pd.DataFrame()

    mature = lifecycle[lifecycle["is_mature_customer"]].copy()
    if mature.empty:
        return pd.DataFrame()

    dimensions = [
        c for c in ["region", "city_tier", "gender", "is_plus_member",
                    "device", "payment_method"]
        if c in mature.columns
    ]
    overall_rate = mature["is_churned"].mean() * 100
    records = []
    for dimension in dimensions:
        subset = mature.dropna(subset=[dimension])
        grouped = (
            subset.groupby(dimension, dropna=False)
            .agg(
                customers=("customer_id", "nunique"),
                churned_customers=("is_churned", "sum"),
                churn_rate_pct=("is_churned", "mean"),
            )
            .reset_index()
        )
        grouped = grouped[grouped["customers"] >= min_customers]
        for _, row in grouped.iterrows():
            rate = float(row["churn_rate_pct"] * 100)
            records.append({
                "dimension": dimension,
                "group": str(row[dimension]),
                "customers": int(row["customers"]),
                "churned_customers": int(row["churned_customers"]),
                "churn_rate_pct": rate,
                "vs_overall_pp": rate - overall_rate,
            })
    if not records:
        return pd.DataFrame(columns=[
            "dimension", "group", "customers", "churned_customers",
            "churn_rate_pct", "vs_overall_pp"
        ])
    return pd.DataFrame(records).sort_values(
        ["churn_rate_pct", "customers"], ascending=[False, False]
    ).reset_index(drop=True)


def build_cohort_retention(orders: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Build monthly cohort retention matrix from eligible paid orders.

    Month 0 is the acquisition month. A customer is retained in a month if
    at least one eligible paid order is recorded in that cohort-relative month.
    """
    data = _eligible_orders(orders)
    if data.empty:
        return pd.DataFrame(), pd.DataFrame()

    data["order_month"] = data["order_datetime"].dt.to_period("M")
    first_purchase = (
        data.groupby("customer_id")["order_datetime"]
        .min().dt.to_period("M")
        .rename("cohort_month")
    )
    data = data.join(first_purchase, on="customer_id")
    data["cohort_index"] = (
        (data["order_month"].dt.year - data["cohort_month"].dt.year) * 12
        + data["order_month"].dt.month - data["cohort_month"].dt.month
    )

    cohort_counts = (
        data.groupby(["cohort_month", "cohort_index"])["customer_id"]
        .nunique()
        .reset_index(name="customers")
    )
    cohort_sizes = (
        data.groupby("cohort_month")["customer_id"]
        .nunique()
        .rename("cohort_size")
    )
    retention = cohort_counts.join(
        cohort_sizes, on="cohort_month"
    )
    retention["retention_pct"] = (
        retention["customers"] / retention["cohort_size"] * 100
    )
    matrix = retention.pivot(
        index="cohort_month",
        columns="cohort_index",
        values="retention_pct"
    ).sort_index()
    matrix.index = matrix.index.astype(str)
    matrix.columns = [f"Month {int(c)}" for c in matrix.columns]
    matrix = matrix.round(1)

    sizes = cohort_sizes.reset_index()
    sizes["cohort_month"] = sizes["cohort_month"].astype(str)
    return matrix, sizes


def build_cohort_revenue(orders: pd.DataFrame) -> pd.DataFrame:
    """Build a cohort-by-relative-month matrix of recorded paid revenue."""
    data = _eligible_orders(orders)
    if data.empty:
        return pd.DataFrame()

    data["order_month"] = data["order_datetime"].dt.to_period("M")
    first_purchase = (
        data.groupby("customer_id")["order_datetime"]
        .min().dt.to_period("M")
        .rename("cohort_month")
    )
    data = data.join(first_purchase, on="customer_id")
    data["cohort_index"] = (
        (data["order_month"].dt.year - data["cohort_month"].dt.year) * 12
        + data["order_month"].dt.month - data["cohort_month"].dt.month
    )
    revenue = (
        data.groupby(["cohort_month", "cohort_index"])["amount_paid"]
        .sum()
        .unstack("cohort_index")
        .sort_index()
    )
    revenue.index = revenue.index.astype(str)
    revenue.columns = [f"Month {int(c)}" for c in revenue.columns]
    return revenue.round(2)


def summarize_returns(items: pd.DataFrame) -> dict:
    """Summarize observed item returns; does not infer missing reasons."""
    required = {"order_item_id", "is_returned"}
    missing = required.difference(items.columns)
    if missing:
        raise ValueError(f"Items data is missing required columns: {sorted(missing)}")

    data = items.copy()
    returned = data["is_returned"].astype(str).str.strip().str.lower().isin(
        {"true", "1", "1.0", "yes", "y"}
    )
    data["is_returned_clean"] = returned
    if "item_status" in data.columns:
        item_status = data["item_status"].astype(str).str.strip().str.lower()
        data["is_eligible_fulfilled"] = item_status.isin({"delivered", "returned"})
    else:
        data["is_eligible_fulfilled"] = True
    data["refund_amount"] = pd.to_numeric(
        data.get("refund_amount", 0), errors="coerce"
    ).fillna(0)

    total_items = int(len(data))
    returned_items = int(returned.sum())
    eligible_items = int(data["is_eligible_fulfilled"].sum())
    reasons = pd.DataFrame()
    if "return_reason" in data.columns:
        reasons = (
            data.loc[returned & data["return_reason"].notna()]
            .groupby("return_reason", as_index=False)
            .agg(
                returned_items=("order_item_id", "count"),
                refund_amount=("refund_amount", "sum")
            )
            .sort_values("returned_items", ascending=False)
        )

    category = pd.DataFrame()
    if "category" in data.columns:
        category = (
            data.groupby("category", as_index=False)
            .agg(
                total_items=("order_item_id", "count"),
                eligible_items=("is_eligible_fulfilled", "sum"),
                returned_items=("is_returned_clean", "sum"),
                refund_amount=("refund_amount", "sum")
            )
        )
        category["return_rate_pct"] = (
            category["returned_items"] / category["eligible_items"].replace(0, float("nan")) * 100
        ).fillna(0).round(2)

    customer_patterns = pd.DataFrame()
    if "customer_id" in data.columns:
        customer_patterns = (
            data.loc[returned & data["customer_id"].notna()]
            .groupby("customer_id", as_index=False)
            .agg(
                returned_items=("order_item_id", "count"),
                refund_amount=("refund_amount", "sum"),
                categories_affected=("category", "nunique")
                if "category" in data.columns else ("order_item_id", "count"),
            )
            .sort_values(["returned_items", "refund_amount"], ascending=False)
        )

    return {
        "total_items": total_items,
        "eligible_items": eligible_items,
        "returned_items": returned_items,
        "return_rate_pct": (returned_items / eligible_items * 100) if eligible_items else 0.0,
        "refund_amount": float(data.loc[returned, "refund_amount"].sum()),
        "reasons": reasons,
        "category": category.sort_values("refund_amount", ascending=False)
        if not category.empty else category,
        "customer_patterns": customer_patterns,
    }

