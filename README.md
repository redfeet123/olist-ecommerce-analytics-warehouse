# E-Commerce Analytics Warehouse & Insights (Olist)

End-to-end analytics engineering and data analysis portfolio project built on the **Olist Brazilian E-Commerce** marketplace dataset (`99,441` total orders; `98,207` valid orders / `15,735,527.03` BRL gross revenue from September 2016 to early September 2018).

## Architecture & Stack
```text
Raw Olist CSVs (data/raw/)
   └─▶ Python + DuckDB (ingest/load_raw.py, ingest/profile.py) ──▶ raw.*
          └─▶ dbt Core + dbt-duckdb (warehouse/dbt_project/)
                 ├─▶ main_staging.* (9 cleaned 1:1 views)
                 ├─▶ main_marts.*   (4 dims, 2 facts, 5 metric marts + 121 dbt tests)
                 └─▶ Consumers:
                        ├─▶ SQL + Plotly (analysis/)
                        └─▶ PostgreSQL + Metabase in Docker (dashboard/)
```

- **Storage & Query Engine:** DuckDB
- **Transformations, Lineage & Testing:** dbt Core (`dbt-duckdb`)
- **Analysis & Visualization:** Python (`pandas`, `plotly`)
- **BI Dashboards:** Metabase + PostgreSQL (Docker)

---

## Headline Business Findings
*(Every figure comes from reproducible mart-only SQL queries in `analysis/` — see [docs/insights_memo.md](docs/insights_memo.md) and [docs/findings.md](docs/findings.md).)*

1. **One-time buyers drive 94.34% of revenue:** Only `2,888` of `94,990` valid customers (`3.04%`) placed more than one order (`analysis/q2_repeat_rate.sql`), and major cohorts show `0.22%–0.71%` month-1 retention (`analysis/q2_cohort_retention.sql`).
2. **Delivery delays beyond 3 days align with sharp review drops:** Average review scores fall from `4.29` (`6.59%` 1-star) on on-time deliveries to `2.32` (`53.02%` 1-star) at `4–7` days late and `1.73` (`68.79%` 1-star) beyond `7` days late (`analysis/q3_lateness_vs_reviews.sql`), with Northeastern states (`AL` `23.87%`, `MA` `19.53%`) and `RJ` (`13.41%`) showing the highest late rates (`analysis/q3_state_late_rates.sql`).
3. **Top 10% of sellers generate 66.68% of revenue:** `306` of `3,053` active sellers account for `10,492,372.82` BRL (`analysis/q4_seller_concentration.sql`), while among `814` sellers with `>= 20` orders, the bottom quartile by review score (`203` sellers) averages `12.34%` late deliveries vs. `4.92%` for the top quartile (`analysis/q4_seller_top_bottom_quality.sql`).

---

## Dashboards & Data Lineage

### Executive KPIs
![Executive KPIs Dashboard](dashboard/screenshots/executive_kpis.png)

### Delivery & Satisfaction
![Delivery and Satisfaction Dashboard](dashboard/screenshots/delivery_satisfaction.png)

### Customer Retention & Segmentation
![Customer Retention and Segmentation Dashboard](dashboard/screenshots/customer_retention.png)

### dbt Lineage Graph
![dbt Lineage Graph](dashboard/screenshots/dbt_lineage.png)

---

## Documentation
- [Operations Insights Memo](docs/insights_memo.md) — executive summary, prioritized actions, and limitations
- [Detailed Findings](docs/findings.md) — all 6 business questions with sample sizes and exact figures
- [Data Profile](docs/data_profile.md) — raw table profiling, null counts, and structural anomalies
- [Modeling Decisions](docs/modeling_decisions.md) — grain choices, deduplication, and fan-out prevention
- [Data Quality Report](docs/data_quality.md) — `warn`-level business-rule test results
- [Dashboard Guide](docs/dashboard_guide.md) — Metabase card definitions and filter wiring

---

## How to Reproduce
1. **Install dependencies** (Python 3.10+):
   ```bash
   python3 -m venv .venv && source .venv/bin/activate
   pip install -r requirements.txt
   ```
2. **Load & profile raw Olist CSVs** (place the 9 Kaggle CSVs in `data/raw/`):
   ```bash
   python -m ingest.load_raw
   python -m ingest.profile
   ```
3. **Build & test the dbt warehouse:**
   ```bash
   cd warehouse/dbt_project
   dbt build --profiles-dir .
   ```
4. **Run analysis queries & export Plotly charts:**
   ```bash
   python -m analysis.generate_charts
   ```
5. **Launch Metabase & provision dashboards:**
   ```bash
   bash dashboard/start_metabase.sh
   python -m dashboard.export_marts_to_postgres
   OLIST_METABASE_USER="you@example.com" OLIST_METABASE_PASSWORD="your-password" python -m dashboard.provision_metabase
   ```
