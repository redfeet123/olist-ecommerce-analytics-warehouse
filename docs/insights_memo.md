# Operations Insights Memo

**To:** Head of E-Commerce Operations  
**Subject:** Key Operational Drivers of Revenue, Delivery Satisfaction, and Customer Retention  
**Scope:** `98,207` valid orders (`15,735,527.03` BRL gross revenue) from September 2016 through early September 2018 (excluding canceled and unavailable orders)

---

## 1. The 3 Most Important Findings

1. **Nearly all revenue comes from one-time buyers.**  
   Out of `94,990` unique customers, only `2,888` (`3.04%`) placed more than one order, while `92,102` (`96.96%`) purchased once ([q2_repeat_rate.sql](file:///home/tekglide/Documents/end-to-end%20e-commerce%20analytics/analysis/q2_repeat_rate.sql)). Across major 2017–2018 monthly cohorts, only `0.22%` to `0.71%` of buyers returned in month 1 and `0.09%` to `0.40%` in month 3 ([q2_cohort_retention.sql](file:///home/tekglide/Documents/end-to-end%20e-commerce%20analytics/analysis/q2_cohort_retention.sql)). Together, one-time buyer groups account for `94.34%` of gross revenue (`14,845,268.53` BRL), including `14,646` recent high-spend one-time buyers (`4,441,884.91` BRL, averaging `303.28` BRL per customer) ([q5_rfm_segmentation.sql](file:///home/tekglide/Documents/end-to-end%20e-commerce%20analytics/analysis/q5_rfm_segmentation.sql)).

2. **Delivery delays beyond 3 days align with sharp drops in review scores.**  
   Among `95,824` delivered orders with reviews, on-time or early deliveries (`88,163` orders, `92.01%`) averaged a `4.29` review score (`6.59%` 1-star reviews). Scores fell to `3.77` (`13.77%` 1-star) when `1 to 3 days late` (`2,636` orders), `2.32` (`53.02%` 1-star) when `4 to 7 days late` (`1,773` orders), and `1.73` (`68.79%` 1-star) when `over 7 days late` (`3,252` orders) ([q3_lateness_vs_reviews.sql](file:///home/tekglide/Documents/end-to-end%20e-commerce%20analytics/analysis/q3_lateness_vs_reviews.sql)). Late delivery rates were highest in Northeastern states—`AL` (`23.87%`), `MA` (`19.53%`), `PI` (`15.97%`), `CE` (`15.26%`), `SE` (`15.13%`), and `BA` (`14.00%`)—and in `RJ` (`13.41%`, `1,665` late orders), compared with `5.86%` in `SP` ([q3_state_late_rates.sql](file:///home/tekglide/Documents/end-to-end%20e-commerce%20analytics/analysis/q3_state_late_rates.sql)).

3. **Two-thirds of marketplace revenue is concentrated in 10% of sellers, while a subset of higher-volume sellers accounts for disproportionate delays.**  
   The top `10%` of active sellers (`306` of `3,053`) generated `66.68%` of gross revenue (`10,492,372.82` BRL across `61,742` seller-orders), compared with `33.32%` (`5,243,154.21` BRL) from the remaining `2,747` sellers ([q4_seller_concentration.sql](file:///home/tekglide/Documents/end-to-end%20e-commerce%20analytics/analysis/q4_seller_concentration.sql)). Among the `814` sellers with at least `20` orders, the bottom `25%` by review score (`203` sellers, `20,332` orders, `2,907,423.81` BRL) averaged a `3.70` review score and `12.34%` late delivery rate, versus `4.50` and `4.92%` for the top `25%` (`204` sellers) ([q4_seller_top_bottom_quality.sql](file:///home/tekglide/Documents/end-to-end%20e-commerce%20analytics/analysis/q4_seller_top_bottom_quality.sql)).

---

## 2. Why They Matter

- **Acquisition dependency raises growth risk:** With `96.96%` of buyers never returning ([q2_repeat_rate.sql](file:///home/tekglide/Documents/end-to-end%20e-commerce%20analytics/analysis/q2_repeat_rate.sql)), revenue depends almost entirely on continuously acquiring new customers. Converting even a small share of the `14,646` recent high-spend one-time buyers ([q5_rfm_segmentation.sql](file:///home/tekglide/Documents/end-to-end%20e-commerce%20analytics/analysis/q5_rfm_segmentation.sql)) would compound revenue without proportional marketing spend.
- **Late deliveries drive negative sentiment in key corridors:** Although `92.01%` of reviewed deliveries arrive on time, the `5.24%` of orders arriving `4+` days late (`5,025` orders) generate majority 1-star feedback ([q3_lateness_vs_reviews.sql](file:///home/tekglide/Documents/end-to-end%20e-commerce%20analytics/analysis/q3_lateness_vs_reviews.sql)), with `RJ` (`1,665` late orders) and `BA` (`457` late orders) representing the largest concentrated trouble spots ([q3_state_late_rates.sql](file:///home/tekglide/Documents/end-to-end%20e-commerce%20analytics/analysis/q3_state_late_rates.sql)).
- **Operational reliability is uneven across high-volume sellers:** Because `203` bottom-quartile sellers handle `20,332` orders and `2,907,423.81` BRL ([q4_seller_top_bottom_quality.sql](file:///home/tekglide/Documents/end-to-end%20e-commerce%20analytics/analysis/q4_seller_top_bottom_quality.sql)), improving dispatch discipline among a relatively small group of sellers can materially reduce late-delivery exposure.

---

## 3. Recommended Actions (Priority Order)

1. **Priority 1 — Fix carrier SLAs and delay alerts on `RJ`, `BA`, and Northeast routes.**  
   Review carrier performance and delivery-date promises into `RJ` (`1,665` late orders), `BA` (`457` late orders), and high-late-rate Northeastern states (`AL` `23.87%`, `MA` `19.53%`, `PI` `15.97%`, `CE` `15.26%`, `SE` `15.13%`) ([q3_state_late_rates.sql](file:///home/tekglide/Documents/end-to-end%20e-commerce%20analytics/analysis/q3_state_late_rates.sql)). Add proactive customer notifications before shipments cross the 3-day late mark, where 1-star review rates jump from `13.77%` to `53.02%` ([q3_lateness_vs_reviews.sql](file:///home/tekglide/Documents/end-to-end%20e-commerce%20analytics/analysis/q3_lateness_vs_reviews.sql)).

2. **Priority 2 — Enforce dispatch SLAs for the bottom 25% of high-volume sellers.**  
   Target operational coaching and carrier-handoff tracking at the `203` sellers (`>= 20` orders) averaging a `12.34%` late rate and `3.70` review score ([q4_seller_top_bottom_quality.sql](file:///home/tekglide/Documents/end-to-end%20e-commerce%20analytics/analysis/q4_seller_top_bottom_quality.sql)). At the same time, protect service continuity with the top `306` sellers who generate `66.68%` of marketplace revenue ([q4_seller_concentration.sql](file:///home/tekglide/Documents/end-to-end%20e-commerce%20analytics/analysis/q4_seller_concentration.sql)).

3. **Priority 3 — Launch a 30-to-60-day second-order campaign for recent high-spend buyers.**  
   Focus retention outreach on the `14,646` recent high-spend one-time buyers (`97.7` average days since purchase, `303.28` BRL average spend) ([q5_rfm_segmentation.sql](file:///home/tekglide/Documents/end-to-end%20e-commerce%20analytics/analysis/q5_rfm_segmentation.sql)), especially in repeat-friendly anchor categories like `health_beauty` (`1,437,665.78` BRL) and `bed_bath_table` (`1,240,386.13` BRL) ([q1_top_categories.sql](file:///home/tekglide/Documents/end-to-end%20e-commerce%20analytics/analysis/q1_top_categories.sql)).

---

## 4. Risks and Limitations

- **Correlation is not causation:** Lower review scores on late deliveries ([q3_lateness_vs_reviews.sql](file:///home/tekglide/Documents/end-to-end%20e-commerce%20analytics/analysis/q3_lateness_vs_reviews.sql)) and higher late rates among low-rated sellers ([q4_seller_top_bottom_quality.sql](file:///home/tekglide/Documents/end-to-end%20e-commerce%20analytics/analysis/q4_seller_top_bottom_quality.sql)) are observational patterns; product quality, packaging, and customer expectations also influence scores.
- **Pre-checkout drop-off is unobserved:** Post-order cancellations are low even when shipping costs are `50%` or more of item price (`0.36%` canceled vs. `0.79%` under `10%`) ([q6_freight_vs_cancellation.sql](file:///home/tekglide/Documents/end-to-end%20e-commerce%20analytics/analysis/q6_freight_vs_cancellation.sql)), but we cannot see how many shoppers abandoned their carts before checkout due to high shipping fees in states like `RR` (`28.55%`) or `MA` (`26.37%`) ([q6_freight_by_state.sql](file:///home/tekglide/Documents/end-to-end%20e-commerce%20analytics/analysis/q6_freight_by_state.sql)).
- **Incomplete end-of-period and follow-up windows:** The dataset ends in late August / early September 2018 (`2018-09` has `1` active day and `1` order) ([q1_monthly_growth.sql](file:///home/tekglide/Documents/end-to-end%20e-commerce%20analytics/analysis/q1_monthly_growth.sql)), preventing a second Q4 comparison and truncating 6-month follow-up for 2018 buyer cohorts ([q2_cohort_retention.sql](file:///home/tekglide/Documents/end-to-end%20e-commerce%20analytics/analysis/q2_cohort_retention.sql)).
- **Account-linking limits:** Customers who checked out under separate account identifiers cannot be linked, which may slightly understate true repeat buying ([q2_repeat_rate.sql](file:///home/tekglide/Documents/end-to-end%20e-commerce%20analytics/analysis/q2_repeat_rate.sql)).

