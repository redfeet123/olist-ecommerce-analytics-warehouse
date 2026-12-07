-- Question 3b: Late delivery rate and average delivery days by customer state
select
    customer_state,
    sum(delivered_orders) as delivered_orders,
    cast(sum(late_orders) as integer) as late_orders,
    round(sum(late_orders) * 100.0 / sum(delivered_orders), 2) as late_delivery_rate_pct,
    round(sum(avg_delivery_days * delivered_orders) / sum(delivered_orders), 2) as weighted_avg_delivery_days
from main_marts.mart_delivery_performance
group by customer_state
order by late_delivery_rate_pct desc;

