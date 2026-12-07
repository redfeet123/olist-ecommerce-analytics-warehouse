-- Freight value must never be negative.
select
    order_item_key,
    order_id,
    order_item_id,
    freight_value
from {{ ref('fct_order_items') }}
where freight_value < 0

