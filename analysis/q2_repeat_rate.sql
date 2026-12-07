-- Question 2a: Overall repeat purchase rate at customer_unique_id grain
with customer_orders as (
    select
        customer_unique_id,
        count(distinct order_id) as order_count
    from main_marts.fct_orders
    where order_status not in ('canceled', 'unavailable')
    group by customer_unique_id
)
select
    count(*) as total_customers,
    count(*) filter (where order_count > 1) as repeat_customers,
    count(*) filter (where order_count = 1) as one_time_customers,
    round(count(*) filter (where order_count > 1) * 100.0 / count(*), 2) as repeat_purchase_rate_pct,
    max(order_count) as max_orders_by_single_customer
from customer_orders;

