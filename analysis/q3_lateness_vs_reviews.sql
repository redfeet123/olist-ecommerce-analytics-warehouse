-- Question 3a: Average review score by delivery lateness bucket
with delivered_reviews as (
    select
        order_id,
        review_score,
        date_diff('second', order_estimated_delivery_at, order_delivered_customer_at) / 86400.0 as days_late
    from main_marts.fct_orders
    where order_status = 'delivered'
      and order_delivered_customer_at is not null
      and review_score is not null
),
bucketed as (
    select
        case
            when days_late <= 0 then 'On time / early'
            when days_late <= 3 then '1 to 3 days late'
            when days_late <= 7 then '4 to 7 days late'
            else 'Over 7 days late'
        end as lateness_bucket,
        case
            when days_late <= 0 then 1
            when days_late <= 3 then 2
            when days_late <= 7 then 3
            else 4
        end as sort_order,
        review_score
    from delivered_reviews
)
select
    lateness_bucket,
    count(*) as reviewed_orders,
    round(count(*) * 100.0 / sum(count(*)) over (), 2) as share_of_reviewed_orders_pct,
    round(avg(review_score), 2) as avg_review_score,
    round(count(*) filter (where review_score = 1) * 100.0 / count(*), 2) as one_star_share_pct,
    round(count(*) filter (where review_score = 5) * 100.0 / count(*), 2) as five_star_share_pct
from bucketed
group by lateness_bucket, sort_order
order by sort_order;

