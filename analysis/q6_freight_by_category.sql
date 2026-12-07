-- Question 6a: Freight cost as a share of item price by product category (min 100 items)
select
    p.product_category_name_english,
    count(*) as items_sold,
    round(sum(i.item_price), 2) as total_item_price,
    round(sum(i.freight_value), 2) as total_freight,
    round(sum(i.freight_value) * 100.0 / nullif(sum(i.item_price), 0), 2) as freight_pct_of_price,
    round(avg(i.item_price), 2) as avg_item_price,
    round(avg(i.freight_value), 2) as avg_freight
from main_marts.fct_order_items i
inner join main_marts.dim_product p
    on i.product_id = p.product_id
where i.order_status not in ('canceled', 'unavailable')
group by p.product_category_name_english
having count(*) >= 100
order by freight_pct_of_price desc;

