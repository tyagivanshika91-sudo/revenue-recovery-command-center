
-- =====================================================
-- REVENUE RECOVERY COMMAND CENTER
-- PostgreSQL Database Schema
-- =====================================================

-- 1. Create schema
CREATE SCHEMA IF NOT EXISTS revenue_recovery;

SET search_path TO revenue_recovery, public;

-- =====================================================
-- 2. ORDERS TABLE
-- One row per order
-- =====================================================

CREATE TABLE IF NOT EXISTS orders (
    order_id VARCHAR(30) PRIMARY KEY,
    order_datetime TIMESTAMP NOT NULL,
    customer_id VARCHAR(30) NOT NULL,

    gender VARCHAR(30),
    age INTEGER,
    city VARCHAR(100),
    state VARCHAR(100),
    region VARCHAR(50),
    city_tier VARCHAR(30),
    signup_date DATE,

    is_plus_member BOOLEAN,
    sale_event VARCHAR(100),
    device VARCHAR(50),
    payment_method VARCHAR(50),
    coupon_used BOOLEAN,

    coupon_discount NUMERIC(14,2),
    shipping_fee NUMERIC(14,2),
    cod_fee NUMERIC(14,2),
    items_count INTEGER,

    order_value NUMERIC(14,2),
    amount_paid NUMERIC(14,2),

    courier_partner VARCHAR(100),
    promised_delivery_days INTEGER,
    shipped_datetime TIMESTAMP,
    delivered_datetime TIMESTAMP,
    actual_delivery_days NUMERIC(10,2),
    is_late_delivery BOOLEAN,

    order_status VARCHAR(50),
    cancel_reason TEXT,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- =====================================================
-- 3. ORDER ITEMS TABLE
-- One row per order item
-- Composite primary key
-- =====================================================

CREATE TABLE IF NOT EXISTS order_items (
    order_id VARCHAR(30) NOT NULL,
    order_item_id INTEGER NOT NULL,

    product_id VARCHAR(50),
    category VARCHAR(100),
    sub_category VARCHAR(100),
    brand VARCHAR(100),
    is_size_based BOOLEAN,

    product_avg_rating NUMERIC(5,2),
    product_rating_count INTEGER,

    seller_id VARCHAR(50),
    seller_rating NUMERIC(5,2),
    fulfilled_by VARCHAR(100),

    quantity INTEGER,
    mrp NUMERIC(14,2),
    discount_pct NUMERIC(8,2),
    selling_price NUMERIC(14,2),
    item_total NUMERIC(14,2),

    item_status VARCHAR(50),
    is_returned BOOLEAN,
    review_rating NUMERIC(5,2),

    return_id VARCHAR(50),
    return_requested_date DATE,
    days_to_return NUMERIC(10,2),
    return_reason TEXT,
    return_status VARCHAR(50),

    refund_mode VARCHAR(50),
    refund_amount NUMERIC(14,2),
    refund_days NUMERIC(10,2),

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT pk_order_items
        PRIMARY KEY (order_id, order_item_id),

    CONSTRAINT fk_order_items_orders
        FOREIGN KEY (order_id)
        REFERENCES orders(order_id)
);

-- =====================================================
-- 4. INDEXES FOR ANALYTICS PERFORMANCE
-- =====================================================

CREATE INDEX IF NOT EXISTS idx_orders_customer
    ON orders(customer_id);

CREATE INDEX IF NOT EXISTS idx_orders_datetime
    ON orders(order_datetime);

CREATE INDEX IF NOT EXISTS idx_orders_status
    ON orders(order_status);

CREATE INDEX IF NOT EXISTS idx_orders_region
    ON orders(region);

CREATE INDEX IF NOT EXISTS idx_items_product
    ON order_items(product_id);

CREATE INDEX IF NOT EXISTS idx_items_category
    ON order_items(category);

CREATE INDEX IF NOT EXISTS idx_items_returned
    ON order_items(is_returned);

CREATE INDEX IF NOT EXISTS idx_items_return_status
    ON order_items(return_status);

CREATE INDEX IF NOT EXISTS idx_items_seller
    ON order_items(seller_id);

-- =====================================================
-- 5. VALIDATION MESSAGE
-- =====================================================

SELECT
    'Revenue Recovery Command Center schema created successfully'
    AS status;
