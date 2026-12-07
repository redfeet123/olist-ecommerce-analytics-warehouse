{% docs metric_orders %}
Count of distinct valid orders (`COUNT(DISTINCT order_id)`).
**Exclusions:** Excludes orders with `order_status IN ('canceled', 'unavailable')`.
{% enddocs %}

{% docs metric_revenue %}
Gross merchandise revenue including freight (`SUM(item_total + freight_total)` at order grain, or `SUM(total_item_value)` at item grain, in BRL).
**Exclusions:** Excludes orders with `order_status IN ('canceled', 'unavailable')`.
{% enddocs %}

{% docs metric_aov %}
Average Order Value: `revenue / orders` in BRL.
**Exclusions:** Excludes orders with `order_status IN ('canceled', 'unavailable')`.
{% enddocs %}

{% docs metric_items_per_order %}
Average number of line items per order (`SUM(item_count) / COUNT(DISTINCT order_id)`).
**Exclusions:** Excludes orders with `order_status IN ('canceled', 'unavailable')`.
{% enddocs %}

{% docs metric_freight_share_of_revenue %}
Share of gross revenue attributable to shipping freight (`SUM(freight_total) / SUM(item_total + freight_total)`).
**Exclusions:** Excludes orders with `order_status IN ('canceled', 'unavailable')`.
{% enddocs %}

{% docs metric_avg_delivery_days %}
Average elapsed days between `order_purchased_at` and `order_delivered_customer_at` (`AVG(DATE_DIFF('second', order_purchased_at, order_delivered_customer_at) / 86400.0)`).
**Exclusions:** Includes only orders with `order_status = 'delivered'` AND `order_delivered_customer_at IS NOT NULL` (excludes the 8 delivered orders missing a delivery timestamp documented in `docs/data_quality.md`).
{% enddocs %}

{% docs metric_late_delivery_rate %}
Share of delivered orders arriving strictly after `order_estimated_delivery_at` (`AVG(CASE WHEN order_delivered_customer_at > order_estimated_delivery_at THEN 1.0 ELSE 0.0 END)`).
**Exclusions:** Includes only orders with `order_status = 'delivered'` AND `order_delivered_customer_at IS NOT NULL`.
{% enddocs %}

{% docs metric_cohort_retention %}
Monthly customer retention by first-purchase month (`cohort_month`) for `customer_unique_id`. `month_N_customers` counts distinct customers from the cohort who placed at least one order `N` calendar months after their `cohort_month` (for `N IN (0, 1, 2, 3, 6)`).
**Exclusions:** Excludes orders with `order_status IN ('canceled', 'unavailable')`.
{% enddocs %}

{% docs metric_avg_review_score %}
Mean customer review score (1–5) averaged at the `(entity, order_id)` grain so multi-item orders are weighted once per order.
**Exclusions:** Excludes orders with `order_status IN ('canceled', 'unavailable')` and orders where `review_score IS NULL`.
{% enddocs %}

{% docs metric_revenue_share %}
Seller's share of total marketplace gross revenue (`seller_revenue / SUM(seller_revenue) OVER ()`).
**Exclusions:** Excludes orders with `order_status IN ('canceled', 'unavailable')`.
{% enddocs %}

{% docs metric_avg_price %}
Mean unit item price in BRL (`AVG(item_price)`) across line items in the category, excluding freight.
**Exclusions:** Excludes orders with `order_status IN ('canceled', 'unavailable')`.
{% enddocs %}

