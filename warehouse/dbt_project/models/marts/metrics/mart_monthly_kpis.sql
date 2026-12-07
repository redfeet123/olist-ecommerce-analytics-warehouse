-- Grain: purchase_month (YYYY-MM-01).
-- Exclusions: excludes orders with order_status in ('canceled', 'unavailable').
-- Revenue definition: item_total + freight_total (gross order value in BRL).

with valid_orders as (
    select
        order_id,
        date_trunc('month', order_purchase_date)::date as purchase_month,
        item_count,
        item_total,
        freight_total,
        (item_total + freight_total)::decimal(12, 2) as order_revenue
    from {{ ref('fct_orders') }}
    where order_status not in ('canceled', 'unavailable')
)

select
    purchase_month,
    count(distinct order_id) as orders,
    sum(order_revenue)::decimal(14, 2) as revenue,
    (sum(order_revenue) / nullif(count(distinct order_id), 0))::decimal(12, 2) as average_order_value,
    (sum(item_count)::double / nullif(count(distinct order_id), 0))::decimal(10, 4) as items_per_order,
    (sum(freight_total)::double / nullif(sum(order_revenue), 0))::decimal(10, 4) as freight_share_of_revenue
from valid_orders
group by purchase_month
order by purchase_month

