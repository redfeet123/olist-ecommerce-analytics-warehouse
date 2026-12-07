-- Question 2b: Monthly customer cohort retention table
select
    cohort_month,
    cohort_size,
    month_0_customers,
    month_1_customers,
    month_2_customers,
    month_3_customers,
    month_6_customers,
    round(month_1_retention_rate * 100.0, 2) as month_1_retention_pct,
    round(month_3_retention_rate * 100.0, 2) as month_3_retention_pct,
    round(month_6_retention_rate * 100.0, 2) as month_6_retention_pct
from main_marts.mart_customer_retention
order by cohort_month;

