
# Revenue Recovery Command Center

An end-to-end Business Analytics project built to analyze revenue performance, customer behavior, refunds, returns, delivery operations, and revenue recovery opportunities in an e-commerce business.

## Project Overview

The Revenue Recovery Command Center is an interactive dashboard built using Python, SQL, PostgreSQL, and Streamlit.

It helps explore business performance, identify unusual order patterns, understand customer segments, and prioritize customer recovery opportunities.

## Key Features

- Executive business KPI overview
- Monthly revenue performance
- Order status and payment method analysis
- Category-wise returns and refunds
- Delivery performance analysis
- Return reason analysis
- Customer-level unpaid value gap
- RFM-based customer segmentation using K-Means
- Order anomaly detection using Isolation Forest
- Rule-based customer recovery prioritization
- Rule-based Business Analyst Assistant
- Interactive filters and visualizations
- Futuristic dashboard design

## Technology Stack

- Python
- SQL
- PostgreSQL
- Streamlit
- Pandas and NumPy
- Plotly
- Scikit-learn
- SQLAlchemy
- Psycopg2
- Joblib

## Project Structure

```text
revenue-recovery-command-center/
├── dashboard/
│   └── app.py
├── models/
│   ├── anomaly_detection.py
│   ├── customer_segmentation.py
│   └── recovery_priority.py
├── sql/
│   ├── 01_create_schema.sql
│   └── 02_business_analysis.sql
├── src/
│   ├── business_analysis.py
│   ├── business_analyst_assistant.py
│   ├── clean_data.py
│   ├── inspect_data.py
│   ├── load_to_postgres.py
│   ├── profile_dataset.py
│   └── validate_clean_data.py
├── outputs/
├── docs/
├── notebooks/
├── requirements.txt
└── .gitignore
```

## Installation

Clone the repository:

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd revenue-recovery-command-center
```

Create and activate a virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
pip install -r requirements.txt
```

## Database Setup

1. Install PostgreSQL.
2. Create a database named `revenue_recovery_db`.
3. Run the database schema:

```bash
psql -U postgres -d revenue_recovery_db -f sql/01_create_schema.sql
```

4. Place the processed CSV files in `data/processed/`:
   - `orders_clean.csv`
   - `order_items_clean.csv`

5. Load the data:

```bash
python src/load_to_postgres.py
```

The loader prompts for the PostgreSQL password securely.

## Run the Dashboard

Set your database password in PowerShell:

```powershell
$env:DB_PASSWORD = Read-Host "Enter PostgreSQL password"
```

Start the application:

```powershell
streamlit run dashboard/app.py
```

Open the local URL displayed in the terminal.

## Analytical Methodology

### Customer Segmentation

RFM (Recency, Frequency, Monetary) features are transformed and standardized before applying K-Means clustering.

### Order Anomaly Detection

Isolation Forest identifies unusual order patterns for further investigation.

### Recovery Prioritization

A rule-based score combines recency, monetary value, and frequency to classify customers into recovery priority groups.

### Business Analyst Assistant

A rule-based assistant provides business summaries using available dashboard data. It does not use a generative AI model.

## Important Limitations

- Anomaly flags indicate unusual patterns, not confirmed fraud.
- Recovery priority scores are heuristic and are not validated predictions of customer response or recovered revenue.
- Customer segments are exploratory clusters, not permanent customer labels.
- Unpaid value gaps should not be interpreted as guaranteed recoverable revenue.
- Results depend on the quality and coverage of the underlying dataset.

## Data Privacy

Raw datasets, processed customer-level records, credentials, and generated model artifacts should not be uploaded to the public repository.

Only use datasets that you have permission to distribute.

---

**Built as a Business Analytics portfolio project.**