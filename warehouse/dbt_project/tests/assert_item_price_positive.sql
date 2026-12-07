-- Item price must be strictly positive.
select
    order_item_key,
    order_id,
    order_item_id,
    item_price
from {{ ref('fct_order_items') }}
where item_price <= 0

