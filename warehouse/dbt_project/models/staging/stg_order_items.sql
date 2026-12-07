select
    trim(cast(order_id as varchar)) as order_id,
    cast(order_item_id as integer) as order_item_id,
    trim(cast(product_id as varchar)) as product_id,
    trim(cast(seller_id as varchar)) as seller_id,
    cast(shipping_limit_date as timestamp) as shipping_limit_at,
    cast(price as decimal(12, 2)) as item_price,
    cast(freight_value as decimal(12, 2)) as freight_value
from {{ source('raw', 'olist_order_items_dataset') }}

