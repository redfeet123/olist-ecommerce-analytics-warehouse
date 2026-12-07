-- Question 6b: Freight cost as a share of item price by customer state
select
    c.customer_state,
    count(*) as items_sold,
    round(sum(i.item_price), 2) as total_item_price,
    round(sum(i.freight_value), 2) as total_freight,
    round(sum(i.freight_value) * 100.0 / nullif(sum(i.item_price), 0), 2) as freight_pct_of_price,
    round(avg(i.freight_value), 2) as avg_freight
from main_marts.fct_order_items i
inner join main_marts.dim_customer c
    on i.customer_unique_id = c.customer_unique_id
where i.order_status not in ('canceled', 'unavailable')
group by c.customer_state
order by freight_pct_of_price desc;

