{{ config(severity='warn') }}

-- Delivered orders should have a populated customer delivery timestamp.
select
    order_id,
    order_status,
    order_purchased_at,
    order_delivered_customer_at
from {{ ref('fct_orders') }}
where order_status = 'delivered'
  and order_delivered_customer_at is null
