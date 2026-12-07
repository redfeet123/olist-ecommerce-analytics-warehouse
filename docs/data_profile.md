# Raw Data Profile

- **Generated:** 2026-12-07 11:24:30 UTC
- **Database:** `olist.duckdb` (schema `raw`)
- **Tables profiled:** 9

## Table Summary

| Table | Rows | Columns |
| --- | ---: | ---: |
| `olist_customers_dataset` | 99,441 | 5 |
| `olist_geolocation_dataset` | 1,000,163 | 5 |
| `olist_order_items_dataset` | 112,650 | 7 |
| `olist_order_payments_dataset` | 103,886 | 5 |
| `olist_order_reviews_dataset` | 99,224 | 7 |
| `olist_orders_dataset` | 99,441 | 8 |
| `olist_products_dataset` | 32,951 | 9 |
| `olist_sellers_dataset` | 3,095 | 4 |
| `product_category_name_translation` | 71 | 2 |

## Cross-Table & Structural Observations

- **`olist_orders_dataset` vs `olist_order_items_dataset` (`order_id`):** 775 orders in `olist_orders_dataset` have no rows in `olist_order_items_dataset`; 0 `order_id`s in `olist_order_items_dataset` are missing from `olist_orders_dataset`; 9,803 `order_id`s appear multiple times in `olist_order_items_dataset`.
  - Query: `SELECT COUNT(*) FROM "raw"."olist_orders_dataset" b LEFT JOIN (SELECT DISTINCT order_id FROM "raw"."olist_order_items_dataset") o ON b.order_id = o.order_id WHERE o.order_id IS NULL`
- **`olist_orders_dataset` vs `olist_order_payments_dataset` (`order_id`):** 1 orders in `olist_orders_dataset` have no rows in `olist_order_payments_dataset`; 0 `order_id`s in `olist_order_payments_dataset` are missing from `olist_orders_dataset`; 2,961 `order_id`s appear multiple times in `olist_order_payments_dataset`.
  - Query: `SELECT COUNT(*) FROM "raw"."olist_orders_dataset" b LEFT JOIN (SELECT DISTINCT order_id FROM "raw"."olist_order_payments_dataset") o ON b.order_id = o.order_id WHERE o.order_id IS NULL`
- **`olist_orders_dataset` vs `olist_order_reviews_dataset` (`order_id`):** 768 orders in `olist_orders_dataset` have no rows in `olist_order_reviews_dataset`; 0 `order_id`s in `olist_order_reviews_dataset` are missing from `olist_orders_dataset`; 547 `order_id`s appear multiple times in `olist_order_reviews_dataset`.
  - Query: `SELECT COUNT(*) FROM "raw"."olist_orders_dataset" b LEFT JOIN (SELECT DISTINCT order_id FROM "raw"."olist_order_reviews_dataset") o ON b.order_id = o.order_id WHERE o.order_id IS NULL`
- **`olist_order_reviews_dataset` shared `review_id` across multiple `order_id`s:** 789 `review_id` values are linked to more than one `order_id`.
  - Query: `SELECT COUNT(*) FROM (SELECT review_id FROM "raw"."olist_order_reviews_dataset" GROUP BY review_id HAVING COUNT(DISTINCT order_id) > 1)`

## `raw.olist_customers_dataset` (99,441 rows)

### Columns & Nulls

| Column | Type | Nulls | Null % | Distinct |
| --- | --- | ---: | ---: | ---: |
| `customer_id` | `VARCHAR` | 0 | 0.00% | 99,441 |
| `customer_unique_id` | `VARCHAR` | 0 | 0.00% | 96,096 |
| `customer_zip_code_prefix` | `VARCHAR` | 0 | 0.00% | 14,994 |
| `customer_city` | `VARCHAR` | 0 | 0.00% | 4,119 |
| `customer_state` | `VARCHAR` | 0 | 0.00% | 27 |

### Apparent Key Duplicate Checks

| Key Candidate | Non-Null Rows | Distinct Keys | Extra Duplicate Rows | Keys Appearing >1x |
| --- | ---: | ---: | ---: | ---: |
| `customer_id` | 99,441 | 99,441 | 0 | 0 |
| `customer_unique_id` | 99,441 | 96,096 | 3,345 | 2,997 |

## `raw.olist_geolocation_dataset` (1,000,163 rows)

### Columns & Nulls

| Column | Type | Nulls | Null % | Distinct |
| --- | --- | ---: | ---: | ---: |
| `geolocation_zip_code_prefix` | `VARCHAR` | 0 | 0.00% | 19,015 |
| `geolocation_lat` | `DOUBLE` | 0 | 0.00% | 717,372 |
| `geolocation_lng` | `DOUBLE` | 0 | 0.00% | 717,615 |
| `geolocation_city` | `VARCHAR` | 0 | 0.00% | 8,011 |
| `geolocation_state` | `VARCHAR` | 0 | 0.00% | 27 |

### Apparent Key Duplicate Checks

| Key Candidate | Non-Null Rows | Distinct Keys | Extra Duplicate Rows | Keys Appearing >1x |
| --- | ---: | ---: | ---: | ---: |
| `geolocation_zip_code_prefix` | 1,000,163 | 19,015 | 981,148 | 17,972 |

## `raw.olist_order_items_dataset` (112,650 rows)

### Columns & Nulls

| Column | Type | Nulls | Null % | Distinct |
| --- | --- | ---: | ---: | ---: |
| `order_id` | `VARCHAR` | 0 | 0.00% | 98,666 |
| `order_item_id` | `BIGINT` | 0 | 0.00% | 21 |
| `product_id` | `VARCHAR` | 0 | 0.00% | 32,951 |
| `seller_id` | `VARCHAR` | 0 | 0.00% | 3,095 |
| `shipping_limit_date` | `TIMESTAMP` | 0 | 0.00% | 93,318 |
| `price` | `DOUBLE` | 0 | 0.00% | 5,968 |
| `freight_value` | `DOUBLE` | 0 | 0.00% | 6,999 |

### Apparent Key Duplicate Checks

| Key Candidate | Non-Null Rows | Distinct Keys | Extra Duplicate Rows | Keys Appearing >1x |
| --- | ---: | ---: | ---: | ---: |
| `order_id` | 112,650 | 98,666 | 13,984 | 9,803 |
| `order_item_id` | 112,650 | 21 | 112,629 | 20 |
| `product_id` | 112,650 | 32,951 | 79,699 | 14,834 |
| `seller_id` | 112,650 | 3,095 | 109,555 | 2,586 |
| `order_id, order_item_id` | 112,650 | 112,650 | 0 | 0 |

### Date / Timestamp Ranges

| Column | Min | Max |
| --- | --- | --- |
| `shipping_limit_date` | `2016-09-19 00:15:34` | `2020-04-09 22:35:08` |

## `raw.olist_order_payments_dataset` (103,886 rows)

### Columns & Nulls

| Column | Type | Nulls | Null % | Distinct |
| --- | --- | ---: | ---: | ---: |
| `order_id` | `VARCHAR` | 0 | 0.00% | 99,440 |
| `payment_sequential` | `BIGINT` | 0 | 0.00% | 29 |
| `payment_type` | `VARCHAR` | 0 | 0.00% | 5 |
| `payment_installments` | `BIGINT` | 0 | 0.00% | 24 |
| `payment_value` | `DOUBLE` | 0 | 0.00% | 29,077 |

### Apparent Key Duplicate Checks

| Key Candidate | Non-Null Rows | Distinct Keys | Extra Duplicate Rows | Keys Appearing >1x |
| --- | ---: | ---: | ---: | ---: |
| `order_id` | 103,886 | 99,440 | 4,446 | 2,961 |
| `order_id, payment_sequential` | 103,886 | 103,886 | 0 | 0 |

### Distinct Values (Status / Low-Cardinality Columns)

**`payment_type`**

| Value | Count |
| --- | ---: |
| `credit_card` | 76,795 |
| `boleto` | 19,784 |
| `voucher` | 5,775 |
| `debit_card` | 1,529 |
| `not_defined` | 3 |

## `raw.olist_order_reviews_dataset` (99,224 rows)

### Columns & Nulls

| Column | Type | Nulls | Null % | Distinct |
| --- | --- | ---: | ---: | ---: |
| `review_id` | `VARCHAR` | 0 | 0.00% | 98,410 |
| `order_id` | `VARCHAR` | 0 | 0.00% | 98,673 |
| `review_score` | `BIGINT` | 0 | 0.00% | 5 |
| `review_comment_title` | `VARCHAR` | 87,656 | 88.34% | 4,527 |
| `review_comment_message` | `VARCHAR` | 58,247 | 58.70% | 36,159 |
| `review_creation_date` | `TIMESTAMP` | 0 | 0.00% | 636 |
| `review_answer_timestamp` | `TIMESTAMP` | 0 | 0.00% | 98,248 |

### Apparent Key Duplicate Checks

| Key Candidate | Non-Null Rows | Distinct Keys | Extra Duplicate Rows | Keys Appearing >1x |
| --- | ---: | ---: | ---: | ---: |
| `review_id` | 99,224 | 98,410 | 814 | 789 |
| `order_id` | 99,224 | 98,673 | 551 | 547 |
| `review_id, order_id` | 99,224 | 99,224 | 0 | 0 |

### Date / Timestamp Ranges

| Column | Min | Max |
| --- | --- | --- |
| `review_creation_date` | `2016-10-02 00:00:00` | `2018-08-31 00:00:00` |
| `review_answer_timestamp` | `2016-10-07 18:32:28` | `2018-10-29 12:27:35` |

## `raw.olist_orders_dataset` (99,441 rows)

### Columns & Nulls

| Column | Type | Nulls | Null % | Distinct |
| --- | --- | ---: | ---: | ---: |
| `order_id` | `VARCHAR` | 0 | 0.00% | 99,441 |
| `customer_id` | `VARCHAR` | 0 | 0.00% | 99,441 |
| `order_status` | `VARCHAR` | 0 | 0.00% | 8 |
| `order_purchase_timestamp` | `TIMESTAMP` | 0 | 0.00% | 98,875 |
| `order_approved_at` | `TIMESTAMP` | 160 | 0.16% | 90,733 |
| `order_delivered_carrier_date` | `TIMESTAMP` | 1,783 | 1.79% | 81,018 |
| `order_delivered_customer_date` | `TIMESTAMP` | 2,965 | 2.98% | 95,664 |
| `order_estimated_delivery_date` | `TIMESTAMP` | 0 | 0.00% | 459 |

### Apparent Key Duplicate Checks

| Key Candidate | Non-Null Rows | Distinct Keys | Extra Duplicate Rows | Keys Appearing >1x |
| --- | ---: | ---: | ---: | ---: |
| `order_id` | 99,441 | 99,441 | 0 | 0 |
| `customer_id` | 99,441 | 99,441 | 0 | 0 |

### Date / Timestamp Ranges

| Column | Min | Max |
| --- | --- | --- |
| `order_purchase_timestamp` | `2016-09-04 21:15:19` | `2018-10-17 17:30:18` |
| `order_approved_at` | `2016-09-15 12:16:38` | `2018-09-03 17:40:06` |
| `order_delivered_carrier_date` | `2016-10-08 10:34:01` | `2018-09-11 19:48:28` |
| `order_delivered_customer_date` | `2016-10-11 13:46:32` | `2018-10-17 13:22:46` |
| `order_estimated_delivery_date` | `2016-09-30 00:00:00` | `2018-11-12 00:00:00` |

### Distinct Values (Status / Low-Cardinality Columns)

**`order_status`**

| Value | Count |
| --- | ---: |
| `delivered` | 96,478 |
| `shipped` | 1,107 |
| `canceled` | 625 |
| `unavailable` | 609 |
| `invoiced` | 314 |
| `processing` | 301 |
| `created` | 5 |
| `approved` | 2 |

## `raw.olist_products_dataset` (32,951 rows)

### Columns & Nulls

| Column | Type | Nulls | Null % | Distinct |
| --- | --- | ---: | ---: | ---: |
| `product_id` | `VARCHAR` | 0 | 0.00% | 32,951 |
| `product_category_name` | `VARCHAR` | 610 | 1.85% | 73 |
| `product_name_lenght` | `BIGINT` | 610 | 1.85% | 66 |
| `product_description_lenght` | `BIGINT` | 610 | 1.85% | 2,960 |
| `product_photos_qty` | `BIGINT` | 610 | 1.85% | 19 |
| `product_weight_g` | `BIGINT` | 2 | 0.01% | 2,204 |
| `product_length_cm` | `BIGINT` | 2 | 0.01% | 99 |
| `product_height_cm` | `BIGINT` | 2 | 0.01% | 102 |
| `product_width_cm` | `BIGINT` | 2 | 0.01% | 95 |

### Apparent Key Duplicate Checks

| Key Candidate | Non-Null Rows | Distinct Keys | Extra Duplicate Rows | Keys Appearing >1x |
| --- | ---: | ---: | ---: | ---: |
| `product_id` | 32,951 | 32,951 | 0 | 0 |

## `raw.olist_sellers_dataset` (3,095 rows)

### Columns & Nulls

| Column | Type | Nulls | Null % | Distinct |
| --- | --- | ---: | ---: | ---: |
| `seller_id` | `VARCHAR` | 0 | 0.00% | 3,095 |
| `seller_zip_code_prefix` | `VARCHAR` | 0 | 0.00% | 2,246 |
| `seller_city` | `VARCHAR` | 0 | 0.00% | 611 |
| `seller_state` | `VARCHAR` | 0 | 0.00% | 23 |

### Apparent Key Duplicate Checks

| Key Candidate | Non-Null Rows | Distinct Keys | Extra Duplicate Rows | Keys Appearing >1x |
| --- | ---: | ---: | ---: | ---: |
| `seller_id` | 3,095 | 3,095 | 0 | 0 |

### Distinct Values (Status / Low-Cardinality Columns)

**`seller_state`**

| Value | Count |
| --- | ---: |
| `SP` | 1,849 |
| `PR` | 349 |
| `MG` | 244 |
| `SC` | 190 |
| `RJ` | 171 |
| `RS` | 129 |
| `GO` | 40 |
| `DF` | 30 |
| `ES` | 23 |
| `BA` | 19 |
| `CE` | 13 |
| `PE` | 9 |
| `PB` | 6 |
| `MS` | 5 |
| `RN` | 5 |
| `MT` | 4 |
| `RO` | 2 |
| `SE` | 2 |
| `AC` | 1 |
| `AM` | 1 |
| `MA` | 1 |
| `PA` | 1 |
| `PI` | 1 |

## `raw.product_category_name_translation` (71 rows)

### Columns & Nulls

| Column | Type | Nulls | Null % | Distinct |
| --- | --- | ---: | ---: | ---: |
| `product_category_name` | `VARCHAR` | 0 | 0.00% | 71 |
| `product_category_name_english` | `VARCHAR` | 0 | 0.00% | 71 |

### Apparent Key Duplicate Checks

| Key Candidate | Non-Null Rows | Distinct Keys | Extra Duplicate Rows | Keys Appearing >1x |
| --- | ---: | ---: | ---: | ---: |
| `product_category_name` | 71 | 71 | 0 | 0 |
