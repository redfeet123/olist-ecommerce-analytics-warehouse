-- Question 1b: Top 10 product categories by gross revenue
select
    product_category_name_english,
    revenue,
    orders,
    items_sold,
    avg_review_score,
    avg_price,
    round(revenue * 100.0 / sum(revenue) over (), 2) as revenue_share_pct
from main_marts.mart_category_performance
order by revenue desc
limit 10;

