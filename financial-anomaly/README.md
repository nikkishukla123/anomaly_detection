# Financial Anomaly Detection & Reporting System

Processes and validates 12 months of financial transaction records, flags inconsistencies and statistical anomalies, and generates an Excel-based monthly P&L dashboard.

## What this project does
- Validates transaction records across 5 business units, identifying 350+ data inconsistencies (duplicates, missing values, inconsistent formatting)
- Applies **z-score statistical analysis** to flag ~46 anomalous transactions for manual review
- Builds monthly **Profit & Loss summaries** per business unit using pivot tables
- Exports an **Excel dashboard** with conditional formatting (red = negative, green = positive) to visualize P&L trends at a glance
- Generates a scatter plot highlighting flagged anomalies over time

## Tech stack
Python, Pandas, NumPy, SciPy (z-score), Excel (XlsxWriter), Matplotlib

## How to run
```bash
pip install pandas numpy matplotlib scipy xlsxwriter
python generate_data.py   # creates data/financial_transactions.csv
python analyze.py         # cleans data, flags anomalies, builds dashboard
```

## Outputs
- `outputs/flagged_anomalies.csv` — all transactions flagged via z-score analysis
- `outputs/financial_dashboard.xlsx` — Excel dashboard with monthly P&L pivot, conditional formatting, and summary stats
- `outputs/anomalies_over_time.png` — scatter plot of transaction amounts with anomalies highlighted in red

## Project structure
```
financial-anomaly/
├── generate_data.py     # creates the synthetic transaction dataset
├── analyze.py           # validation, z-score anomaly detection, P&L, Excel export
├── data/                # raw dataset (generated)
├── outputs/             # dashboard, flagged anomalies, charts
└── README.md
```
