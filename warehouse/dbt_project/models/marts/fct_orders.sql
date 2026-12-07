-- Grain: order_id (one row per order).

with orders as (
    select
        order_id,
        customer_id,
        order_status,
        cast(order_purchased_at as date) as order_purchase_date,
        order_purchased_at,
        order_approved_at,
        order_delivered_carrier_at,
        order_delivered_customer_at,
        order_estimated_delivery_at
    from {{ ref('stg_orders') }}
),

customers as (
    select
        customer_id,
        customer_unique_id
    from {{ ref('stg_customers') }}
),

payments_by_order as (
    select
        order_id,
        sum(payment_value)::decimal(12, 2) as payment_total,
        count(*)::integer as payment_count
    from {{ ref('stg_order_payments') }}
    group by order_id
),

items_by_order as (
    select
        order_id,
        count(*)::integer as item_count,
        sum(item_price)::decimal(12, 2) as item_total,
        sum(freight_value)::decimal(12, 2) as freight_total
    from {{ ref('stg_order_items') }}
    group by order_id
),

reviews_ranked as (
    select
        order_id,
        review_id,
        review_score,
        review_created_at,
        review_answered_at,
        row_number() over (
            partition by order_id
            order by review_answered_at desc nulls last, review_created_at desc nulls last, review_id desc
        ) as rn
    from {{ ref('stg_order_reviews') }}
),

latest_review_by_order as (
    select
        order_id,
        review_id,
        review_score
    from reviews_ranked
    where rn = 1
)

select
    o.order_id,
    c.customer_unique_id,
    o.customer_id,
    o.order_status,
    o.order_purchase_date,
    o.order_purchased_at,
    o.order_approved_at,
    o.order_delivered_carrier_at,
    o.order_delivered_customer_at,
    o.order_estimated_delivery_at,
    coalesce(i.item_count, 0) as item_count,
    coalesce(i.item_total, 0.00)::decimal(12, 2) as item_total,
    coalesce(i.freight_total, 0.00)::decimal(12, 2) as freight_total,
    coalesce(p.payment_total, 0.00)::decimal(12, 2) as payment_total,
    coalesce(p.payment_count, 0) as payment_count,
    r.review_score
from orders o
inner join customers c
    on o.customer_id = c.customer_id
left join payments_by_order p
    on o.order_id = p.order_id
left join items_by_order i
    on o.order_id = i.order_id
left join latest_review_by_order r
    on o.order_id = r.order_id

