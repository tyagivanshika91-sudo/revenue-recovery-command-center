
SET search_path TO revenue_recovery, public;

-- 1. Overall business performance
SELECT
    COUNT(*) AS total_orders,
    COUNT(DISTINCT customer_id) AS unique_customers,
    SUM(order_value) AS total_order_value,
    SUM(amount_paid) AS total_amount_paid,
    ROUND(AVG(order_value), 2) AS average_order_value
FROM orders;


-- 2. Order status analysis
SELECT
    order_status,
    COUNT(*) AS total_orders,
    ROUND(
        100.0 * COUNT(*) / SUM(COUNT(*)) OVER (),
        2
    ) AS percentage
FROM orders
GROUP BY order_status
ORDER BY total_orders DESC;


-- 3. Monthly revenue trend
SELECT
    DATE_TRUNC('month', order_datetime)::date AS order_month,
    COUNT(*) AS total_orders,
    SUM(order_value) AS total_order_value,
    SUM(amount_paid) AS total_amount_paid
FROM orders
GROUP BY 1
ORDER BY 1;


-- 4. Return and refund analysis by category
SELECT
    category,
    COUNT(*) AS total_items,
    COUNT(*) FILTER (
        WHERE LOWER(COALESCE(item_status, '')) IN ('delivered', 'returned')
    ) AS eligible_fulfilled_items,
    COUNT(*) FILTER (
        WHERE is_returned IS TRUE
    ) AS returned_items,
    ROUND(
        100.0 * COUNT(*) FILTER (
            WHERE is_returned IS TRUE
        ) / NULLIF(
            COUNT(*) FILTER (
                WHERE LOWER(COALESCE(item_status, '')) IN ('delivered', 'returned')
            ), 0
        ),
        2
    ) AS return_rate_pct,
    SUM(COALESCE(refund_amount, 0)) FILTER (
        WHERE is_returned IS TRUE
    ) AS total_refund_amount
FROM order_items
GROUP BY category
ORDER BY total_refund_amount DESC;


-- 5. Delivery performance
SELECT
    COUNT(*) FILTER (
        WHERE is_late_delivery IS NOT NULL
    ) AS orders_with_delivery_data,
    COUNT(*) FILTER (
        WHERE is_late_delivery IS TRUE
    ) AS late_orders,
    ROUND(
        100.0 * COUNT(*) FILTER (
            WHERE is_late_delivery IS TRUE
        ) / NULLIF(
            COUNT(*) FILTER (
                WHERE is_late_delivery IS NOT NULL
            ), 0
        ),
        2
    ) AS late_delivery_rate_pct
FROM orders;


-- 6. Return reasons
SELECT
    return_reason,
    COUNT(*) AS returned_item_count,
    SUM(COALESCE(refund_amount, 0)) AS refund_amount
FROM order_items
WHERE is_returned IS TRUE
GROUP BY return_reason
ORDER BY returned_item_count DESC;


-- 7. Refund analysis by refund mode
SELECT
    refund_mode,
    COUNT(*) AS refund_records,
    SUM(COALESCE(refund_amount, 0)) AS total_refund_amount
FROM order_items
WHERE refund_amount IS NOT NULL
GROUP BY refund_mode
ORDER BY total_refund_amount DESC;


-- 8. Customer-level recovery opportunities
SELECT
    customer_id,
    COUNT(*) AS total_orders,
    SUM(order_value) AS total_order_value,
    SUM(amount_paid) AS total_amount_paid,
    SUM(order_value - amount_paid) AS unpaid_value
FROM orders
GROUP BY customer_id
HAVING SUM(order_value - amount_paid) > 0
ORDER BY unpaid_value DESC
LIMIT 20;
