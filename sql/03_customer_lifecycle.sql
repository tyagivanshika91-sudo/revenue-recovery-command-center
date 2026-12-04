-- Customer lifecycle, churn proxy, revenue exposure and cohort retention.
-- Anchor all recency calculations to the latest eligible paid order in the data,
-- not CURRENT_DATE, so historical datasets remain reproducible.

SET search_path TO revenue_recovery, public;

-- 1. Customer lifecycle and 90-day churn proxy.
WITH eligible_orders AS (
    SELECT
        order_id,
        customer_id,
        order_datetime,
        amount_paid
    FROM orders
    WHERE customer_id IS NOT NULL
      AND order_datetime IS NOT NULL
      AND COALESCE(amount_paid, 0) > 0
      AND LOWER(COALESCE(order_status, '')) NOT IN (
          'cancelled', 'rto', 'rto (returned to origin)'
      )
),
dataset_clock AS (
    SELECT MAX(order_datetime)::date AS dataset_end
    FROM eligible_orders
),
customer_lifecycle AS (
    SELECT
        customer_id,
        MIN(order_datetime)::date AS first_order_date,
        MAX(order_datetime)::date AS last_order_date,
        COUNT(DISTINCT order_id) AS frequency,
        SUM(amount_paid) AS lifetime_revenue,
        SUM(amount_paid) FILTER (
            WHERE order_datetime::date >=
                (SELECT dataset_end FROM dataset_clock) - INTERVAL '364 days'
        ) AS revenue_last_365d
    FROM eligible_orders
    GROUP BY customer_id
)
SELECT
    c.*,
    d.dataset_end,
    d.dataset_end - c.last_order_date AS recency_days,
    CASE
        WHEN c.first_order_date <= d.dataset_end - INTERVAL '90 days'
         AND c.last_order_date <= d.dataset_end - INTERVAL '90 days'
        THEN TRUE ELSE FALSE
    END AS is_churned_90d
FROM customer_lifecycle c
CROSS JOIN dataset_clock d
ORDER BY recency_days DESC;


-- 2. Churn rate among mature customers only.
WITH eligible_orders AS (
    SELECT customer_id, order_datetime
    FROM orders
    WHERE customer_id IS NOT NULL
      AND order_datetime IS NOT NULL
      AND COALESCE(amount_paid, 0) > 0
      AND LOWER(COALESCE(order_status, '')) NOT IN (
          'cancelled', 'rto', 'rto (returned to origin)'
      )
),
clock AS (SELECT MAX(order_datetime)::date AS dataset_end FROM eligible_orders),
lifecycle AS (
    SELECT
        customer_id,
        MIN(order_datetime)::date AS first_order_date,
        MAX(order_datetime)::date AS last_order_date
    FROM eligible_orders
    GROUP BY customer_id
),
mature AS (
    SELECT
        l.*,
        (l.last_order_date <= c.dataset_end - INTERVAL '90 days') AS is_churned
    FROM lifecycle l CROSS JOIN clock c
    WHERE l.first_order_date <= c.dataset_end - INTERVAL '90 days'
)
SELECT
    COUNT(*) AS mature_customers,
    COUNT(*) FILTER (WHERE is_churned) AS churned_customers,
    ROUND(
        100.0 * COUNT(*) FILTER (WHERE is_churned) / NULLIF(COUNT(*), 0),
        2
    ) AS churn_rate_pct
FROM mature;


-- 3. Return rate by fulfilled item status and category.
SELECT
    category,
    COUNT(*) FILTER (
        WHERE LOWER(COALESCE(item_status, '')) IN ('delivered', 'returned')
    ) AS eligible_fulfilled_items,
    COUNT(*) FILTER (WHERE is_returned IS TRUE) AS returned_items,
    ROUND(
        100.0 * COUNT(*) FILTER (WHERE is_returned IS TRUE)
        / NULLIF(
            COUNT(*) FILTER (
                WHERE LOWER(COALESCE(item_status, '')) IN ('delivered', 'returned')
            ), 0
        ),
        2
    ) AS return_rate_pct,
    SUM(COALESCE(refund_amount, 0)) FILTER (
        WHERE is_returned IS TRUE
    ) AS recorded_refund_amount
FROM order_items
GROUP BY category
ORDER BY recorded_refund_amount DESC;


-- 4. Monthly cohort retention.
WITH eligible_orders AS (
    SELECT
        customer_id,
        order_id,
        DATE_TRUNC('month', order_datetime)::date AS order_month
    FROM orders
    WHERE customer_id IS NOT NULL
      AND order_datetime IS NOT NULL
      AND COALESCE(amount_paid, 0) > 0
      AND LOWER(COALESCE(order_status, '')) NOT IN (
          'cancelled', 'rto', 'rto (returned to origin)'
      )
),
customer_cohorts AS (
    SELECT customer_id, MIN(order_month) AS cohort_month
    FROM eligible_orders
    GROUP BY customer_id
),
activity AS (
    SELECT DISTINCT
        o.customer_id,
        c.cohort_month,
        o.order_month,
        (
            (EXTRACT(YEAR FROM o.order_month) - EXTRACT(YEAR FROM c.cohort_month)) * 12
            + EXTRACT(MONTH FROM o.order_month) - EXTRACT(MONTH FROM c.cohort_month)
        )::integer AS cohort_index
    FROM eligible_orders o
    JOIN customer_cohorts c USING (customer_id)
),
cohort_sizes AS (
    SELECT cohort_month, COUNT(DISTINCT customer_id) AS cohort_size
    FROM customer_cohorts
    GROUP BY cohort_month
),
cohort_activity AS (
    SELECT
        cohort_month,
        cohort_index,
        COUNT(DISTINCT customer_id) AS active_customers
    FROM activity
    GROUP BY cohort_month, cohort_index
)
SELECT
    a.cohort_month,
    a.cohort_index,
    s.cohort_size,
    a.active_customers,
    ROUND(100.0 * a.active_customers / NULLIF(s.cohort_size, 0), 2)
        AS retention_pct
FROM cohort_activity a
JOIN cohort_sizes s USING (cohort_month)
ORDER BY a.cohort_month, a.cohort_index;


-- 5. Historical revenue exposure among customers inactive for 90+ days.
-- This is a historical exposure proxy, not forecast revenue or guaranteed loss.
WITH eligible_orders AS (
    SELECT customer_id, order_datetime, amount_paid
    FROM orders
    WHERE customer_id IS NOT NULL
      AND order_datetime IS NOT NULL
      AND COALESCE(amount_paid, 0) > 0
      AND LOWER(COALESCE(order_status, '')) NOT IN (
          'cancelled', 'rto', 'rto (returned to origin)'
      )
),
clock AS (SELECT MAX(order_datetime)::date AS dataset_end FROM eligible_orders),
lifecycle AS (
    SELECT
        customer_id,
        MIN(order_datetime)::date AS first_order_date,
        MAX(order_datetime)::date AS last_order_date,
        SUM(amount_paid) FILTER (
            WHERE order_datetime::date >=
                (SELECT dataset_end FROM clock) - INTERVAL '364 days'
        ) AS revenue_last_365d
    FROM eligible_orders
    GROUP BY customer_id
)
SELECT
    COUNT(*) AS churned_customers,
    SUM(COALESCE(l.revenue_last_365d, 0)) AS historical_revenue_exposure_12m
FROM lifecycle l
CROSS JOIN clock c
WHERE l.first_order_date <= c.dataset_end - INTERVAL '90 days'
  AND l.last_order_date <= c.dataset_end - INTERVAL '90 days';


-- 6. Paid revenue by acquisition cohort and cohort-relative month.
WITH eligible_orders AS (
    SELECT
        customer_id,
        order_datetime,
        amount_paid,
        DATE_TRUNC('month', order_datetime)::date AS order_month
    FROM orders
    WHERE customer_id IS NOT NULL
      AND order_datetime IS NOT NULL
      AND COALESCE(amount_paid, 0) > 0
      AND LOWER(COALESCE(order_status, '')) NOT IN (
          'cancelled', 'rto', 'rto (returned to origin)'
      )
),
customer_cohorts AS (
    SELECT customer_id, MIN(order_month) AS cohort_month
    FROM eligible_orders
    GROUP BY customer_id
)
SELECT
    c.cohort_month,
    o.order_month,
    (
        (EXTRACT(YEAR FROM o.order_month) - EXTRACT(YEAR FROM c.cohort_month)) * 12
        + EXTRACT(MONTH FROM o.order_month) - EXTRACT(MONTH FROM c.cohort_month)
    )::integer AS cohort_index,
    SUM(o.amount_paid) AS recorded_paid_revenue
FROM eligible_orders o
JOIN customer_cohorts c USING (customer_id)
GROUP BY c.cohort_month, o.order_month
ORDER BY c.cohort_month, cohort_index;
