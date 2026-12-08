# Revenue Recovery Command Center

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

The public dashboard uses an independently generated synthetic e-commerce dataset.

| Dataset attribute | Value |
|---|---:|
| Synthetic orders | 5,000 |
| Synthetic customers | 1,838 |
| Order-item records | 10,089 |
| Data coverage | Jan 2024 to Sep 2026 |
| Random seed | 42 |

The synthetic records include customer profiles, order timestamps, product categories, payment values, delivery details, return information and refund amounts.

### Demo Environment

- Public dashboard uses `demo_data/processed/` and `demo_data/outputs/`.
- Synthetic records are independently generated and do not copy or sample the original Kaggle dataset.
- Analytics metrics and model outputs are illustrative.
- Customer identifiers are artificial.
- Original local datasets and generated customer-level outputs are excluded from public Git tracking.

### Generate the Synthetic Dataset

```bash
python scripts/generate_demo_data.py
```

### Generate Demo Analytics Outputs

Run the following commands in Windows PowerShell:

```powershell
$env:DEMO_MODE = "1"

python models/customer_segmentation.py
python models/anomaly_detection.py
python models/recovery_priority.py
python -m src.run_lifecycle_analysis

Remove-Item Env:DEMO_MODE
```

The generated demo analytics files are saved in `demo_data/outputs/`.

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

### Analytical Safeguards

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
│
├── assets/
│   ├── dashboard-overview.png
│   ├── monthly-revenue-performance.png
│   └── customer-retention-churn.png
│
├── dashboard/
│   └── app.py
│
├── demo_data/
│   ├── processed/
│   │   ├── orders_clean.csv
│   │   └── order_items_clean.csv
│   └── outputs/
│       └── Generated synthetic analytics outputs
│
├── scripts/
│   └── generate_demo_data.py
│
├── docs/
│   └── metric_definitions.md
│
├── models/
│   ├── anomaly_detection.py
│   ├── customer_segmentation.py
│   └── recovery_priority.py
│
├── sql/
│   ├── 02_business_analysis.sql
│   └── 03_customer_lifecycle.sql
│
├── src/
│   ├── business_analysis.py
│   ├── analytics_insights_assistant.py
│   ├── clean_data.py
│   ├── load_to_postgres.py
│   ├── 01_create_schema.sql
│   ├── retention_analytics.py
│   └── run_lifecycle_analysis.py
│
├── tests/
│   └── test_retention_analytics.py
│
├── requirements.txt
├── .gitignore
└── README.md
```

*Note: `data/` and `outputs/` are local working directories and are not part of the public demo dataset.*

---

## Getting Started

### 1. Clone the Repository

```powershell
git clone https://github.com/tyagivanshika91-sudo/revenue-recovery-command-center.git

cd revenue-recovery-command-center
```

### 2. Create a Virtual Environment

```powershell
python -m venv .venv

.\.venv\Scripts\Activate.ps1
```

### 3. Install Dependencies

```powershell
python -m pip install -r requirements.txt
```

### 4. Generate the Synthetic Demo Dataset

```powershell
python scripts/generate_demo_data.py
```

This generates independent synthetic order and order-item records inside `demo_data/processed/`.

### 5. Generate Analytics Outputs

```powershell
$env:DEMO_MODE = "1"

python models/customer_segmentation.py
python models/anomaly_detection.py
python models/recovery_priority.py
python -m src.run_lifecycle_analysis

Remove-Item Env:DEMO_MODE
```

This generates the segmentation, anomaly detection, recovery priority and customer lifecycle outputs inside `demo_data/outputs/`.

### 6. Launch the Dashboard

```powershell
streamlit run dashboard/app.py
```

The dashboard defaults to the synthetic demo environment. No original Kaggle dataset or PostgreSQL credentials are required for the public demo.

---

## Optional: PostgreSQL Configuration

PostgreSQL support is available for local full-data analysis.

1. Create a database named `revenue_recovery_db`.
2. Execute the schema:

```powershell
psql -U postgres -d revenue_recovery_db -f src/01_create_schema.sql
```

3. Prepare the permitted local source dataset and processed CSV files.
4. Load the processed dataset:

```powershell
python src/load_to_postgres.py
```

5. Configure the database password:

```powershell
$env:DEMO_MODE = "0"
$env:DB_PASSWORD = Read-Host "Enter PostgreSQL password"
```

6. Launch the dashboard:

```powershell
streamlit run dashboard/app.py
```

Never commit database credentials, `.env` files or private datasets to GitHub.

---

## SQL Analytics

SQL analysis scripts are maintained in the `sql/` directory.

- `02_business_analysis.sql` — business, revenue, refund and operational analysis.
- `03_customer_lifecycle.sql` — customer inactivity, churn proxy, returns, cohort retention and historical revenue exposure.

The database schema is maintained separately in `src/01_create_schema.sql`.

---

## Testing

The project includes automated unit tests for customer lifecycle analytics.

Run:

```powershell
python -m pytest -q
```

**Latest recorded local test result:** 4 passed.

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
- Dataset licensing and source documentation should be maintained for any separately used source data.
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
