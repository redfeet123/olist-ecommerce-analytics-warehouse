# Metabase Dashboard Guide

This guide walks through building the three portfolio dashboards in Metabase from the `main_marts` tables.

> [!TIP]
> **Portfolio Reminder:** Once you finish building and arranging the three dashboards, take full-page screenshots of each dashboard (and individual key cards) and save them under `dashboard/screenshots/` so you can embed them in [README.md](file:///home/tekglide/Documents/end-to-end%20e-commerce%20analytics/README.md).

---

## Dashboard 1: Executive KPIs

**Recommended Dashboard Filters:**
- **Date Range (`purchase_month` / `order_purchase_date`):** Default to `2017-01-01` – `2018-08-31` (full operating months; excludes partial edge months `2016-09`–`2016-12` and `2018-09`).
- **Category (`product_category_name_english`):** Multi-select filter wired to category-level cards (or `fct_order_items` + `dim_product`).
- **Customer State (`customer_state`):** Multi-select filter when slicing by `fct_orders` + `dim_customer`.

| Card | Visualization | Source Mart(s) | Exact Fields / Logic |
| --- | --- | --- | --- |
| **Total Revenue, Orders, AOV** | Number (KPI tiles) | `mart_monthly_kpis` | `SUM(revenue)`, `SUM(orders)`, `SUM(revenue) / SUM(orders)` |
| **Monthly Revenue & Orders Trend** | Combo Line + Bar | `mart_monthly_kpis` | X: `purchase_month`; Bars: `revenue`; Line: `orders` |
| **Monthly Average Order Value (AOV)** | Line Chart | `mart_monthly_kpis` | X: `purchase_month`; Y: `average_order_value` |
| **Top 10 Categories by Revenue** | Horizontal Bar | `mart_category_performance` | Y: `product_category_name_english`; X: `revenue` (sorted DESC, limit 10) |
| **Freight Share of Revenue Trend** | Line / Area Chart | `mart_monthly_kpis` | X: `purchase_month`; Y: `freight_share_of_revenue` (format as `%`) |

---

## Dashboard 2: Delivery & Satisfaction

**Recommended Dashboard Filters:**
- **Date Range (`purchase_month` / `order_purchase_date`):** Wired to both `mart_delivery_performance.purchase_month` and `fct_orders.order_purchase_date`.
- **Customer State (`customer_state`):** Wired to `mart_delivery_performance.customer_state` (and `dim_customer.customer_state` via `fct_orders`).
- **Seller State (`seller_state`):** Wired to `mart_delivery_performance.seller_state`.

| Card | Visualization | Source Mart(s) | Exact Fields / Logic |
| --- | --- | --- | --- |
| **Overall Late Delivery Rate & Avg Days** | Number (KPI tiles) | `mart_delivery_performance` | `SUM(late_orders) / SUM(delivered_orders)`, `SUM(avg_delivery_days * delivered_orders) / SUM(delivered_orders)` |
| **Late Delivery Rate by Customer State** | Bar Chart / Brazil Map | `mart_delivery_performance` | X: `customer_state`; Y: `SUM(late_orders) / SUM(delivered_orders)` (sorted DESC) |
| **Avg Delivery Days by Customer State** | Horizontal Bar | `mart_delivery_performance` | Y: `customer_state`; X: `SUM(avg_delivery_days * delivered_orders) / SUM(delivered_orders)` |
| **Review Score by Lateness Band** | Bar Chart | `fct_orders` | Native SQL question (see `analysis/q3_lateness_vs_reviews.sql`) bucketing `order_delivered_customer_at - order_estimated_delivery_at` into `On time / early`, `1–3 days late`, `4–7 days late`, `Over 7 days late`; Y: `AVG(review_score)` |
| **1-Star Review Share by Lateness Band** | Bar Chart | `fct_orders` | Same lateness buckets from `fct_orders`; Y: `% where review_score = 1` |

---

## Dashboard 3: Customer Retention & Segmentation

**Recommended Dashboard Filters:**
- **Cohort Month (`cohort_month`):** Date range filter on `mart_customer_retention.cohort_month` (e.g., `2017-01-01` to `2018-06-01` to focus on mature cohorts).
- **Customer State (`customer_state`):** Optional filter when using `fct_orders` + `dim_customer` for state-level repeat rates.

| Card | Visualization | Source Mart(s) | Exact Fields / Logic |
| --- | --- | --- | --- |
| **Repeat Purchase Rate (%)** | Number (KPI tile) | `fct_orders` | Native SQL question (see `analysis/q2_repeat_rate.sql`): `% of customer_unique_id with > 1 non-canceled/unavailable order` |
| **Cohort Retention Table** | Pivot / Table (with conditional formatting) | `mart_customer_retention` | Rows: `cohort_month`; Columns: `cohort_size`, `month_1_retention_rate`, `month_3_retention_rate`, `month_6_retention_rate` (and `month_0..6_customers`) |
| **RFM Segment Sizes (Customers vs. Revenue Share)** | Grouped Bar / Table | `fct_orders` | Native SQL question (see `analysis/q5_rfm_segmentation.sql`): `segment`, `customers`, `customer_share_pct`, `revenue_share_pct` |
| **Top Sellers by Revenue & Quality** | Table | `mart_seller_performance` | `seller_id`, `seller_state`, `revenue`, `orders`, `avg_review_score`, `late_delivery_rate` (filter `orders >= 20`) |

