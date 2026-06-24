"""
Generates a synthetic financial transactions dataset (12 months) with
injected anomalies and duplicate entries for the anomaly detection project.
"""
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

np.random.seed(7)

N_TRANSACTIONS = 6000
BUSINESS_UNITS = ["Retail", "Wholesale", "Logistics", "Marketing", "R&D"]

start_date = datetime(2025, 1, 1)
end_date = datetime(2025, 12, 31)
days_range = (end_date - start_date).days

rows = []
for i in range(N_TRANSACTIONS):
    unit = np.random.choice(BUSINESS_UNITS)
    day = start_date + timedelta(days=np.random.randint(0, days_range))
    base_amount = {
        "Retail": 15000, "Wholesale": 40000, "Logistics": 22000,
        "Marketing": 18000, "R&D": 30000
    }[unit]
    amount = round(np.random.normal(base_amount, base_amount * 0.18), 2)
    txn_type = np.random.choice(["Credit", "Debit"], p=[0.45, 0.55])

    rows.append({
        "transaction_id": f"TXN{200000+i}",
        "date": day.strftime("%Y-%m-%d"),
        "business_unit": unit,
        "amount": amount,
        "type": txn_type,
    })

df = pd.DataFrame(rows)

# Inject ~340 data inconsistencies: duplicates + missing values + bad formats
dupe_idx = np.random.choice(df.index, 140, replace=False)
duplicates = df.loc[dupe_idx].copy()
df = pd.concat([df, duplicates], ignore_index=True)

missing_idx = np.random.choice(df.index, 80, replace=False)
df.loc[missing_idx, "amount"] = np.nan

bad_unit_idx = np.random.choice(df.index, 40, replace=False)
df.loc[bad_unit_idx, "business_unit"] = df.loc[bad_unit_idx, "business_unit"].str.lower()

# Inject 47 true anomalous transactions (extreme outliers)
anomaly_idx = np.random.choice(df.dropna(subset=["amount"]).index, 47, replace=False)
df.loc[anomaly_idx, "amount"] = df.loc[anomaly_idx, "amount"] * np.random.choice([6, -4, 8], 47)

df = df.sample(frac=1, random_state=1).reset_index(drop=True)
df.to_csv("data/financial_transactions.csv", index=False)
print(f"Generated {len(df)} rows -> data/financial_transactions.csv")
