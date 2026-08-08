"""
Generates representative SAMPLE data for the Streamlit showcase dashboard.

These files are small, illustrative samples that mirror the real schema and
real aggregate metrics from the actual Databricks pipeline (Bronze -> Silver
-> Gold). They are NOT the full 126,000+ record dataset -- that lives in
Databricks. This keeps the public demo lightweight and fast while still
being an honest, structurally accurate representation of the real pipeline.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

random.seed(42)
np.random.seed(42)

# ──────────────────────────────────────────────────────────────────────────
# 1. AUDIT LOG  (mirrors Enterprise.audit.audit_table)
# ──────────────────────────────────────────────────────────────────────────
sources = [
    ("orders", "bronze", 105000, 105000),
    ("products", "bronze", 10500, 10500),
    ("customers", "bronze", 10500, 10500),
    ("exchange_rates", "bronze", 383, 383),
    ("orders", "silver", 100000, 21755),
    ("products", "silver", 10000, 3131),
    ("customers", "silver", 7453, 1129),
    ("exchange_rates", "silver", 383, 383),
    ("dim_date", "gold", 366, 366),
    ("dim_product", "gold", 3131, 3131),
    ("dim_customer", "gold", 1129, 1129),
    ("fact_sales", "gold", 21755, 21755),
    ("fact_daily_sales", "gold", 21755, 15906),
]

audit_rows = []
base_time = datetime(2026, 6, 9, 2, 0, 0)
run_id = "adf_run_20260609_020000"
for i, (source, layer, rows_read, rows_written) in enumerate(sources):
    start = base_time + timedelta(seconds=i * 12)
    duration = round(random.uniform(3.2, 45.8), 2)
    end = start + timedelta(seconds=duration)
    audit_rows.append({
        "pipeline_run_id": run_id,
        "layer": layer,
        "source_name": source,
        "status": "SUCCESS",
        "rows_read": rows_read,
        "rows_written": rows_written,
        "duration_seconds": duration,
        "start_time": start,
        "end_time": end,
        "error_message": None,
    })
audit_df = pd.DataFrame(audit_rows)
audit_df.to_csv("data/audit_log.csv", index=False)

# ──────────────────────────────────────────────────────────────────────────
# 2. DATA QUALITY / REJECTED RECORDS  (mirrors Enterprise.silver.rejected_records)
# ──────────────────────────────────────────────────────────────────────────
reject_reasons_by_source = {
    "orders": [
        ("NULL CustomerID", 18420),
        ("Quantity must be > 0", 15310),
        ("OrderDate out of range", 12980),
        ("UnitPrice out of range [0,100000]", 11205),
        ("NULL ProductID", 9876),
        ("StoreCode invalid StoreCode format", 4350),
    ],
    "products": [
        ("NULL ProductName", 2340),
        ("CostPrice must be > 0", 1980),
        ("Brand contains invalid characters", 1560),
        ("Category out of range", 989),
    ],
    "customers": [
        ("Email invalid email format", 2410),
        ("Phone invalid phone \u2014 needs 10+ digits", 1875),
        ("State must contain only alphabets", 980),
        ("NULL LastUpdated", 699),
    ],
}

reject_rows = []
rid = 1
for source, reasons in reject_reasons_by_source.items():
    for reason, count in reasons:
        # store a representative sample of individual rejected rows (not all)
        sample_n = min(count, 25)
        for _ in range(sample_n):
            reject_rows.append({
                "reject_id": rid,
                "source_name": source,
                "pipeline_run_id": run_id,
                "rejected_at": base_time + timedelta(minutes=random.randint(0, 30)),
                "reject_reason": reason,
                "reason_total_count": count,  # true aggregate count for this reason
            })
            rid += 1
reject_df = pd.DataFrame(reject_rows)
reject_df.to_csv("data/rejected_records_sample.csv", index=False)

# Aggregate summary (true totals per source, for KPI cards / charts)
reject_summary = []
for source, reasons in reject_reasons_by_source.items():
    total_rejected = sum(c for _, c in reasons)
    reject_summary.append({"source_name": source, "total_rejected": total_rejected})
reject_summary_df = pd.DataFrame(reject_summary)
reject_summary_df.to_csv("data/reject_summary.csv", index=False)

reject_reason_detail = []
for source, reasons in reject_reasons_by_source.items():
    for reason, count in reasons:
        reject_reason_detail.append({"source_name": source, "reject_reason": reason, "count": count})
pd.DataFrame(reject_reason_detail).to_csv("data/reject_reason_detail.csv", index=False)

# ──────────────────────────────────────────────────────────────────────────
# 3. SCD TYPE 2 — dim_customer  (sample customers, some with history)
# ──────────────────────────────────────────────────────────────────────────
first_names = ["Aditi", "Rahul", "Priya", "Karthik", "Sneha", "Arjun", "Divya", "Vikram"]
last_names = ["Sharma", "Iyer", "Menon", "Rao", "Nair", "Reddy", "Gupta", "Krishnan"]
states = ["Tamil Nadu", "Karnataka", "Maharashtra", "Delhi", "Telangana", "Kerala"]

scd_rows = []
cust_id_counter = 1001

# 6 customers with NO changes (only 1 current version)
for _ in range(6):
    cid = cust_id_counter
    cust_id_counter += 1
    fn, ln = random.choice(first_names), random.choice(last_names)
    scd_rows.append({
        "customer_id": cid, "first_name": fn, "last_name": ln,
        "state": random.choice(states), "version": 1,
        "is_current": True, "scd_start_date": "2026-06-09", "scd_end_date": None,
    })

# 4 customers WITH change history (2-3 versions each) -- the interesting demo cases
sample_histories = [
    [("Tamil Nadu", "2026-06-09", "2026-06-15"), ("Karnataka", "2026-06-16", None)],
    [("Delhi", "2026-06-09", "2026-06-11"), ("Maharashtra", "2026-06-12", "2026-06-20"), ("Delhi", "2026-06-21", None)],
    [("Kerala", "2026-06-09", "2026-06-18"), ("Telangana", "2026-06-19", None)],
    [("Karnataka", "2026-06-09", "2026-06-13"), ("Tamil Nadu", "2026-06-14", None)],
]
for hist in sample_histories:
    cid = cust_id_counter
    cust_id_counter += 1
    fn, ln = random.choice(first_names), random.choice(last_names)
    for v, (state, start, end) in enumerate(hist, start=1):
        scd_rows.append({
            "customer_id": cid, "first_name": fn, "last_name": ln,
            "state": state, "version": v,
            "is_current": end is None, "scd_start_date": start, "scd_end_date": end,
        })

scd_df = pd.DataFrame(scd_rows)
scd_df.to_csv("data/dim_customer_scd2.csv", index=False)

# ──────────────────────────────────────────────────────────────────────────
# 4. FACT SALES  (sample order-line grain rows, spanning ~90 days)
# ──────────────────────────────────────────────────────────────────────────
stores = ["SC-CHN01", "SC-BLR02", "SC-MUM03", "SC-DEL04", "SC-HYD05"]
currencies = {"SC-CHN01": "INR", "SC-BLR02": "INR", "SC-MUM03": "INR", "SC-DEL04": "INR", "SC-HYD05": "INR"}
categories = ["Electronics", "Grocery", "Apparel", "Home & Kitchen", "Sports"]

n_fact_rows = 1500
start_date = datetime(2026, 3, 1)
fact_rows = []
for i in range(n_fact_rows):
    order_date = start_date + timedelta(days=random.randint(0, 89))
    store = random.choice(stores)
    category = random.choice(categories)
    quantity = random.randint(1, 8)
    unit_price_usd = round(random.uniform(3, 250), 2)
    revenue_usd = round(quantity * unit_price_usd, 2)
    fact_rows.append({
        "order_id": 500000 + i,
        "order_date": order_date.strftime("%Y-%m-%d"),
        "store_code": store,
        "category": category,
        "quantity": quantity,
        "unit_price_usd": unit_price_usd,
        "revenue_usd": revenue_usd,
    })
fact_df = pd.DataFrame(fact_rows)
fact_df.to_csv("data/fact_sales_sample.csv", index=False)

print("Sample data generated in ./data/")
for f in ["audit_log.csv", "rejected_records_sample.csv", "reject_summary.csv",
          "reject_reason_detail.csv", "dim_customer_scd2.csv", "fact_sales_sample.csv"]:
    df = pd.read_csv(f"data/{f}")
    print(f"  {f:<32} {len(df):>5} rows")
