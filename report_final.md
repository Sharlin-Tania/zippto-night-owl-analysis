# Zippto Night Owl — Data Analyst (Gen AI) Submission Report

**Analysis window:** Launch date 28 September 2026; data through 23 November 2026.  
**Timezone:** Asia/Kolkata (IST).  
**Analytical base:** 316,981 cleaned delivered, non-test orders across all 16 weeks; 173,726 delivered orders since launch.

## Executive summary
Night orders account for **16.89%** of delivered post-launch orders and have a strong **85.72%** repeat rate. Night delivery is more often on time than day delivery (**80.31% vs 66.58%**), but night AOV is lower (**₹475.08 vs ₹575.30**) and the fully loaded night contribution is **₹-25.62 per order**, compared with **₹94.88** during the day. Free delivery increased night order frequency by **14.85%**, but lowered variable contribution per assigned user by **₹12.73**. Recommendation: do not continue blanket free delivery; pilot targeted incentives and improve city-level economics.

## 1. Answers to the 12 business questions

| Question | Answer | Query logic |
|---|---|---|
| Q1. Cleaned delivered orders (all 16 weeks) | 316,981 | COUNT(*) after exact duplicate/order_id dedupe, test exclusion, status='DELIVERED'. |
| Q2. Net GMV by city since launch (ranked) | Bengaluru: ₹32,123,771.74; Mumbai: ₹29,164,027.49; Gurugram: ₹17,017,372.66; Hyderabad: ₹16,815,852.52 | GROUP BY city; SUM(gmv + linked_refund_gmv); created_at >= 2026-09-28 IST; ORDER BY net_gmv DESC. |
| Q3. Night order share since launch | 16.89% | 100 * SUM(time_period='Night') / COUNT(*) on cleaned delivered post-launch orders. |
| Q4. AOV: Night vs Day | Night ₹475.08; Day ₹575.30 | GROUP BY time_period; SUM(gmv)/COUNT(order_id). AOV uses original GMV as requested. |
| Q5. On-time %: Night vs Day | Night 80.31%; Day 66.58% | 100 * SUM(delivered_minutes <= promised_minutes) / COUNT(*) by time_period. |
| Q6. Contribution margin per order: Night vs Day | Day: ₹94.88/order (total ₹1,36,99,481.55); Night: ₹-25.62/order (total ₹-7,51,693.05) | Net revenue = 22%*(net_gmv-discount)+delivery_fee; less rider and ₹7 packaging. Night additionally less ₹20,97,600 fixed store cost (16 stores × 57 nights × ₹2,300). Divide each period's final contribution by its delivered orders. |
| Q7. Most negative city night contribution/order | Hyderabad: ₹-56.49 | For each city: (night variable contribution - 4 night stores × 57 nights × ₹2,300)/night orders; sorted ascending. |
| Q8. Night repeat rate | 85.72% | 100 * customers with >=2 night orders / customers with >=1 night order since launch. |
| Q9. Refund rate: Night vs Day | Night 2.72%; Day 1.81% | 100 * ABS(SUM(linked refund_gmv))/SUM(original GMV), grouped by time_period. |
| Q10. Duplicate order rows removed | 3,702 (1,133 exact + 2,569 repeated order IDs) | Count exact raw duplicates; then count remaining duplicate order_id rows; remove both sets. |
| Q11. Raw UTC timestamp rows | 102,224 | COUNT(*) where raw created_at string ends with 'Z'. Convert these from UTC to Asia/Kolkata before night/day classification. |
| Q12. Night orders per assigned user and lift | Free 0.7467; Control 0.6501; Lift 14.85% | For each assigned customer, count night orders since launch; average counts by experiment_group; lift=(free/control)-1. |

## 2. Data quality and cleaning (M1)

| Issue | Before | After / action |
|---|---:|---|
| Raw order rows | 340,249 | 336,547 after duplicate removal |
| Exact duplicate rows | 1,133 | Removed |
| Duplicate order-ID rows after exact dedupe | 2,569 | Removed |
| Total duplicate rows removed | 3,702 | One row per order_id |
| UTC timestamps | 102,224 | Converted UTC → IST before deriving hour |
| Naive timestamps | 238,025 | Localised to IST; supplied notebook shows these are app rows |
| City spellings | 13 raw variants | 4 canonical cities |
| Test orders | 900 | Excluded |
| Cancelled orders | 8,691 | Excluded |
| Refund transactions | 10,005 | Linked to original order IDs; treated as negative GMV |
| Final delivered orders | — | **316,981** |

City aliases were standardised after trimming whitespace and lowercasing: Bombay → Mumbai; BLR/Bangalore → Bengaluru; Gurgaon → Gurugram; Hyd → Hyderabad. The duplicate audit in the supplied notebook found no conflicting transaction details across repeated order IDs. Refund IDs ending in `-R` were linked to the original order ID; all 10,005 refund transactions matched a delivered order. UTC conversion was done before the midnight-to-04:00 IST classification because failing to convert would shift the night window by 5 hours 30 minutes.

## 3. Unit economics (M2)

**Per-order formula**

- Net GMV = original GMV + linked negative refund GMV.
- Net revenue = 22% × (net GMV − discount) + delivery fee.
- Variable contribution = net revenue − rider cost for the order hour − ₹7 packaging.
- Fully loaded night contribution = total night variable contribution − night store costs for every enabled store-night, divided by night orders.

There are **16 night-enabled stores** and **57 calendar night windows** from 28 September through 23 November 2026. Fixed night-store cost = 16 × 57 × ₹2,300 = **₹20,97,600**. This includes store-nights with zero orders. No night orders came from non-night-enabled stores.

| Period | Orders | Variable contribution/order | Fixed store cost | Final contribution | Final contribution/order |
|---|---:|---:|---:|---:|---:|
| Day | 144,383 | ₹94.88 | ₹0 | ₹1,36,99,481.55 | ₹94.88 |
| Night | 29,343 | ₹45.87 | ₹20,97,600 | **₹-7,51,693.05** | **₹-25.62** |

City-level fully loaded night contribution:
- Hyderabad: ₹-56.49 per night order (5,061 orders).
- Gurugram: ₹-55.24 per night order (5,239 orders).
- Mumbai: ₹-13.36 per night order (8,973 orders).
- Bengaluru: ₹-5.61 per night order (10,070 orders).

Hyderabad is the weakest city, followed closely by Gurugram. Bengaluru is closest to break-even but remains negative after fixed store costs.

## 4. Experiment readout (M4)

The assignment file contains **42,000 users**: 21,098 free-delivery and 20,902 control. The supplied notebook's assignment audit found no duplicate customer assignments; pre-launch order activity was balanced (p=0.826) and pre-launch GMV was balanced (p=0.534). These checks support, but do not prove, successful randomisation.

| Metric | Free delivery | Control | Interpretation |
|---|---:|---:|---|
| Night orders per assigned user | 0.7467 | 0.6501 | +14.85% lift; 95% CI for difference [0.0670, 0.1262], p=1.7e-10. |
| Night conversion | 21.528% | 21.175% | Difference 0.353 pp; 95% CI [-0.431, 1.137] pp; p=0.377; not significant. |
| Night AOV (GMV/order) | ₹475.54 | ₹474.54 | Difference ₹0.99; 95% CI [₹-4.19, ₹6.18]; p=0.707; not significant. |
| Variable contribution per assigned user | ₹25.71 | ₹38.44 | Difference ₹-12.73; 95% CI [₹-14.35, ₹-11.12]; p=7.3e-54. |

The contribution experiment metric excludes fixed store cost because it is a shared operating cost and cannot be causally assigned to one user's treatment group. It includes order-level rider, packaging, discount, delivery-fee and linked-refund effects. AOV is conditional on placing a night order, so it is descriptive rather than a clean intention-to-treat outcome.

**Novelty / weekly trend — free-delivery order lift per assigned user**
- Week 1: 36.57% lift.
- Week 2: 27.19% lift.
- Week 3: 12.05% lift.
- Week 4: 14.42% lift.
- Week 5: 10.19% lift.
- Week 6: 12.51% lift.
- Week 7: 7.47% lift.
- Week 8: -0.03% lift.

The lift declined to approximately zero by Week 8. This is consistent with a novelty or early-adoption effect fading over time; it is not proof of a specific behavioural mechanism.

## 5. CFO memo (M6) — decision

**Decision: Do not continue blanket free delivery for midnight-to-4 AM orders. Run a targeted, city-specific pilot only after improving unit economics.**

**Evidence**
1. Night operations lose **₹7,51,693.05 in total**, or **₹25.62 per order** after fixed store costs. Day operations contribute **₹1,36,99,481.55 in total**, or **₹94.88 per order**. Fixed night-store costs are **₹20,97,600** over 57 nights.
2. Free delivery raises night order frequency by **14.85%**, but the conversion difference is not statistically significant (p=0.377) and variable contribution per assigned user falls by **₹12.73** (95% CI excludes zero).
3. The free-delivery order lift falls from **36.57% in Week 1** to **-0.03% in Week 8**. Night repeat is strong at 85.72%, but repeat alone does not make the service profitable.

**Risks and next steps**
- Store-night cost allocation is sensitive to the number of enabled stores and nights operated; validate actual store opening logs and cost accruals.
- Refunds are linked using the `-R` order-ID convention; confirm this matches production refund semantics.
- The experiment measures the assigned-user effect for the observed eight weeks; longer-term retention and cross-day cannibalisation need follow-up.
- Test targeted delivery-fee thresholds, minimum basket values, and city/hour operating windows; keep a holdout group and monitor fully loaded contribution, not order volume alone.

## 6. Dashboard and reproducibility (M5)

The included Streamlit app reads `post_launch_orders.csv.gz` and provides city, time-period, week and experiment-group filters, headline metrics, weekly trends and an order-level drill-down. The dashboard displays variable contribution separately from the fully loaded proxy so the shared fixed-cost allocation is not mistaken for a treatment-specific causal effect.

## 7. AI judgment (M7)

AI helped organise the analysis workflow, review the cleaning logic, generate query scaffolding and cross-check the business-question calculations. The outputs were checked by independently recalculating the key counts and aggregations from the raw ZIP, reconciling duplicate counts and refund links, and comparing experiment statistics with customer-level calculations. One initial calculation was wrong: the first margin pass omitted the effect of linked refunds and counted 56 rather than 57 calendar night windows. The final results correct both issues. Human review is still needed for assumptions such as the refund-ID linkage and store-night cost accrual.
