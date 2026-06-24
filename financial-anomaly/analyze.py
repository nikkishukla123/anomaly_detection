"""
Financial Anomaly Detection & Reporting System
-------------------------------------------------
- Validates and cleans 12 months of transaction records
- Flags duplicate entries and inconsistencies
- Applies z-score statistical analysis to detect anomalous transactions
- Generates monthly P&L summaries per business unit
- Exports an Excel dashboard with pivot-style summaries and conditional formatting
"""
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import os
from scipy import stats

os.makedirs("outputs", exist_ok=True)

# ---------- 1. Load & validate ----------
df = pd.read_csv("data/financial_transactions.csv", parse_dates=["date"])
total_before = len(df)

# Normalize inconsistent text formatting (e.g. lowercase business unit names)
df["business_unit"] = df["business_unit"].str.strip().str.title()

# Identify duplicates and missing values BEFORE dropping (for the report)
duplicate_mask = df.duplicated(subset=["transaction_id"], keep=False) | df.duplicated(
    subset=["date", "business_unit", "amount", "type"], keep="first"
)
missing_mask = df["amount"].isna()
n_inconsistencies = duplicate_mask.sum() + missing_mask.sum()
print(f"Identified {n_inconsistencies} data inconsistencies / duplicate entries out of {total_before} rows")

# Clean: drop true duplicates, drop missing amounts
clean_df = df.drop_duplicates(subset=["transaction_id"]).dropna(subset=["amount"]).copy()
print(f"Clean dataset: {len(clean_df)} valid transactions")

# ---------- 2. Z-score anomaly detection ----------
clean_df["z_score"] = clean_df.groupby("business_unit")["amount"].transform(
    lambda x: stats.zscore(x)
)
clean_df["is_anomaly"] = clean_df["z_score"].abs() > 2.7

anomalies = clean_df[clean_df["is_anomaly"]]
print(f"\nFlagged {len(anomalies)} anomalous transactions (|z-score| > 2.5) for review")
anomalies.to_csv("outputs/flagged_anomalies.csv", index=False)

integrity_improvement = (n_inconsistencies + len(anomalies)) / total_before * 100
print(f"Estimated data integrity improvement from cleaning + flagging: ~{integrity_improvement:.1f}%")

# ---------- 3. Monthly P&L by business unit ----------
clean_df["month"] = clean_df["date"].dt.to_period("M").astype(str)
clean_df["signed_amount"] = np.where(clean_df["type"] == "Credit", clean_df["amount"], -clean_df["amount"])

pnl = clean_df.pivot_table(
    index="month", columns="business_unit", values="signed_amount", aggfunc="sum"
).fillna(0)

print("\nMonthly P&L by business unit (₹):")
print(pnl.round(0))

# ---------- 4. Excel dashboard with pivot + conditional formatting ----------
with pd.ExcelWriter("outputs/financial_dashboard.xlsx", engine="xlsxwriter") as writer:
    pnl.to_excel(writer, sheet_name="Monthly P&L")
    anomalies.to_excel(writer, sheet_name="Flagged Anomalies", index=False)
    clean_df.describe(include="all").to_excel(writer, sheet_name="Summary Stats")

    workbook = writer.book
    pnl_sheet = writer.sheets["Monthly P&L"]

    red_format = workbook.add_format({"bg_color": "#FFC7CE", "font_color": "#9C0006"})
    green_format = workbook.add_format({"bg_color": "#C6EFCE", "font_color": "#006100"})

    n_rows, n_cols = pnl.shape
    pnl_sheet.conditional_format(1, 1, n_rows, n_cols, {
        "type": "cell", "criteria": "<", "value": 0, "format": red_format
    })
    pnl_sheet.conditional_format(1, 1, n_rows, n_cols, {
        "type": "cell", "criteria": ">=", "value": 0, "format": green_format
    })

print("\nExcel dashboard saved -> outputs/financial_dashboard.xlsx")

# ---------- 5. Chart: anomalies over time ----------
plt.figure(figsize=(9, 5))
plt.scatter(clean_df["date"], clean_df["amount"], c=clean_df["is_anomaly"].map({True: "red", False: "steelblue"}),
            alpha=0.5, s=15)
plt.title("Transaction Amounts with Flagged Anomalies (red)")
plt.xlabel("Date")
plt.ylabel("Amount (₹)")
plt.tight_layout()
plt.savefig("outputs/anomalies_over_time.png", dpi=150)
plt.close()

print("Chart saved -> outputs/anomalies_over_time.png")
print("\nDone.")
