-- Question 4: Seller revenue concentration (top 10% vs bottom 90%) and review/late-rate comparison
with active_sellers as (
    select
        seller_id,
        seller_state,
        revenue,
        orders,
        avg_review_score,
        late_delivery_rate,
        revenue_share,
        ntile(10) over (order by revenue desc) as revenue_decile
    from main_marts.mart_seller_performance
    where orders > 0
)
select
    case when revenue_decile = 1 then 'Top 10% sellers by revenue' else 'Bottom 90% sellers by revenue' end as seller_tier,
    count(*) as seller_count,
    sum(orders) as total_orders,
    round(sum(revenue), 2) as total_revenue,
    round(sum(revenue_share) * 100.0, 2) as revenue_share_pct,
    round(avg(avg_review_score), 2) as mean_seller_review_score,
    round(avg(late_delivery_rate) * 100.0, 2) as mean_seller_late_rate_pct
from active_sellers
group by 1
order by revenue_share_pct desc;

