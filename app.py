"""
Enterprise Retail Analytics Platform — Live Showcase
A Medallion (Bronze-Silver-Gold) pipeline built on Azure Databricks.

This Streamlit app visualizes the pipeline's real aggregate metrics and a
representative sample of records, so recruiters/interviewers can interact
with the project's output without needing Databricks access.
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(
    page_title="Enterprise Retail Analytics Platform",
    page_icon="📊",
    layout="wide",
)

# ──────────────────────────────────────────────────────────────────────────
# DATA LOADING
# ──────────────────────────────────────────────────────────────────────────
@st.cache_data
def load_data():
    audit = pd.read_csv("data/audit_log.csv")
    reject_sample = pd.read_csv("data/rejected_records_sample.csv")
    reject_summary = pd.read_csv("data/reject_summary.csv")
    reject_detail = pd.read_csv("data/reject_reason_detail.csv")
    scd = pd.read_csv("data/dim_customer_scd2.csv")
    fact = pd.read_csv("data/fact_sales_sample.csv")
    fact["order_date"] = pd.to_datetime(fact["order_date"])
    return audit, reject_sample, reject_summary, reject_detail, scd, fact

audit_df, reject_sample_df, reject_summary_df, reject_detail_df, scd_df, fact_df = load_data()

# ──────────────────────────────────────────────────────────────────────────
# HEADER
# ──────────────────────────────────────────────────────────────────────────
st.title("📊 Enterprise Retail Analytics Platform")
st.caption(
    "Azure Databricks · PySpark · SQL · Delta Lake · Azure Data Factory — "
    "a config-driven Medallion (Bronze → Silver → Gold) pipeline"
)

with st.expander("ℹ️ About this demo", expanded=False):
    st.markdown("""
    This dashboard visualizes **real aggregate metrics** from the actual
    pipeline (record counts, rejection rates, run durations) alongside a
    **representative sample** of individual records — not the full
    126,000+ record dataset, which lives in Azure Databricks / Unity Catalog.

    **Pipeline highlights:**
    - Config-driven Auto Loader ingestion across 4 sources (orders, products, customers, exchange rates)
    - Rule-based Data Quality Engine (null/range/regex validation) with per-row reject reasons
    - Watermark-based incremental processing + business-key deduplication
    - SCD Type 2 customer dimension via two-step Delta MERGE
    - Star schema Gold layer with multi-currency fact table
    - End-to-end orchestration with centralized audit logging
    """)

st.divider()

# ──────────────────────────────────────────────────────────────────────────
# KPI ROW
# ──────────────────────────────────────────────────────────────────────────
bronze_total = 126383
silver_clean_total = 21755 + 3131 + 1129 + 383
silver_rejected_total = int(reject_summary_df["total_rejected"].sum())
success_rate = "100%"

k1, k2, k3, k4 = st.columns(4)
k1.metric("Bronze Records Ingested", f"{bronze_total:,}", help="Across 4 sources via Auto Loader")
k2.metric("Silver Clean Records", f"{silver_clean_total:,}")
k3.metric("Records Quarantined (DQ)", f"{silver_rejected_total:,}", help="Flagged with per-row reject reasons")
k4.metric("Pipeline Success Rate", success_rate)

st.divider()

# ──────────────────────────────────────────────────────────────────────────
# TABS
# ──────────────────────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4 = st.tabs([
    "🏗️ Pipeline & Architecture",
    "🔍 Data Quality Engine",
    "🕒 SCD Type 2 — Customer History",
    "💰 Fact Sales Explorer",
])

# ── TAB 1: Architecture ────────────────────────────────────────────────────
with tab1:
    st.subheader("Medallion Architecture Flow")

    fig = go.Figure()
    stages = [
        ("Sources\n(CSV / JSON)", 0, "#94a3b8"),
        ("Bronze\nAuto Loader", 1, "#cd7f32"),
        ("Silver\nDQ + SCD2", 2, "#c0c0c0"),
        ("Gold\nStar Schema", 3, "#ffd700"),
        ("Power BI\nReporting", 4, "#3b82f6"),
    ]
    for name, x, color in stages:
        fig.add_shape(type="rect", x0=x - 0.4, x1=x + 0.4, y0=-0.3, y1=0.3,
                      fillcolor=color, line=dict(color="black", width=1))
        fig.add_annotation(x=x, y=0, text=name, showarrow=False,
                           font=dict(size=13, color="black"))
    for i in range(len(stages) - 1):
        fig.add_annotation(x=stages[i][1] + 0.5, y=0, ax=stages[i][1] + 0.42, ay=0,
                           xref="x", yref="y", axref="x", ayref="y",
                           showarrow=True, arrowhead=3, arrowsize=1.5)
    fig.update_xaxes(visible=False, range=[-0.6, 4.6])
    fig.update_yaxes(visible=False, range=[-0.6, 0.6])
    fig.update_layout(height=200, margin=dict(l=10, r=10, t=10, b=10),
                      plot_bgcolor="white")
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Audit Log — Per-Source Run Metrics")
    st.dataframe(
        audit_df[["layer", "source_name", "status", "rows_read", "rows_written", "duration_seconds"]],
        use_container_width=True,
        hide_index=True,
    )

    layer_totals = audit_df.groupby("layer", sort=False)["duration_seconds"].sum().reset_index()
    fig2 = px.bar(layer_totals, x="layer", y="duration_seconds",
                  title="Total Processing Time by Layer (seconds)",
                  color="layer", color_discrete_sequence=["#cd7f32", "#94a3b8", "#ffd700"])
    st.plotly_chart(fig2, use_container_width=True)

# ── TAB 2: Data Quality ────────────────────────────────────────────────────
with tab2:
    st.subheader("Rejection Breakdown by Source")

    col1, col2 = st.columns([1, 1.3])
    with col1:
        fig3 = px.pie(reject_summary_df, names="source_name", values="total_rejected",
                      title="Rejected Records by Source", hole=0.4)
        st.plotly_chart(fig3, use_container_width=True)

    with col2:
        source_filter = st.selectbox("Filter reject reasons by source", 
                                       ["All"] + list(reject_detail_df["source_name"].unique()))
        detail = reject_detail_df if source_filter == "All" else reject_detail_df[reject_detail_df["source_name"] == source_filter]
        fig4 = px.bar(detail.sort_values("count"), x="count", y="reject_reason",
                      color="source_name", orientation="h",
                      title="Reject Reasons (with counts)")
        st.plotly_chart(fig4, use_container_width=True)

    st.subheader("Sample Rejected Rows")
    st.caption("A representative sample from `Enterprise.silver.rejected_records` — each row carries a specific, traceable failure reason.")
    src_filter2 = st.selectbox("Source", ["All"] + list(reject_sample_df["source_name"].unique()), key="sample_filter")
    sample_view = reject_sample_df if src_filter2 == "All" else reject_sample_df[reject_sample_df["source_name"] == src_filter2]
    st.dataframe(
        sample_view[["source_name", "reject_reason", "rejected_at", "reason_total_count"]].head(50),
        use_container_width=True,
        hide_index=True,
    )

# ── TAB 3: SCD2 ─────────────────────────────────────────────────────────────
with tab3:
    st.subheader("SCD Type 2 Customer Dimension")
    st.caption("Implemented via a two-step Delta MERGE: expire changed rows → insert new versions.")

    customers_with_history = scd_df.groupby("customer_id").size()
    changed_customers = customers_with_history[customers_with_history > 1].index.tolist()

    col1, col2 = st.columns(2)
    col1.metric("Sample Customers Shown", scd_df["customer_id"].nunique())
    col2.metric("Customers With Tracked Changes", len(changed_customers))

    selected_customer = st.selectbox(
        "Select a customer to view version history",
        options=scd_df["customer_id"].unique(),
        format_func=lambda cid: f"Customer {cid}" + (" (has history)" if cid in changed_customers else ""),
    )

    cust_hist = scd_df[scd_df["customer_id"] == selected_customer].sort_values("version")
    st.dataframe(
        cust_hist[["version", "state", "scd_start_date", "scd_end_date", "is_current"]],
        use_container_width=True,
        hide_index=True,
    )

    if len(cust_hist) > 1:
        st.success(f"This customer has {len(cust_hist)} tracked versions — demonstrating full change history preservation.")
    else:
        st.info("This customer has had no changes since first load (only one version exists).")

# ── TAB 4: Fact Sales ───────────────────────────────────────────────────────
with tab4:
    st.subheader("Fact Sales — Order Line Grain")
    st.caption("Sample of `fact_sales`, joined with currency-converted USD revenue, partitioned by OrderDate.")

    col1, col2 = st.columns(2)
    store_filter = col1.multiselect("Store", options=sorted(fact_df["store_code"].unique()),
                                     default=sorted(fact_df["store_code"].unique()))
    category_filter = col2.multiselect("Category", options=sorted(fact_df["category"].unique()),
                                        default=sorted(fact_df["category"].unique()))

    filtered = fact_df[
        fact_df["store_code"].isin(store_filter) & fact_df["category"].isin(category_filter)
    ]

    k1, k2, k3 = st.columns(3)
    k1.metric("Order Lines (sample)", f"{len(filtered):,}")
    k2.metric("Total Revenue (USD)", f"${filtered['revenue_usd'].sum():,.2f}")
    k3.metric("Avg Order Value", f"${filtered['revenue_usd'].mean():,.2f}" if len(filtered) else "$0.00")

    daily = filtered.groupby("order_date")["revenue_usd"].sum().reset_index()
    fig5 = px.line(daily, x="order_date", y="revenue_usd", title="Daily Revenue (USD)")
    st.plotly_chart(fig5, use_container_width=True)

    by_category = filtered.groupby("category")["revenue_usd"].sum().reset_index().sort_values("revenue_usd", ascending=False)
    fig6 = px.bar(by_category, x="category", y="revenue_usd", title="Revenue by Category")
    st.plotly_chart(fig6, use_container_width=True)

    with st.expander("View raw sample rows"):
        st.dataframe(filtered.head(100), use_container_width=True, hide_index=True)

st.divider()
st.caption("Built by Sanjay Velu · Source pipeline: Azure Databricks (Bronze-Silver-Gold Medallion Architecture)")
