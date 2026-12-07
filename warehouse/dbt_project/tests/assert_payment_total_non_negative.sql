-- Payment total on an order must never be negative.
select
    order_id,
    payment_total
from {{ ref('fct_orders') }}
where payment_total < 0

