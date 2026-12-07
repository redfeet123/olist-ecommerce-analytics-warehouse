{{ config(severity='warn') }}

-- Delivered orders should have at least one item and positive payment total.
select
    order_id,
    order_status,
    item_count,
    payment_total
from {{ ref('fct_orders') }}
where order_status = 'delivered'
  and (item_count = 0 or payment_total <= 0)
