# Modeling Decisions

All observed raw counts below come from [docs/data_profile.md](file:///home/tekglide/Documents/end-to-end%20e-commerce%20analytics/docs/data_profile.md).

## 1. Staging Layer Contract (`models/staging/`)
- **Materialization:** Views in schema `main_staging` (`+schema: staging`, `+materialized: view`).
- **Scope:** Strictly 1:1 with `raw.*` source tables. No joins, no filtering, no deduplication, and no business logic.
- **Standardization applied in staging:**
  - Column names normalized to `snake_case` (including `product_name_lenght` -> `product_name_length` and `product_description_lenght` -> `product_description_length` in `stg_products`).
  - Timestamps cast to `TIMESTAMP`.
  - Monetary fields (`item_price`, `freight_value`, `payment_value`) cast to `DECIMAL(12, 2)`.
  - Coordinates (`geolocation_lat`, `geolocation_lng`) cast to `DOUBLE`.
  - Strings trimmed; status/type/city/category values lowercased; 2-letter state codes uppercased; empty review comments and product categories converted to `NULL` via `NULLIF(..., '')`.

## 2. Marts Layer Decisions (`models/marts/`)
All mart models are materialized as tables in `main_marts` (`+schema: marts`, `+materialized: table`) using natural keys consistently across dimensions and facts.

### 2.1 Customer Key & Repeat Buyers (`dim_customer`)
- **Observed in `raw.olist_customers_dataset`:** `99,441` rows with `99,441` distinct `customer_id` values, but only `96,096` distinct `customer_unique_id` values (`3,345` extra rows across `2,997` repeat `customer_unique_id`s).
- **Decision:** `dim_customer` uses `customer_unique_id` as its grain and primary key (`96,096` rows). For repeat customers with multiple orders, `customer_zip_code_prefix`, `customer_city`, and `customer_state` are taken from their most recent order (`order_purchased_at DESC NULLS LAST, customer_id DESC`).
- **Reason:** Olist generates a new `customer_id` for every order, so keying on `customer_id` would double-count repeat customers and break retention/LTV analysis.

### 2.2 Geolocation Many-to-One Fan-Out (`dim_customer`, `dim_seller`)
- **Observed in `raw.olist_geolocation_dataset`:** `1,000,163` rows across `19,015` distinct `geolocation_zip_code_prefix` values (`981,148` extra rows across `17,972` zip prefixes).
- **Decision:** Aggregate `stg_geolocation` to one row per `geolocation_zip_code_prefix` using `AVG(geolocation_lat)` and `AVG(geolocation_lng)` before `LEFT JOIN`ing to `dim_customer` and `dim_seller`.
- **Reason:** Joining raw geolocation directly onto customers or sellers would multiply rows by dozens to hundreds of times per zip prefix.

### 2.3 Multiple Reviews per Order & Shared `review_id` (`fct_orders`)
- **Observed in `raw.olist_order_reviews_dataset`:** `99,224` rows across `98,673` distinct `order_id`s (`547` `order_id`s have multiple reviews totaling `551` extra rows; `768` orders in `raw.olist_orders_dataset` have no review; `789` `review_id`s are shared across multiple `order_id`s).
- **Decision:** In `fct_orders`, deduplicate `stg_order_reviews` to one row per `order_id` using `ROW_NUMBER() OVER (PARTITION BY order_id ORDER BY review_answered_at DESC NULLS LAST, review_created_at DESC NULLS LAST, review_id DESC) = 1`, and `LEFT JOIN` onto `stg_orders` (leaving `review_score` as `NULL` for the `768` orders without reviews).
- **Reason:** Taking the latest answered review per `order_id` preserves the strict one-row-per-order grain of `fct_orders` (`99,441` rows) without averaging discrete 1–5 integer scores.

### 2.4 Orders Without Items or Payments & Multi-Row Fan-Out (`fct_orders`, `fct_order_items`)
- **Observed:**
  - `raw.olist_order_items_dataset`: `112,650` rows (`98,666` distinct `order_id`s; `775` orders have no items; `9,803` `order_id`s have multiple items).
  - `raw.olist_order_payments_dataset`: `103,886` rows (`99,440` distinct `order_id`s; `1` order has no payments; `2,961` `order_id`s have multiple payments).
- **Decision:**
  - In `fct_orders`, pre-aggregate `stg_order_items` (`item_count`, `item_total`, `freight_total`) and `stg_order_payments` (`payment_total`, `payment_count`) to `order_id` grain before `LEFT JOIN`ing onto `stg_orders`, coalescing missing counts/totals to `0`.
  - Keep `fct_order_items` at `(order_id, order_item_id)` grain (`112,650` rows) with composite natural key `order_item_key`.
- **Reason:** Pre-aggregation prevents cross-product fan-out between multiple items and multiple payment installments on the same order, while `LEFT JOIN` preserves all `99,441` orders (including canceled/unavailable orders with no items).

### 2.5 Unmapped & Null Product Categories (`dim_product`)
- **Observed:** `raw.olist_products_dataset` has `32,951` rows with `610` `NULL` `product_category_name` values (`1.85%`) and `73` distinct Portuguese category names, while `raw.product_category_name_translation` has `71` rows.
- **Decision:** `LEFT JOIN` `stg_products` to `stg_category_translation` and set `product_category_name_english = COALESCE(t.product_category_name_english, p.product_category_name, 'uncategorized')`.
- **Reason:** Preserves all `32,951` products without dropping `NULL` or untranslated categories.

### 2.6 Calendar Coverage (`dim_date`)
- **Observed in `raw.olist_orders_dataset`:** `order_purchase_timestamp` spans `2016-09-04` to `2018-10-17`, and `order_estimated_delivery_date` extends to `2018-11-12`.
- **Decision:** Generate a contiguous daily spine from `MIN(order_purchased_at::DATE)` through `MAX(GREATEST(order_purchased_at::DATE, order_estimated_delivery_at::DATE, COALESCE(order_delivered_customer_at::DATE, order_purchased_at::DATE)))`.
- **Reason:** Ensures every purchase, delivery, and estimated delivery date resolves to a valid `dim_date` row with zero gaps.
