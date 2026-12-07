-- Question 4b: Top vs bottom sellers by review score (min 20 orders)
with qualified_sellers as (
    select
        seller_id,
        seller_state,
        revenue,
        orders,
        avg_review_score,
        late_delivery_rate,
        ntile(4) over (order by avg_review_score desc) as review_quartile
    from main_marts.mart_seller_performance
    where orders >= 20
      and avg_review_score is not null
)
select
    case
        when review_quartile = 1 then 'Top 25% sellers by review score'
        when review_quartile = 4 then 'Bottom 25% sellers by review score'
        else 'Middle 50% sellers by review score'
    end as review_tier,
    count(*) as seller_count,
    sum(orders) as total_orders,
    round(sum(revenue), 2) as total_revenue,
    round(avg(avg_review_score), 2) as mean_review_score,
    round(avg(late_delivery_rate) * 100.0, 2) as mean_late_delivery_rate_pct
from qualified_sellers
group by 1
order by mean_review_score desc;

