-- Grain: seller_id (one row per seller).

with sellers as (
    select
        seller_id,
        seller_zip_code_prefix,
        seller_city,
        seller_state
    from {{ ref('stg_sellers') }}
),

geo_by_zip as (
    select
        geolocation_zip_code_prefix as zip_code_prefix,
        avg(geolocation_lat) as latitude,
        avg(geolocation_lng) as longitude
    from {{ ref('stg_geolocation') }}
    group by geolocation_zip_code_prefix
)

select
    s.seller_id,
    s.seller_zip_code_prefix,
    s.seller_city,
    s.seller_state,
    g.latitude as seller_lat,
    g.longitude as seller_lng
from sellers s
left join geo_by_zip g
    on s.seller_zip_code_prefix = g.zip_code_prefix

