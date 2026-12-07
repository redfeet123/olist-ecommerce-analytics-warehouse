-- Grain: product_category_name_english.
-- Exclusions: excludes orders with order_status in ('canceled', 'unavailable').

with valid_category_items as (
    select
        p.product_category_name_english,
        i.order_id,
        i.item_price,
        i.total_item_value,
        o.review_score
    from {{ ref('fct_order_items') }} i
    inner join {{ ref('fct_orders') }} o
        on i.order_id = o.order_id
    inner join {{ ref('dim_product') }} p
        on i.product_id = p.product_id
    where o.order_status not in ('canceled', 'unavailable')
),

category_order_reviews as (
    select
        product_category_name_english,
        order_id,
        max(review_score) as review_score
    from valid_category_items
    group by product_category_name_english, order_id
),

category_review_agg as (
    select
        product_category_name_english,
        avg(review_score::double)::decimal(10, 2) as avg_review_score
    from category_order_reviews
    group by product_category_name_english
),

category_sales_agg as (
    select
        product_category_name_english,
        sum(total_item_value)::decimal(14, 2) as revenue,
        count(distinct order_id) as orders,
        count(*) as items_sold,
        avg(item_price)::decimal(12, 2) as avg_price
    from valid_category_items
    group by product_category_name_english
)

select
    cs.product_category_name_english,
    cs.revenue,
    cs.orders,
    cs.items_sold,
    cr.avg_review_score,
    cs.avg_price
from category_sales_agg cs
left join category_review_agg cr
    on cs.product_category_name_english = cr.product_category_name_english
order by cs.revenue desc

