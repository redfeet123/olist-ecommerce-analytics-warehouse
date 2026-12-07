# Business Analysis Findings

## Summary
1. **Repeat purchase is the primary growth bottleneck:** Only `2,888` of `94,990` valid customers (`3.04%`) placed more than one order, and `94.34%` of gross revenue (`14,845,268.53` BRL) comes from one-time buyers (`High-Value Recent`, `Recent Standard`, and `At-Risk / Dormant` segments).
2. **Delivery lateness strongly aligns with 1-star reviews:** Average review scores drop from `4.29` (`6.59%` 1-star) on on-time deliveries to `2.32` (`53.02%` 1-star) at `4–7` days late and `1.73` (`68.79%` 1-star) beyond `7` days late, with Northeastern states (`AL` `23.87%`, `MA` `19.53%`) and `RJ` (`13.41%`) experiencing the highest late rates.
3. **Marketplace revenue is highly concentrated among top sellers:** The top `10%` of active sellers (`306` of `3,053`) generate `66.68%` of total gross revenue (`10,492,372.82` BRL), while among sellers with `>=20` orders, the bottom quartile by review score (`203` sellers, `2,907,423.81` BRL) averages `12.34%` late deliveries versus `4.92%` for the top quartile.

All figures in this document are produced directly by reproducible SQL queries in `analysis/` reading only `main_marts.*` tables. Charts can be regenerated via `python -m analysis.generate_charts` (outputs in `analysis/charts/`).

---

## 1. Growth, Seasonality, and Top Categories
**Queries:** [q1_monthly_growth.sql](file:///home/tekglide/Documents/end-to-end%20e-commerce%20analytics/analysis/q1_monthly_growth.sql), [q1_top_categories.sql](file:///home/tekglide/Documents/end-to-end%20e-commerce%20analytics/analysis/q1_top_categories.sql)  
**Charts:** `analysis/charts/q1_monthly_growth.html`, `analysis/charts/q1_top_categories.html`

- **Finding:** Across full operating months (January 2017 through August 2018), monthly volume grew from `787` orders (`136,943.46` BRL) in January 2017 to a peak of `7,423` orders (`1,172,191.68` BRL) in November 2017 (consistent with Black Friday), then stabilized between `6,145` and `7,187` orders (`979,486.16`–`1,156,248.89` BRL) from January to August 2018. Revenue is spread across a broad catalog, with the top 5 categories—`health_beauty` (`1,437,665.78` BRL, `9.14%`), `watches_gifts` (`1,298,292.47` BRL, `8.25%`), `bed_bath_table` (`1,240,386.13` BRL, `7.88%`), `sports_leisure` (`1,147,244.63` BRL, `7.29%`), and `computers_accessories` (`1,050,941.58` BRL, `6.68%`)—accounting for `39.24%` of total gross revenue. Edge months in the dataset are partial and should not be interpreted as demand drops: `2016-09` (`2` active days, `2` orders), `2016-10` (`8` active days, `293` orders), `2016-12` (`1` active day, `1` order), `2018-08` (`29` active days ending `2018-08-29`, `6,421` orders), and `2018-09` (`1` active day, `1` order).
- **Sample size:** `98,207` valid orders (`15,735,527.03` BRL gross revenue, excluding `canceled` and `unavailable` orders) across `24` calendar months (`2016-09` to `2018-09`).
- **Limitation:** The dataset ends abruptly in late August / early September 2018, so year-over-year comparison for Q4 (including a second November peak) is not possible.
- **Recommended action:** Plan inventory, seller onboarding, and carrier capacity ahead of Q4 (especially November) using `health_beauty`, `watches_gifts`, and `bed_bath_table` as anchor categories, and exclude partial edge months (`2016-09`–`2016-12` and `2018-09`) from automated month-over-month alerts.

---

## 2. Customer Repeat Purchase Rate and Cohort Retention
**Queries:** [q2_repeat_rate.sql](file:///home/tekglide/Documents/end-to-end%20e-commerce%20analytics/analysis/q2_repeat_rate.sql), [q2_cohort_retention.sql](file:///home/tekglide/Documents/end-to-end%20e-commerce%20analytics/analysis/q2_cohort_retention.sql)  
**Chart:** `analysis/charts/q2_cohort_retention.html`

- **Finding:** Of `94,990` unique customers (`customer_unique_id`) with at least one non-canceled, non-unavailable order, only `2,888` (`3.04%`) placed more than one order, while `92,102` (`96.96%`) purchased once. Across all major 2017–2018 acquisition cohorts (`>500` customers), month-1 retention ranged between `0.22%` and `0.71%`, month-3 retention stayed between `0.09%` and `0.40%`, and month-6 retention stayed between `0.11%` and `0.42%`. Even the largest cohort (`2017-11`, `7,190` customers) saw only `40` customers (`0.56%`) return in month 1, `28` in month 2, `12` (`0.17%`) in month 3, and `8` (`0.11%`) in month 6.
- **Sample size:** `94,990` unique customers (`2,888` repeat buyers; maximum `16` orders by a single customer).
- **Limitation:** Retention is measured only within the observed ~24-month window, so late cohorts (`2018-03` onward) do not have full 6-month follow-up, and customers who created new accounts under a different `customer_unique_id` cannot be linked.
- **Recommended action:** Prioritize post-purchase lifecycle CRM (replenishment reminders and targeted second-order incentives within 30–60 days) for high-frequency categories such as `health_beauty` and `bed_bath_table` rather than treating all buyers as one-off acquisition traffic.

### Selected Cohort Retention Table (Cohorts with >= 1,000 Customers)
| Cohort Month | Cohort Size | Month 0 | Month 1 | Month 2 | Month 3 | Month 6 | M1 % | M3 % | M6 % |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `2017-02-01` | 1,690 | 1,690 | 4 | 5 | 2 | 4 | 0.24% | 0.12% | 0.24% |
| `2017-05-01` | 3,541 | 3,541 | 17 | 17 | 14 | 15 | 0.48% | 0.40% | 0.42% |
| `2017-08-01` | 4,130 | 4,130 | 28 | 14 | 11 | 12 | 0.68% | 0.27% | 0.29% |
| `2017-11-01` | 7,190 | 7,190 | 40 | 28 | 12 | 8 | 0.56% | 0.17% | 0.11% |
| `2018-01-01` | 6,951 | 6,951 | 23 | 25 | 20 | 12 | 0.33% | 0.29% | 0.17% |
| `2018-02-01` | 6,357 | 6,357 | 23 | 25 | 19 | 13 | 0.36% | 0.30% | 0.20% |

---

## 3. Delivery Lateness and Customer Satisfaction
**Queries:** [q3_lateness_vs_reviews.sql](file:///home/tekglide/Documents/end-to-end%20e-commerce%20analytics/analysis/q3_lateness_vs_reviews.sql), [q3_state_late_rates.sql](file:///home/tekglide/Documents/end-to-end%20e-commerce%20analytics/analysis/q3_state_late_rates.sql)  
**Charts:** `analysis/charts/q3_lateness_vs_reviews.html`, `analysis/charts/q3_state_late_rates.html`

- **Finding:** On-time or early deliveries (`88,163` orders, `92.01%` of reviewed deliveries) were associated with an average review score of `4.29` (`62.44%` 5-star, `6.59%` 1-star), whereas orders delivered `1 to 3 days late` (`2,636` orders) averaged `3.77`, `4 to 7 days late` (`1,773` orders) averaged `2.32` (`53.02%` 1-star), and `Over 7 days late` (`3,252` orders) averaged `1.73` (`68.79%` 1-star). Across customer states, late delivery rates were highest in Northeastern states—`AL` (`23.87%`, `95/398`), `MA` (`19.53%`, `142/727`), `PI` (`15.97%`, `76/476`), `CE` (`15.26%`, `196/1,284`), and `SE` (`15.13%`, `51/337`)—as well as `BA` (`14.00%`, `457/3,265`) and `RJ` (`13.41%`, `1,665/12,416`), compared with `SP` (`5.86%`, `2,387/40,717`) and `PR` (`4.97%`, `246/4,947`).
- **Sample size:** `95,824` delivered orders with both a delivery timestamp and a review score for the lateness analysis; `96,986` order-seller-state delivery records (`96,470` distinct delivered orders with non-null delivery timestamp) for the state breakdown.
- **Limitation:** This is an observational correlation (other factors such as product quality, seller communication, or partial-order issues also affect review scores), and `8` delivered orders missing `order_delivered_customer_at` plus `768` orders without reviews are excluded.
- **Recommended action:** Audit carrier SLAs and estimated-delivery buffers on routes into high-volume, high-late-rate states (`RJ` with `1,665` late orders and `BA` with `457` late orders) as well as Northeast corridors (`AL`, `MA`, `PI`, `CE`, `SE`), and trigger proactive delay notifications before deliveries cross the 3-day late threshold.

### Delivery Lateness vs. Review Score Breakdown
| Lateness Bucket | Reviewed Orders | Share (%) | Avg Review Score | 1-Star Share (%) | 5-Star Share (%) |
| --- | ---: | ---: | ---: | ---: | ---: |
| On time / early | 88,163 | 92.01% | 4.29 | 6.59% | 62.44% |
| 1 to 3 days late | 2,636 | 2.75% | 3.77 | 13.77% | 43.21% |
| 4 to 7 days late | 1,773 | 1.85% | 2.32 | 53.02% | 18.10% |
| Over 7 days late | 3,252 | 3.39% | 1.73 | 68.79% | 7.47% |

---

## 4. Seller Revenue Concentration and Quality Comparison
**Queries:** [q4_seller_concentration.sql](file:///home/tekglide/Documents/end-to-end%20e-commerce%20analytics/analysis/q4_seller_concentration.sql), [q4_seller_top_bottom_quality.sql](file:///home/tekglide/Documents/end-to-end%20e-commerce%20analytics/analysis/q4_seller_top_bottom_quality.sql)  
**Chart:** `analysis/charts/q4_seller_concentration.html`

- **Finding:** Among `3,053` active sellers (those with at least one non-canceled, non-unavailable order), the top `10%` by revenue (`306` sellers) generated `10,492,372.82` BRL (`66.68%` of marketplace revenue across `61,742` seller-orders), while the bottom `90%` (`2,747` sellers) generated `5,243,154.21` BRL (`33.32%`), with virtually identical unweighted mean review scores (`4.07` vs. `4.05`) and mean late rates (`8.49%` vs. `8.41%`). When comparing quality quartiles among the `814` sellers with `>= 20` orders, the top `25%` by review score (`204` sellers) averaged a `4.50` review score and `4.92%` late delivery rate, whereas the bottom `25%` (`203` sellers, handling `20,332` orders and `2,907,423.81` BRL) averaged a `3.70` review score and `12.34%` late delivery rate.
- **Sample size:** `3,053` active sellers (`42` sellers in `dim_seller` had only canceled/unavailable orders); `814` sellers with `>= 20` valid orders for the quality quartile comparison.
- **Limitation:** Unweighted seller means treat a `20`-order seller and a `1,000`-order seller equally, and late delivery rates reflect both seller dispatch speed and carrier transit times on the routes they serve.
- **Recommended action:** Focus seller operations coaching and SLA enforcement on the `203` bottom-quartile high-volume sellers (`12.34%` average late rate, `20,332` orders), where reducing late dispatches aligns with higher review performance.

---

## 5. RFM Customer Segmentation
**Query:** [q5_rfm_segmentation.sql](file:///home/tekglide/Documents/end-to-end%20e-commerce%20analytics/analysis/q5_rfm_segmentation.sql)  
**Chart:** `analysis/charts/q5_rfm_segments.html`

- **Finding:** Using `2018-09-04` (one day after the last valid order on `2018-09-03`) as the reference date, `96.96%` of customers (`92,102` of `94,990`) have a frequency of `1`, so `NTILE(5)` on frequency would assign arbitrary scores across identical single-order buyers; instead, Frequency was scored on discrete order-count tiers (`1 -> 1`, `2 -> 3`, `3 -> 4`, `>=4 -> 5`) while Recency and Monetary used quintiles (`1–5`). Repeat buyers (`Champions` + `Loyal Repeat Buyers`) account for only `3.04%` of customers (`2,888`) and `5.66%` of revenue (`890,258.50` BRL), whereas `High-Value Recent One-Timers` (`14,646` customers, `15.42%`) contribute `28.23%` of revenue (`4,441,884.91` BRL) and `At-Risk / Dormant One-Timers` (`36,966` customers, `38.92%`) represent `38.10%` of historical revenue (`5,995,594.89` BRL).
- **Sample size:** `94,990` unique customers (`15,735,527.03` BRL total gross revenue, excluding `canceled` and `unavailable` orders).
- **Limitation:** Because `96.96%` of customers appear only once in the observation window, Recency and Monetary drive nearly all separation within the one-time buyer base, and late-period buyers have had less time to make a second purchase.
- **Recommended action:** Target the `14,646` `High-Value Recent One-Timers` (average `97.7` days since purchase, `303.28` BRL spend) with second-order conversion campaigns before they age into the `At-Risk / Dormant` tier.

### RFM Segment Breakdown
| Segment | Customers | Customer Share (%) | Revenue (BRL) | Revenue Share (%) | Avg Recency (Days) | Avg Frequency | Avg Monetary (BRL) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `At-Risk / Dormant One-Timers` | 36,966 | 38.92% | 5,995,594.89 | 38.10% | 401.7 | 1.00 | 162.19 |
| `High-Value Recent One-Timers` | 14,646 | 15.42% | 4,441,884.91 | 28.23% | 97.7 | 1.00 | 303.28 |
| `Recent Standard One-Timers` | 40,490 | 42.63% | 4,407,788.73 | 28.01% | 154.9 | 1.00 | 108.86 |
| `Loyal Repeat Buyers` | 1,879 | 1.98% | 514,410.48 | 3.27% | 298.8 | 2.07 | 273.77 |
| `Champions (Repeat, Recent, High-Spend)` | 1,009 | 1.06% | 375,848.02 | 2.39% | 94.4 | 2.19 | 372.50 |

---

## 6. Freight Cost Share and Order Cancellations
**Queries:** [q6_freight_by_category.sql](file:///home/tekglide/Documents/end-to-end%20e-commerce%20analytics/analysis/q6_freight_by_category.sql), [q6_freight_by_state.sql](file:///home/tekglide/Documents/end-to-end%20e-commerce%20analytics/analysis/q6_freight_by_state.sql), [q6_freight_vs_cancellation.sql](file:///home/tekglide/Documents/end-to-end%20e-commerce%20analytics/analysis/q6_freight_vs_cancellation.sql)  
**Chart:** `analysis/charts/q6_freight_cancellation.html`

- **Finding:** Among categories with at least `100` items sold, freight as a share of item price is highest in low-ticket or bulky categories—`christmas_supplies` (`36.66%`), `signaling_and_security` (`30.26%`), `food_drink` (`29.69%`), and `electronics` (`29.50%`)—and lowest in high-ticket categories such as `computers` (`4.41%`, avg price `1,098.34` BRL), `fixed_telephony` (`7.94%`), and `watches_gifts` (`8.35%`). Geographically, Northern and Northeastern states face freight-to-price ratios roughly double São Paulo (`SP`, `13.83%`), led by `RR` (`28.55%`), `MA` (`26.37%`), `RO` (`24.77%`), `AM` (`24.51%`), and `PI` (`24.35%`). Across `98,666` orders with items, higher freight share is not associated with higher post-order cancellation rates: orders with freight `Under 10%` of item price had a `0.79%` cancellation rate (`124/15,688`), compared with `0.45%` (`10%–20%`), `0.39%` (`20%–35%` and `35%–50%`), and `0.36%` (`50% and above`, `56/15,613`).
- **Sample size:** `112,101` valid order items for category and state freight shares; `98,666` orders with items (`461` canceled orders) for the cancellation comparison.
- **Limitation:** This analysis only observes orders after checkout; customers who abandoned their carts before placing an order due to high shipping quotes are not captured in the dataset (and `775` orders without items—primarily `canceled` or `unavailable` before item allocation—cannot be assigned a freight share).
- **Recommended action:** Test regional fulfillment hubs or free-shipping thresholds on multi-item baskets for high-freight categories (`electronics`, `furniture_decor`) and Northern/Northeastern states (`MA`, `PE`, `CE`, `PA`), and instrument pre-checkout cart-abandonment tracking to measure shipping-cost drop-off before order creation.
