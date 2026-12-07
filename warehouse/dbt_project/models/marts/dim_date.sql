-- Grain: date_day (one row per calendar day spanning all order dates).

with bounds as (
    select
        min(cast(order_purchased_at as date)) as min_date,
        max(
            greatest(
                cast(order_purchased_at as date),
                cast(order_estimated_delivery_at as date),
                cast(coalesce(order_delivered_customer_at, order_purchased_at) as date)
            )
        ) as max_date
    from {{ ref('stg_orders') }}
),

date_spine as (
    select
        cast(d.generate_series as date) as date_day
    from bounds,
        generate_series(bounds.min_date, bounds.max_date, interval 1 day) as d
)

select
    date_day,
    extract(year from date_day)::integer as year,
    extract(quarter from date_day)::integer as quarter,
    extract(month from date_day)::integer as month,
    strftime(date_day, '%B') as month_name,
    extract(week from date_day)::integer as week,
    extract(isodow from date_day)::integer as weekday_iso,
    strftime(date_day, '%A') as weekday,
    extract(isodow from date_day) in (6, 7) as is_weekend
from date_spine
order by date_day

