# Data Quality Report

This document records real data quality anomalies surfaced by `dbt build` tests. Failing business-rule tests are retained with `severity = warn` rather than deleted or silently filtered out.

## Summary of Warn-Level Test Findings

| Test | Failing Rows | Severity | Explanation & Analytical Impact |
| --- | ---: | --- | --- |
| `assert_delivered_has_delivery_timestamp` | 8 | `warn` | 8 orders out of 96,478 marked `order_status = 'delivered'` have `order_delivered_customer_at IS NULL` (7 have `order_delivered_carrier_at` populated; 1 order, `2d858f451373b04fb5c984a1cc2defaf`, has both carrier and customer delivery timestamps `NULL`). Likely missing carrier confirmation sync in source data. Delivery lead-time and on-time delivery analyses should filter `order_delivered_customer_at IS NOT NULL`. |
| `assert_delivered_order_has_items_and_payment` | 1 | `warn` | 1 delivered order (`bfbd0f9bdef84302105ad712db648a6c`, purchased `2016-09-15 12:16:38`) has `item_count = 3` (`item_total = 134.97` BRL) but `payment_count = 0` and `payment_total = 0.00` BRL. This matches the 1 order missing from `raw.olist_order_payments_dataset` in `docs/data_profile.md`. Revenue analyses based on `item_total` vs `payment_total` will differ by this unrecorded payment unless reconciled. |

## Reproducible Queries

### 1. Delivered orders missing `order_delivered_customer_at` (8 rows)
```sql
SELECT
    order_id,
    order_status,
    order_purchased_at,
    order_delivered_carrier_at,
    order_delivered_customer_at,
    item_count,
    payment_total
FROM main_marts.fct_orders
WHERE order_status = 'delivered'
  AND order_delivered_customer_at IS NULL;
```

### 2. Delivered orders missing items or positive payment (1 row)
```sql
SELECT
    order_id,
    order_status,
    order_purchased_at,
    item_count,
    item_total,
    payment_total,
    payment_count
FROM main_marts.fct_orders
WHERE order_status = 'delivered'
  AND (item_count = 0 OR payment_total <= 0);
```

## Passing Business Rules (0 Failing Rows)
- `assert_delivered_not_before_purchase`: 0 rows (all delivered orders with a delivery timestamp were delivered at or after purchase).
- `assert_approved_not_before_purchase`: 0 rows (all non-null approval timestamps are at or after purchase).
- `assert_payment_total_non_negative`: 0 rows (no negative order payment totals).
- `assert_item_price_positive`: 0 rows (all order items have `item_price > 0`).
- `assert_freight_value_non_negative`: 0 rows (no negative freight values).
- All primary key `unique` / `not_null` tests, foreign key `relationships` tests, and `accepted_values` tests (`order_status`, `review_score` 1–5): 0 failures.

