-- Question 5: RFM customer segmentation (reference date = max order_purchase_date + 1 day)
-- Note: 96.96% of customers have frequency = 1, so Frequency is scored on discrete order-count tiers
-- (1 -> 1, 2 -> 3, 3 -> 4, >=4 -> 5) rather than arbitrary NTILE(5) tie-breaking.
with ref_date as (
    select max(order_purchase_date) + interval 1 day as as_of_date
    from main_marts.fct_orders
    where order_status not in ('canceled', 'unavailable')
),
customer_rfm as (
    select
        o.customer_unique_id,
        date_diff('day', max(o.order_purchase_date), r.as_of_date) as recency_days,
        count(distinct o.order_id) as frequency,
        sum(o.item_total + o.freight_total) as monetary
    from main_marts.fct_orders o
    cross join ref_date r
    where o.order_status not in ('canceled', 'unavailable')
    group by o.customer_unique_id, r.as_of_date
),
scored as (
    select
        customer_unique_id,
        recency_days,
        frequency,
        monetary,
        6 - ntile(5) over (order by recency_days asc) as r_score,
        case
            when frequency >= 4 then 5
            when frequency = 3 then 4
            when frequency = 2 then 3
            else 1
        end as f_score,
        ntile(5) over (order by monetary asc) as m_score
    from customer_rfm
),
segmented as (
    select
        *,
        case
            when f_score >= 3 and r_score >= 4 and m_score >= 4 then 'Champions (Repeat, Recent, High-Spend)'
            when f_score >= 3 then 'Loyal Repeat Buyers'
            when f_score = 1 and r_score >= 4 and m_score >= 4 then 'High-Value Recent One-Timers'
            when f_score = 1 and r_score >= 3 then 'Recent Standard One-Timers'
            else 'At-Risk / Dormant One-Timers'
        end as segment
    from scored
)
select
    segment,
    count(*) as customers,
    round(count(*) * 100.0 / sum(count(*)) over (), 2) as customer_share_pct,
    round(sum(monetary), 2) as total_revenue,
    round(sum(monetary) * 100.0 / sum(sum(monetary)) over (), 2) as revenue_share_pct,
    round(avg(recency_days), 1) as avg_recency_days,
    round(avg(frequency), 2) as avg_frequency,
    round(avg(monetary), 2) as avg_monetary
from segmented
group by segment
order by total_revenue desc;

