-- Grain: (order_id, order_item_id) — one row per order line item.

with order_items as (
    select
        order_id,
        order_item_id,
        product_id,
        seller_id,
        shipping_limit_at,
        item_price,
        freight_value
    from {{ ref('stg_order_items') }}
),

orders as (
    select
        order_id,
        customer_id,
        order_status,
        cast(order_purchased_at as date) as order_purchase_date,
        order_purchased_at
    from {{ ref('stg_orders') }}
),

customers as (
    select
        customer_id,
        customer_unique_id
    from {{ ref('stg_customers') }}
)

select
    oi.order_id || '-' || cast(oi.order_item_id as varchar) as order_item_key,
    oi.order_id,
    oi.order_item_id,
    oi.product_id,
    oi.seller_id,
    c.customer_unique_id,
    o.order_purchase_date,
    o.order_status,
    o.order_purchased_at,
    oi.shipping_limit_at,
    oi.item_price,
    oi.freight_value,
    (oi.item_price + oi.freight_value)::decimal(12, 2) as total_item_value
from order_items oi
inner join orders o
    on oi.order_id = o.order_id
inner join customers c
    on o.customer_id = c.customer_id

