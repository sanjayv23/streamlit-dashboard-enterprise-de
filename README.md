# Enterprise Retail Analytics Platform — Live Showcase

An interactive Streamlit dashboard showcasing the output of a Medallion
(Bronze-Silver-Gold) data pipeline built on Azure Databricks, PySpark,
Delta Lake, and Azure Data Factory.

## What's inside
- **Pipeline & Architecture** — visual flow + real per-source audit log metrics
- **Data Quality Engine** — rejection breakdown by source and reason, sample rejected rows
- **SCD Type 2 Explorer** — pick a customer, see their full change-history via Delta MERGE
- **Fact Sales Explorer** — filterable revenue charts from the Gold-layer fact table

## Run locally
```bash
pip install -r requirements.txt
python generate_data.py     # regenerates the sample CSVs in data/ (already included)
streamlit run app.py
```
Then open the URL Streamlit prints (usually http://localhost:8501).

## Deploy for free (Streamlit Community Cloud)
1. Create a new GitHub repo and push this entire folder to it
   ```bash
   git init
   git add .
   git commit -m "Initial commit: Retail Analytics showcase dashboard"
   git branch -M main
   git remote add origin https://github.com/<your-username>/<repo-name>.git
   git push -u origin main
   ```
2. Go to https://share.streamlit.io and sign in with GitHub
3. Click **"New app"**, select your repo, branch `main`, and set the main file to `app.py`
4. Click **Deploy** — you'll get a public URL like `https://<your-app>.streamlit.app`

## Using your real data instead of the samples
The `data/` folder currently contains **representative sample data** generated
by `generate_data.py` — it mirrors the real schema and real aggregate metrics
from the actual Databricks pipeline, but isn't the full dataset (which lives
in Unity Catalog).

To swap in your real data:
1. In Databricks, export snapshots of your Gold/Silver/audit tables:
   ```python
   spark.table("Enterprise.gold.fact_sales").limit(2000).toPandas().to_csv("fact_sales_sample.csv", index=False)
   spark.table("Enterprise.gold.dim_customer").toPandas().to_csv("dim_customer_scd2.csv", index=False)
   spark.table("Enterprise.silver.rejected_records").limit(500).toPandas().to_csv("rejected_records_sample.csv", index=False)
   spark.table("Enterprise.audit.audit_table").toPandas().to_csv("audit_log.csv", index=False)
   ```
2. Download those CSVs from the Databricks UI (or DBFS/Volumes) and replace the files in `data/`
3. Adjust column names in `app.py` if your real schema differs slightly from the sample schema

## Add this to your resume
Once deployed, add a line to your project bullet:
```
Live demo: https://<your-app>.streamlit.app
```
