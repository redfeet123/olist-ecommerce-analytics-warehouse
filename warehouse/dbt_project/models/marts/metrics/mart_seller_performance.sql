-- Grain: seller_id.
-- Exclusions: revenue/orders/reviews exclude ('canceled', 'unavailable');
-- late_delivery_rate includes only 'delivered' orders with non-null delivery timestamp.

with valid_seller_items as (
    select
        i.seller_id,
        i.order_id,
        i.total_item_value,
        o.order_status,
        o.order_delivered_customer_at,
        o.order_estimated_delivery_at,
        o.review_score
    from {{ ref('fct_order_items') }} i
    inner join {{ ref('fct_orders') }} o
        on i.order_id = o.order_id
    where o.order_status not in ('canceled', 'unavailable')
),

seller_order_grain as (
    select
        seller_id,
        order_id,
        sum(total_item_value) as order_seller_revenue,
        max(review_score) as review_score,
        max(case
            when order_status = 'delivered' and order_delivered_customer_at is not null
            then case when order_delivered_customer_at > order_estimated_delivery_at then 1 else 0 end
            else null
        end) as is_late_delivered
    from valid_seller_items
    group by seller_id, order_id
),

seller_agg as (
    select
        seller_id,
        sum(order_seller_revenue)::decimal(14, 2) as revenue,
        count(distinct order_id) as orders,
        avg(review_score::double)::decimal(10, 2) as avg_review_score,
        avg(is_late_delivered::double)::decimal(10, 4) as late_delivery_rate
    from seller_order_grain
    group by seller_id
)

select
    s.seller_id,
    s.seller_city,
    s.seller_state,
    coalesce(a.revenue, 0.00)::decimal(14, 2) as revenue,
    coalesce(a.orders, 0) as orders,
    a.avg_review_score,
    a.late_delivery_rate,
    (coalesce(a.revenue, 0.00)::double / nullif(sum(coalesce(a.revenue, 0.00)) over (), 0))::decimal(10, 6) as revenue_share
from {{ ref('dim_seller') }} s
left join seller_agg a
    on s.seller_id = a.seller_id
order by revenue desc

