-- Order approval timestamp should not precede order purchase timestamp.
select
    order_id,
    order_purchased_at,
    order_approved_at
from {{ ref('fct_orders') }}
where order_approved_at is not null
  and order_approved_at < order_purchased_at

