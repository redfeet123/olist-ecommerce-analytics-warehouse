# E-commerce Analytics Warehouse and Insights (Olist)

End-to-end analytics engineering and data analysis portfolio project built on the Olist Brazilian E-Commerce dataset.

## Stack
- **Storage & Query Engine:** DuckDB
- **Transformations & Testing:** dbt Core (`dbt-duckdb`)
- **Ingestion & Analysis:** Python (`pandas`, `plotly`)
- **BI Dashboard:** Metabase

## Project Structure
```text
.
├── data/
│   └── raw/                  # Raw Olist CSVs (read-only, gitignored)
├── ingest/                   # Python scripts to load raw CSVs into DuckDB
├── warehouse/
│   └── dbt_project/          # dbt models, schema tests, and metrics
├── analysis/                 # SQL queries and notebooks for business questions
├── dashboard/                # Metabase setup and dashboard documentation/exports
├── docs/                     # Findings, recommendations, and architecture notes
├── requirements.txt
├── .gitignore
└── README.md
```

## Principles
- Raw files in `data/raw/` are never modified.
- Every metric or figure cited in `docs/` must be backed by a reproducible SQL query in `analysis/` or a dbt model in `warehouse/dbt_project/`.

