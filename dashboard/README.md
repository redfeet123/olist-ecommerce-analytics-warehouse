# Metabase + PostgreSQL Docker Setup

Metabase does not ship with a built-in DuckDB driver, so this setup exports the dbt mart tables (`main_marts.*`) from `warehouse/olist.duckdb` into a PostgreSQL container and connects Metabase via its native PostgreSQL driver.

## 1. Install Python Export Dependencies
```bash
pip install -r requirements.txt
```

## 2. Start PostgreSQL and Metabase in Docker
Make sure the Docker daemon is running (`sudo systemctl start docker`), then run:
```bash
bash dashboard/start_metabase.sh
```
This creates:
- `olist-postgres` on host port `5433` (`5432` inside `olist_bi_net`) with persistent volume `olist_pg_data`
- `olist-metabase` on port `3000` with persistent volume `olist_metabase_data` (`/metabase-data/metabase.db`)
- Shared Docker network `olist_bi_net`

## 3. Export DuckDB Marts to PostgreSQL
```bash
python -m dashboard.export_marts_to_postgres
```
Rerun this command any time you run `dbt build` to refresh the `marts` schema in PostgreSQL.

## 4. Connect Metabase to PostgreSQL
1. Open `http://localhost:3000` and complete the initial Metabase user setup.
2. Go to **Admin Settings → Databases → Add database**:
   - **Database type:** `PostgreSQL`
   - **Display name:** `Olist Warehouse`
   - **Host:** `olist-postgres` *(do not use `localhost` inside Metabase)*
   - **Port:** `5432` *(do not use `5433`; `5433` is only for host scripts)*
   - **Database name:** `olist_bi`
   - 
   **Username:** `metabase`
   - **Password:** `metabase`
   - **Use a secure connection (SSL):** `OFF`
   - **Schemas to sync:** `marts`
3. Follow [docs/dashboard_guide.md](file:///home/tekglide/Documents/end-to-end%20e-commerce%20analytics/docs/dashboard_guide.md) to build the three dashboards, and save screenshots in `dashboard/screenshots/` for the project `README.md`.

