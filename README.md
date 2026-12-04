# Revenue Recovery Command Center
### Churn, Returns, Retention & Revenue Exposure Analytics

An end-to-end e-commerce business analytics project built with Python, SQL, PostgreSQL and Streamlit. The application explores revenue performance, customer behaviour, returns, delivery operations, customer inactivity and retention cohorts.

**Developer:** Vanshika Tyagi  
**GitHub:** https://github.com/tyagivanshika91-sudo/revenue-recovery-command-center

---

## Project Overview

The Revenue Recovery Command Center is designed to help business teams investigate where revenue is being lost or placed at risk, understand customer inactivity, analyse product returns and prioritise customer re-engagement.

The dashboard combines descriptive business analytics with exploratory machine-learning workflows. It is an analytical decision-support demo; it does not establish causation or guarantee revenue recovery.

## Current Capabilities

### Executive and Revenue Analytics
- Order, customer and average-order-value KPIs.
- Monthly order value and amount-paid trends.
- Order status and payment method distribution.
- Customer-level order value versus amount-paid gap.
- Revenue contribution by RFM customer segment.

### Returns Intelligence
- Return rate based on returned items divided by fulfilled items.
- Refund amount by product category.
- Recorded return-reason breakdown.
- Monthly return-request trend.
- Category-level return rate.

### Customer Segmentation
- Recency, Frequency and Monetary (RFM) analysis.
- K-Means customer clustering.
- Business-friendly segment labels.
- Segment profiles and customer explorer.

### Churn Intelligence and Win-Back
- 90-day customer inactivity / churn proxy.
- Mature-customer denominator to avoid counting newly acquired customers as churned.
- Descriptive churn-rate comparisons by available customer attributes.
- Historical revenue exposure associated with inactive customers.
- Prioritised win-back review list with transparent heuristic scoring.

### Retention Cohorts
- Monthly acquisition cohorts based on first eligible paid order.
- Month-wise customer retention matrix.
- Retention heatmap and cohort-size table.
- CSV export of the cohort matrix.

### Operational and Recovery Analysis
- Delivery performance and late-delivery analysis.
- Isolation Forest order anomaly detection.
- Explainable RFM-based customer recovery priority.
- Rule-based Business Analyst Assistant for supported data questions.

---

## Dataset Profile

The project archive includes a 56-column e-commerce order-item dataset.

| Dataset attribute | Observed value |
|---|---:|
| Order-item records | 165,157 |
| Unique orders | 90,000 |
| Unique customers in raw data | 19,892 |
| Unique products | 1,799 |
| Data coverage | 2024-01-01 to 2026-09-30 |

The dataset contains order timestamps, customer identifiers, payment values, product categories, delivery information, item return flags, return reasons and refund amounts.

### Observed lifecycle snapshot

Using the definitions in `docs/metric_definitions.md` and the dataset end date of 30 September 2026:

| Metric | Observed result |
|---|---:|
| Eligible customers | 19,593 |
| Mature customers for 90-day churn measurement | 17,654 |
| Customers inactive for 90+ days | 12,600 |
| 90-day churn proxy rate | 71.37% |
| 90-day retention snapshot | 28.63% |
| Fulfilled items used in return-rate denominator | 156,304 |
| Returned items | 20,843 |
| Return rate | 13.33% |
| Recorded refund amount | ₹4,33,97,978 |
| Historical revenue exposure (trailing 365 days) | ₹9,87,02,644 |

These are descriptive results from the supplied dataset and the documented proxy definitions. They are not forecasts or verified real-world business outcomes.

The cleaned data pipeline creates:
- `data/processed/orders_clean.csv` — one row per order.
- `data/processed/order_items_clean.csv` — item-level rows.

Raw and processed datasets are excluded from Git tracking by `.gitignore`. Confirm data licensing and permission before sharing any customer-level or source data.

## Important Metric Definitions

See [`docs/metric_definitions.md`](docs/metric_definitions.md) for complete definitions.

| Metric | Definition |
|---|---|
| Churn proxy | Mature customers with no eligible paid order in the last 90+ days, divided by mature customers |
| 90-day retention | 100% minus the 90-day churn proxy rate |
| Return rate | Returned item rows divided by delivered-or-returned item rows |
| Revenue at Risk (12M) | Trailing-365-day paid revenue associated with customers classified as churned |
| Cohort retention | Customers in a cohort with an eligible paid order in a cohort-relative month, divided by cohort size |
| Recovered revenue | Not calculated; no win-back campaign or recovered-payment outcome data is available |

**Interpretation safeguards**
- The churn measure is an inactivity proxy, not an observed churn label.
- Churn-driver charts show descriptive associations, not causes.
- Revenue at Risk is historical revenue exposure, not a forecast or guaranteed loss.
- Win-back scores prioritise analyst review; they do not predict offer conversion.
- Anomaly flags indicate unusual patterns, not confirmed fraud.
- The unpaid value gap is not confirmed recoverable revenue.

---

## Technology Stack

- Python, Pandas, NumPy
- Streamlit
- Plotly
- Scikit-learn (K-Means, Isolation Forest)
- PostgreSQL, SQLAlchemy, Psycopg2
- Joblib
- Pytest

## Project Structure

```text
revenue-recovery-command-center/
├── dashboard/
│   └── app.py
├── data/
│   ├── raw/
│   └── processed/
├── docs/
│   └── metric_definitions.md
├── models/
│   ├── anomaly_detection.py
│   ├── customer_segmentation.py
│   └── recovery_priority.py
├── outputs/
├── sql/
│   ├── 01_create_schema.sql
│   ├── 02_business_analysis.sql
│   └── 03_customer_lifecycle.sql
├── src/
│   ├── business_analysis.py
│   ├── business_analyst_assistant.py
│   ├── clean_data.py
│   ├── load_to_postgres.py
│   └── retention_analytics.py
├── tests/
│   └── test_retention_analytics.py
├── README.md
└── requirements.txt
```

## Setup on Windows

### 1. Create and activate a virtual environment

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 2. Install dependencies

```powershell
pip install -r requirements.txt
```

### 3. Prepare processed data

If processed CSV files are not present, run:

```powershell
python src/clean_data.py
```

### 4. Generate customer analytics outputs

The following scripts support PostgreSQL when configured and otherwise use the processed local CSV data:

```powershell
python models/customer_segmentation.py
python models/anomaly_detection.py
python models/recovery_priority.py
python src/run_lifecycle_analysis.py
```

### 5. Run the dashboard using local CSV files

PostgreSQL is optional for viewing the dashboard. If `DB_PASSWORD` is not set, the app reads the processed CSV files:

```powershell
streamlit run dashboard/app.py
```

If PostgreSQL credentials are configured, the app tries PostgreSQL first and falls back to the local processed CSV files if the connection fails.

### Optional: PostgreSQL setup

1. Create a PostgreSQL database named `revenue_recovery_db`.
2. Run the schema:

```powershell
psql -U postgres -d revenue_recovery_db -f sql/01_create_schema.sql
```

3. Load the processed data:

```powershell
python src/load_to_postgres.py
```

4. Set the password and start the dashboard:

```powershell
$env:DB_PASSWORD = Read-Host "Enter PostgreSQL password"
streamlit run dashboard/app.py
```

The dashboard and model scripts can use local processed CSV files, while PostgreSQL remains available as an optional data source.

---

## SQL Analysis

SQL scripts are located in `sql/`:

- `01_create_schema.sql` — PostgreSQL schema and indexes.
- `02_business_analysis.sql` — revenue, order status, refunds, delivery and customer value-gap queries.
- `03_customer_lifecycle.sql` — 90-day churn proxy, return rate, cohort retention and historical revenue exposure.

## Testing

Run the analytics unit tests:

```powershell
python -m pytest -q
```

Tests cover:
- Mature-customer churn calculation.
- Cohort retention and cohort revenue calculations.
- Return-rate denominator and refund aggregation.

## AI / Business Analyst Assistant

The current assistant is **rule-based**, not an external LLM. It responds to a set of supported business questions using the loaded data and saved analysis outputs. The dashboard does not require an AI API key.

## Current Limitations and Next Improvements

- Add campaign tracking to measure actual win-back conversion and recovered revenue.
- Validate churn thresholds with business context and longer observation windows.
- Add model validation and monitoring if a supervised churn model is introduced.
- Add local-CSV training support to the segmentation and anomaly scripts.
- Add a documented dataset source and licensing statement.
- Add dashboard screenshots and a recorded product walkthrough.

---

**Built as a Data Analytics portfolio project demonstrating SQL, Python, customer analytics, returns analysis, cohort retention and business storytelling.**
