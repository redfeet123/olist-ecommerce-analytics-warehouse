-- Delivered orders must not have a delivery timestamp earlier than purchase timestamp.
select
    order_id,
    order_purchased_at,
    order_delivered_customer_at
from {{ ref('fct_orders') }}
where order_status = 'delivered'
  and order_delivered_customer_at is not null
  and order_delivered_customer_at < order_purchased_at

