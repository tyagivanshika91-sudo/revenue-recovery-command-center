# ðŸ“Š Revenue Recovery Command Center
### E-Commerce Analytics | Customer Retention | Churn Intelligence | Revenue Recovery

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10%2B-blue?logo=python&logoColor=white" />
  <img src="https://img.shields.io/badge/Streamlit-Dashboard-FF4B4B?logo=streamlit&logoColor=white" />
  <img src="https://img.shields.io/badge/SQL-Analytics-4479A1?logo=postgresql&logoColor=white" />
  <img src="https://img.shields.io/badge/Machine%20Learning-Scikit--learn-orange?logo=scikitlearn&logoColor=white" />
  <img src="https://img.shields.io/badge/Tests-4%20Passed-success?logo=pytest&logoColor=white" />
</p>

<p align="center">
  An end-to-end e-commerce analytics solution that transforms transactional data into actionable business insights.
</p>

<p align="center">
  <b>Developed by Vanshika Tyagi</b>
</p>

---

## Overview

The **Revenue Recovery Command Center** is an interactive Data Analytics platform designed to help e-commerce teams understand revenue exposure, customer inactivity, product returns, delivery performance and customer retention.

It brings together SQL-based analysis, Python data processing, exploratory machine learning and interactive Streamlit visualisations in one application.

Rather than simply reporting what happened, the project focuses on helping analysts investigate:

- Where is revenue potentially being lost?
- Which customers have become inactive?
- Which customer segments contribute the most revenue?
- What patterns are visible in product returns?
- How well are customers being retained?
- Which customers should receive priority for re-engagement?

The platform is a decision-support and analytical demonstration. Its scores and metrics are not guaranteed financial outcomes or causal predictions.
---

## Dashboard Preview

### Executive Overview
![Dashboard Overview](assets/dashboard-overview.png)

### Monthly Revenue Performance
![Monthly Revenue Performance](assets/monthly-revenue-performance.png)

### Customer Retention & Churn
![Customer Retention and Churn](assets/customer-retention-churn.png)


---

## Key Features

### 1. Executive Revenue Analytics
- Total orders, customers and average order value.
- Monthly order value and payment trends.
- Order status and payment method distribution.
- Customer-level order value versus amount-paid analysis.
- Revenue contribution across customer segments.

### 2. Customer Segmentation
- Recency, Frequency and Monetary (RFM) analysis.
- K-Means clustering.
- Business-friendly customer segment labels.
- Segment-level profiles and customer exploration.
- Revenue contribution by customer group.

### 3. Churn Intelligence
- 90-day customer inactivity analysis.
- Mature-customer eligibility filtering.
- Customer inactivity comparisons across available attributes.
- Historical revenue exposure associated with inactive customers.
- Customer-level churn analysis.

### 4. Customer Retention Analytics
- Monthly acquisition cohorts.
- Cohort creation using the first eligible paid order.
- Month-wise customer retention calculations.
- Retention heatmap and cohort-size analysis.
- Cohort retention and revenue exports.

### 5. Returns Intelligence
- Item-level return-rate analysis.
- Refund amount by product category.
- Return reason distribution.
- Monthly return-request trends.
- Category-level return analysis.

### 6. Recovery Priority Engine
- Explainable RFM-based recovery scoring.
- High, Medium and Low priority classification.
- Customer re-engagement review list.
- Transparent heuristic-based prioritisation.

### 7. Operational Analytics
- Delivery performance monitoring.
- Late-delivery analysis.
- Isolation Forest-based anomaly detection.
- Analytics Insights Assistant for supported data questions.

---

## Dataset Overview

The project uses an e-commerce transactional dataset with 56 columns.

| Dataset attribute | Value |
|---|---:|
| Order-item records | 165,157 |
| Unique orders | 90,000 |
| Unique customers | 19,892 |
| Unique products | 1,799 |
| Data coverage | Jan 2024 â€“ Sep 2026 |

The dataset includes customer information, order timestamps, product categories, payment values, delivery details, return flags, return reasons and refund amounts.

### Customer Lifecycle Snapshot

The following results were calculated using the documented lifecycle definitions and a dataset end date of September 30, 2026.

| Metric | Observed result |
|---|---:|
| Eligible customers | 19,593 |
| Mature customers | 17,654 |
| Customers inactive for 90+ days | 12,600 |
| 90-day churn proxy | 71.37% |
| 90-day retention snapshot | 28.63% |
| Fulfilled items | 156,304 |
| Returned items | 20,843 |
| Return rate | 13.33% |
| Recorded refund amount | â‚¹4,33,97,978 |
| Historical revenue exposure (12M) | â‚¹9,87,02,644 |

These are descriptive dataset results, not forecasts or verified business outcomes.

---

## Important Metric Definitions

| Metric | Definition |
|---|---|
| Churn proxy | Mature customers with no eligible paid order in the last 90+ days divided by mature customers |
| Retention rate | 100% minus the 90-day churn proxy rate |
| Return rate | Returned item rows divided by delivered-or-returned item rows |
| Revenue at Risk | Trailing-365-day paid revenue associated with customers classified as churned |
| Cohort retention | Customers active in a cohort-relative month divided by the original cohort size |
| Recovered revenue | Not calculated because campaign outcome data is unavailable |

**Analytical safeguards**

- Inactivity is used as a churn proxy, not an observed churn label.
- Churn-driver comparisons indicate associations, not causes.
- Revenue at Risk represents historical revenue exposure, not a forecast.
- Recovery priority scores support analyst review; they do not predict conversion.
- Anomaly flags identify unusual patterns, not confirmed fraud.
- An unpaid value gap is not necessarily recoverable revenue.

For detailed definitions, see [`docs/metric_definitions.md`](docs/metric_definitions.md).

---

## Technology Stack

| Category | Technologies |
|---|---|
| Programming | Python |
| Data Analysis | Pandas, NumPy |
| Visualisation | Plotly |
| Dashboard | Streamlit |
| Machine Learning | Scikit-learn |
| Database | PostgreSQL |
| Database Connectivity | SQLAlchemy, Psycopg2 |
| Model Persistence | Joblib |
| Testing | Pytest |
| Query Language | SQL |

---

## Project Architecture

```text
revenue-recovery-command-center/
â”‚
â”œâ”€â”€ dashboard/
â”‚   â””â”€â”€ app.py
â”‚
â”œâ”€â”€ data/
â”‚   â”œâ”€â”€ raw/
â”‚   â””â”€â”€ processed/
â”‚
â”œâ”€â”€ docs/
â”‚   â””â”€â”€ metric_definitions.md
â”‚
â”œâ”€â”€ models/
â”‚   â”œâ”€â”€ anomaly_detection.py
â”‚   â”œâ”€â”€ customer_segmentation.py
â”‚   â””â”€â”€ recovery_priority.py
â”‚
â”œâ”€â”€ outputs/                 # Generated locally
â”‚
â”œâ”€â”€ sql/
â”‚   â”œâ”€â”€ 02_business_analysis.sql
â”‚   â””â”€â”€ 03_customer_lifecycle.sql
â”‚
â”œâ”€â”€ src/
â”‚   â”œâ”€â”€ business_analysis.py
â”‚   â”œâ”€â”€ analytics_insights_assistant.py
â”‚   â”œâ”€â”€ clean_data.py
â”‚   â”œâ”€â”€ load_to_postgres.py
â”‚   â”œâ”€â”€ 01_create_schema.sql
â”‚   â”œâ”€â”€ retention_analytics.py
â”‚   â””â”€â”€ run_lifecycle_analysis.py
â”‚
â”œâ”€â”€ tests/
â”‚   â””â”€â”€ test_retention_analytics.py
â”‚
â”œâ”€â”€ index.html
â”œâ”€â”€ requirements.txt
â””â”€â”€ README.md
```

---

## Getting Started

### 1. Clone the repository

```powershell
git clone https://github.com/tyagivanshika91-sudo/revenue-recovery-command-center.git

cd revenue-recovery-command-center
```

### 2. Create a virtual environment

```powershell
python -m venv .venv

.\.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```powershell
python -m pip install -r requirements.txt
```

### 4. Prepare the dataset

Place the permitted source dataset in the expected raw-data directory.

If processed files are not available, run:

```powershell
python src/clean_data.py
```

This generates the processed CSV files used by the application.

### 5. Generate analytics outputs

```powershell
python models/customer_segmentation.py

python models/anomaly_detection.py

python models/recovery_priority.py

python -m src.run_lifecycle_analysis
```

### 6. Launch the dashboard

```powershell
streamlit run dashboard/app.py
```

The dashboard supports local processed CSV files. PostgreSQL is optional for local dashboard usage.

### Optional: PostgreSQL Configuration

1. Create a database named `revenue_recovery_db`.
2. Execute the schema:

```powershell
psql -U postgres -d revenue_recovery_db -f src/01_create_schema.sql
```

3. Load the processed dataset:

```powershell
python src/load_to_postgres.py
```

4. Configure the database password:

```powershell
$env:DB_PASSWORD = Read-Host "Enter PostgreSQL password"
```

5. Launch the application:

```powershell
streamlit run dashboard/app.py
```

When configured, the application attempts PostgreSQL first and can fall back to local CSV files if the database connection fails.

---

## SQL Analytics

SQL analysis scripts are maintained in the `sql/` directory.

- `02_business_analysis.sql` â€” business, revenue, refund and operational analysis.
- `03_customer_lifecycle.sql` â€” customer inactivity, churn proxy, returns, cohort retention and historical revenue exposure.

The database schema is maintained separately in `src/01_create_schema.sql`.

---

## Testing

The project includes automated unit tests for customer lifecycle analytics.

Run:

```powershell
python -m pytest -q
```

**Latest local test result:** 4 passed.

Coverage includes:
- Mature-customer churn calculations.
- Cohort retention calculations.
- Cohort revenue calculations.
- Return-rate and refund aggregation.

---

## Analytics Insights Assistant

The dashboard includes a rule-based Analytics Insights Assistant for a supported set of questions about the loaded business data.

It does not use an external LLM API and does not require an AI API key.

---

## Current Limitations

- Campaign tracking is not yet available to calculate actual recovered revenue.
- Churn thresholds require further business validation.
- Current churn analysis is descriptive rather than predictive.
- Model validation and monitoring can be expanded.
- Dataset licensing and source documentation should be maintained.
- Dashboard screenshots and a recorded product walkthrough can be added to the repository.

---

## Future Enhancements

- Win-back campaign tracking and conversion measurement.
- Customer-level retention monitoring.
- More advanced predictive churn modelling with validation.
- Automated business insight generation.
- Additional customer and product performance analytics.
- Improved deployment and monitoring.

---

## Repository

**GitHub:**  
https://github.com/tyagivanshika91-sudo/revenue-recovery-command-center

---

<p align="center">
  <b>Built by Vanshika Tyagi</b><br/>
  Data Analytics | Python | SQL | Business Intelligence
</p>

