-- Grain: (purchase_month, customer_state, seller_state).
-- Exclusions: includes only order_status = 'delivered' with non-null order_delivered_customer_at.

with delivered_orders as (
    select
        o.order_id,
        date_trunc('month', o.order_purchase_date)::date as purchase_month,
        c.customer_state,
        date_diff('second', o.order_purchased_at, o.order_delivered_customer_at) / 86400.0 as delivery_days,
        case
            when o.order_delivered_customer_at > o.order_estimated_delivery_at then 1
            else 0
        end as is_late
    from {{ ref('fct_orders') }} o
    inner join {{ ref('dim_customer') }} c
        on o.customer_unique_id = c.customer_unique_id
    where o.order_status = 'delivered'
      and o.order_delivered_customer_at is not null
),

order_seller_states as (
    select distinct
        i.order_id,
        s.seller_state
    from {{ ref('fct_order_items') }} i
    inner join {{ ref('dim_seller') }} s
        on i.seller_id = s.seller_id
)

select
    strftime(d.purchase_month, '%Y-%m-%d') || '|' || d.customer_state || '|' || oss.seller_state as delivery_perf_key,
    d.purchase_month,
    d.customer_state,
    oss.seller_state,
    count(distinct d.order_id) as delivered_orders,
    sum(d.is_late) as late_orders,
    avg(d.delivery_days)::decimal(10, 2) as avg_delivery_days,
    avg(d.is_late::double)::decimal(10, 4) as late_delivery_rate
from delivered_orders d
inner join order_seller_states oss
    on d.order_id = oss.order_id
group by
    d.purchase_month,
    d.customer_state,
    oss.seller_state
order by
    d.purchase_month,
    d.customer_state,
    oss.seller_state

