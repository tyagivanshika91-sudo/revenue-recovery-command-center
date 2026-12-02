
import pandas as pd
from pathlib import Path

# Dataset location
file_path = Path("data/raw/india_ecommerce_orders_returns.csv")

print("=" * 60)
print("REVENUE RECOVERY COMMAND CENTER")
print("DATASET INSPECTION")
print("=" * 60)

# Load dataset
df = pd.read_csv(file_path, low_memory=False)

# Basic information
print("\n1. DATASET SHAPE")
print("Rows:", df.shape[0])
print("Columns:", df.shape[1])

print("\n2. COLUMN NAMES")
for col in df.columns:
    print("-", col)

print("\n3. DATA TYPES")
print(df.dtypes)

print("\n4. MISSING VALUES")
print(df.isnull().sum())

print("\n5. DUPLICATE ROWS")
print(df.duplicated().sum())

print("\n6. FIRST 5 ROWS")
print(df.head().to_string())

print("\n7. NUMERICAL SUMMARY")
print(df.describe().to_string())

print("\n8. DATASET INSPECTION COMPLETE")
