-- Question 1a: Monthly orders, revenue, AOV, and edge-month coverage (mart_monthly_kpis + fct_orders)
with monthly_bounds as (
    select
        date_trunc('month', order_purchase_date)::date as purchase_month,
        min(order_purchase_date) as min_purchase_date,
        max(order_purchase_date) as max_purchase_date,
        count(distinct order_purchase_date) as active_days
    from main_marts.fct_orders
    where order_status not in ('canceled', 'unavailable')
    group by 1
)
select
    k.purchase_month,
    k.orders,
    k.revenue,
    k.average_order_value,
    k.items_per_order,
    k.freight_share_of_revenue,
    b.min_purchase_date,
    b.max_purchase_date,
    b.active_days
from main_marts.mart_monthly_kpis k
inner join monthly_bounds b
    on k.purchase_month = b.purchase_month
order by k.purchase_month;

