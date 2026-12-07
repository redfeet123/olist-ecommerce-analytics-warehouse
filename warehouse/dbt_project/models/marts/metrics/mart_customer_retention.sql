-- Grain: cohort_month (first-purchase calendar month of customer_unique_id).
-- Exclusions: excludes orders with order_status in ('canceled', 'unavailable').

with valid_customer_months as (
    select distinct
        customer_unique_id,
        date_trunc('month', order_purchase_date)::date as order_month
    from {{ ref('fct_orders') }}
    where order_status not in ('canceled', 'unavailable')
),

cohorts as (
    select
        customer_unique_id,
        min(order_month) as cohort_month
    from valid_customer_months
    group by customer_unique_id
),

cohort_activity as (
    select
        c.cohort_month,
        c.customer_unique_id,
        date_diff('month', c.cohort_month, m.order_month) as months_since_first
    from cohorts c
    inner join valid_customer_months m
        on c.customer_unique_id = m.customer_unique_id
)

select
    cohort_month,
    count(distinct case when months_since_first = 0 then customer_unique_id end) as cohort_size,
    count(distinct case when months_since_first = 0 then customer_unique_id end) as month_0_customers,
    count(distinct case when months_since_first = 1 then customer_unique_id end) as month_1_customers,
    count(distinct case when months_since_first = 2 then customer_unique_id end) as month_2_customers,
    count(distinct case when months_since_first = 3 then customer_unique_id end) as month_3_customers,
    count(distinct case when months_since_first = 6 then customer_unique_id end) as month_6_customers,
    (count(distinct case when months_since_first = 1 then customer_unique_id end)::double
        / nullif(count(distinct case when months_since_first = 0 then customer_unique_id end), 0))::decimal(10, 4) as month_1_retention_rate,
    (count(distinct case when months_since_first = 3 then customer_unique_id end)::double
        / nullif(count(distinct case when months_since_first = 0 then customer_unique_id end), 0))::decimal(10, 4) as month_3_retention_rate,
    (count(distinct case when months_since_first = 6 then customer_unique_id end)::double
        / nullif(count(distinct case when months_since_first = 0 then customer_unique_id end), 0))::decimal(10, 4) as month_6_retention_rate
from cohort_activity
group by cohort_month
order by cohort_month

