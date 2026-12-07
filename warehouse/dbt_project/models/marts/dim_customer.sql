-- Grain: customer_unique_id (one row per unique customer).
-- Key choice: raw/staging has both customer_id (99,441 distinct, generated per order)
-- and customer_unique_id (96,096 distinct, identifying the actual person/account).
-- We use customer_unique_id as the dimension key so repeat buyers are not split
-- across multiple customer rows; location attributes are taken from each
-- customer's most recent order.

with customers as (
    select
        customer_id,
        customer_unique_id,
        customer_zip_code_prefix,
        customer_city,
        customer_state
    from {{ ref('stg_customers') }}
),

orders as (
    select
        order_id,
        customer_id,
        order_purchased_at
    from {{ ref('stg_orders') }}
),

geo_by_zip as (
    select
        geolocation_zip_code_prefix as zip_code_prefix,
        avg(geolocation_lat) as latitude,
        avg(geolocation_lng) as longitude
    from {{ ref('stg_geolocation') }}
    group by geolocation_zip_code_prefix
),

ranked_customer_orders as (
    select
        c.customer_unique_id,
        c.customer_zip_code_prefix,
        c.customer_city,
        c.customer_state,
        o.order_purchased_at,
        row_number() over (
            partition by c.customer_unique_id
            order by o.order_purchased_at desc nulls last, c.customer_id desc
        ) as rn
    from customers c
    left join orders o
        on c.customer_id = o.customer_id
),

latest_customer as (
    select
        customer_unique_id,
        customer_zip_code_prefix,
        customer_city,
        customer_state
    from ranked_customer_orders
    where rn = 1
)

select
    lc.customer_unique_id,
    lc.customer_zip_code_prefix,
    lc.customer_city,
    lc.customer_state,
    g.latitude as customer_lat,
    g.longitude as customer_lng
from latest_customer lc
left join geo_by_zip g
    on lc.customer_zip_code_prefix = g.zip_code_prefix

