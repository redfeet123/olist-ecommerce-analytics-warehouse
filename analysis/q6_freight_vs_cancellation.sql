-- Question 6c: Relationship between freight share of item price and order cancellation
with order_freight as (
    select
        order_id,
        order_status,
        item_total,
        freight_total,
        freight_total * 100.0 / nullif(item_total, 0) as freight_pct_of_price
    from main_marts.fct_orders
    where item_count > 0
      and item_total > 0
),
bucketed as (
    select
        case
            when freight_pct_of_price < 10 then 'Under 10%'
            when freight_pct_of_price < 20 then '10% to 20%'
            when freight_pct_of_price < 35 then '20% to 35%'
            when freight_pct_of_price < 50 then '35% to 50%'
            else '50% and above'
        end as freight_share_bucket,
        case
            when freight_pct_of_price < 10 then 1
            when freight_pct_of_price < 20 then 2
            when freight_pct_of_price < 35 then 3
            when freight_pct_of_price < 50 then 4
            else 5
        end as sort_order,
        order_status
    from order_freight
)
select
    freight_share_bucket,
    count(*) as total_orders,
    count(*) filter (where order_status = 'canceled') as canceled_orders,
    round(count(*) filter (where order_status = 'canceled') * 100.0 / count(*), 2) as cancellation_rate_pct
from bucketed
group by freight_share_bucket, sort_order
order by sort_order;

