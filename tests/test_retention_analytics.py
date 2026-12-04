import pandas as pd

from src.retention_analytics import (
    build_customer_lifecycle,
    build_cohort_retention,
    build_cohort_revenue,
    summarize_returns,
)


def sample_orders():
    return pd.DataFrame([
        {"order_id": "o1", "customer_id": "c1", "order_datetime": "2024-01-01",
         "amount_paid": 100, "order_status": "Delivered", "region": "North"},
        {"order_id": "o2", "customer_id": "c3", "order_datetime": "2024-01-05",
         "amount_paid": 100, "order_status": "Delivered", "region": "South"},
        {"order_id": "o3", "customer_id": "c2", "order_datetime": "2024-05-01",
         "amount_paid": 50, "order_status": "Delivered", "region": "West"},
        {"order_id": "o4", "customer_id": "c3", "order_datetime": "2024-06-15",
         "amount_paid": 100, "order_status": "Delivered", "region": "South"},
        {"order_id": "o5", "customer_id": "c4", "order_datetime": "2024-06-30",
         "amount_paid": 999, "order_status": "Cancelled", "region": "East"},
    ])


def test_churn_uses_mature_customers_and_excludes_cancelled_orders():
    lifecycle, summary = build_customer_lifecycle(sample_orders(), churn_days=90)
    assert summary["eligible_customers"] == 3
    assert summary["mature_customers"] == 2
    assert summary["churned_customers"] == 1
    assert summary["churn_rate_pct"] == 50.0
    assert summary["retention_rate_pct"] == 50.0
    c1 = lifecycle.set_index("customer_id").loc["c1"]
    assert bool(c1["is_churned"]) is True


def test_cohort_retention_has_month_zero_and_repeat_purchase_activity():
    matrix, sizes = build_cohort_retention(sample_orders())
    assert matrix.loc["2024-01", "Month 0"] == 100.0
    assert matrix.loc["2024-01", "Month 5"] == 50.0
    assert "2024-05" in sizes["cohort_month"].tolist()


def test_return_rate_uses_fulfilled_items_only():
    items = pd.DataFrame([
        {"order_item_id": 1, "is_returned": False, "item_status": "Delivered",
         "refund_amount": 0, "return_reason": None, "category": "A"},
        {"order_item_id": 2, "is_returned": True, "item_status": "Returned",
         "refund_amount": 50, "return_reason": "Damaged", "category": "A"},
        {"order_item_id": 3, "is_returned": False, "item_status": "Cancelled",
         "refund_amount": 0, "return_reason": None, "category": "B"},
    ])
    result = summarize_returns(items)
    assert result["total_items"] == 3
    assert result["eligible_items"] == 2
    assert result["returned_items"] == 1
    assert result["return_rate_pct"] == 50.0
    assert result["refund_amount"] == 50.0
    category_a = result["category"].set_index("category").loc["A"]
    assert category_a["eligible_items"] == 2
    assert category_a["return_rate_pct"] == 50.0


def test_cohort_revenue_matrix_uses_paid_amounts():
    revenue = build_cohort_revenue(sample_orders())
    assert revenue.loc["2024-01", "Month 0"] == 200
    assert revenue.loc["2024-01", "Month 5"] == 100
