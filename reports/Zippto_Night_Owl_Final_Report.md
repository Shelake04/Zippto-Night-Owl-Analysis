# Zippto Night Owl — Final Business Analysis Report

# CFO Memo

To: Chief Financial Officer, Zippto  
Subject: Financial Evaluation and Recommendations for the Night Owl Initiative

### Executive Recommendation

The Night Owl initiative demonstrates strong delivery performance but currently faces profitability challenges. I recommend improving unit economics before expanding the service or introducing free delivery universally.

### Key Financial Findings

1. Night-time profitability: Average contribution is -₹21.52 per night order, compared with +₹97.17 per day order.
2. Fixed operating costs: Night operations incurred ₹20,60,800 in fixed store costs over the 56-night evaluation period.
3. Delivery performance: Night-time on-time delivery was 80.31%, compared with 66.58% during the day.
4. Refunds: Night-time refund rate was 2.72%, compared with 1.81% during the day.
5. Free delivery experiment: Treatment increased night orders per customer by 14.85%, with a 95% confidence interval of 10.09%–19.83%. However, the final-week lift was approximately -0.03%, indicating no clear sustained effect.

### Recommended Actions

- Improve average basket value and contribution per night order.
- Investigate high-cost locations, particularly Hyderabad.
- Reduce night-time refunds and operational inefficiencies.
- Use targeted promotions instead of universal free delivery.
- Evaluate sustained incremental contribution before expanding Night Owl.

### Final Decision

Continue the Night Owl initiative with focused operational improvements, but postpone large-scale expansion until night-time unit economics become consistently positive.

## 1. Executive Summary

Zippto is a 10-minute grocery delivery business that launched its Night Owl service between midnight and 4:00 AM across Bengaluru, Gurugram, Hyderabad, and Mumbai.

This project evaluates the operational performance, customer behaviour, delivery efficiency, profitability, and free-delivery experiment results of the Night Owl service.

The analysis indicates that night-time orders have better on-time delivery performance than daytime orders. However, night operations currently face profitability challenges due to lower average order value and additional fixed operating costs.

The free-delivery experiment increased night orders per customer, but the improvement in order volume did not necessarily translate into better contribution economics.

Overall finding: Zippto should focus on improving night-time profitability and city-level operational efficiency before expanding the Night Owl service broadly.

## 2. Project Objectives

The main objectives were to:

- Evaluate Night Owl order performance.
- Compare night-time and daytime customer behaviour.
- Analyse delivery performance and refund rates.
- Identify differences in performance across four cities.
- Evaluate the impact of free delivery on night-time order behaviour.
- Calculate night-time contribution margin after operating costs.
- Provide actionable business recommendations.

## 3. Dataset and Methodology

The project used multiple datasets, including:

- Orders
- Customers
- Stores
- Riders
- Experiment assignments
- Rider costs by hour
- Business cost assumptions

### Data Cleaning

The data preparation process included:

- Removing duplicate and test records.
- Standardising city names.
- Cleaning order and refund records.
- Linking refunds to their original orders.
- Converting explicitly UTC-based legacy timestamps to IST.
- Preparing cleaned datasets for business analysis.

The primary analysis treats application timestamps as IST. This is an assumption that should be validated against the source system.

### Analysis Period

- Night Owl launch date: 28 September 2026.
- Night operating window: 12:00 AM to 4:00 AM.
- Cities: Bengaluru, Gurugram, Hyderabad, and Mumbai.

Only delivered orders were used for the main order-performance and contribution analysis.

## 4. Overall Business Performance

| Metric | Result |
|---|---:|
| Total delivered orders | 316,981 |
| Post-launch delivered orders | 173,726 |
| Night orders | 29,343 |
| Night order share | 16.89% |
| Night average GMV | ₹475.08 |
| Day average GMV | ₹575.30 |

Night orders represent 16.89% of post-launch delivered orders.

The average night order value is lower than the daytime average, indicating an opportunity to improve night-time basket value.

## 5. Night vs Day Performance

### Order Value

- Night average GMV: ₹475.08
- Day average GMV: ₹575.30

Night orders have a lower average GMV than daytime orders.

### On-Time Delivery

- Night on-time delivery: 80.31%
- Day on-time delivery: 66.58%

Night-time delivery performance is stronger than daytime performance based on the calculated on-time rates.

### Refund Rate

- Night refund rate: 2.72%
- Day refund rate: 1.81%

The higher night-time refund rate requires further investigation to identify potential service-quality issues.

### Contribution Margin

- Night contribution margin per order: -₹21.52
- Day contribution margin per order: ₹97.17

Night operations currently generate negative contribution per order after including the fixed night-store operating costs.

This is a major concern for the long-term sustainability of the service.

## 6. City Performance

The analysis compared four cities based on night orders, average GMV, delivery performance, and contribution margin.

Key findings:

- Hyderabad recorded the weakest night contribution margin per order at approximately -₹52.14.
- Gurugram also showed negative night contribution.
- Bengaluru and Mumbai performed better than Hyderabad and Gurugram on night contribution.
- City-level differences indicate that the same operating strategy may not work equally well across all locations.

Zippto should investigate the cost structure, demand patterns, and operational efficiency of each city separately.

## 7. Free-Delivery Experiment Analysis

The experiment compared customers assigned to:
- Treatment group: Free delivery.
- Control group: Regular delivery conditions.

### Experiment Results

| Metric | Result |
|---|---:|
| Treatment night orders per user | 0.7467 |
| Control night orders per user | 0.6501 |
| Overall night order lift | 14.85% |
| 95% Confidence Interval | 10.09% to 19.83% |
| Welch p-value | 1.66 × 10⁻¹⁰ |
| Final-week lift | -0.03% |

The treatment group generated more night orders per user than the control group. The overall increase was statistically significant.

However, the final-week lift was -0.03%, indicating no clear sustained effect during the final week.

The analysis also showed lower night variable contribution per customer in the treatment group:
- Control: approximately ₹190.
- Free Delivery: approximately ₹129.

These figures represent variable contribution before fixed night-store costs. They should not be interpreted as final net profit per customer.

**Business interpretation:** Free delivery increased night-time order activity during the overall experiment, but the effect was not sustained in the final week. The lower variable contribution per customer also highlights the need to evaluate promotional costs and incremental profitability before expanding the offer.

## 8. Profitability Analysis

The contribution calculation considered:

- Gross margin on goods: 22%.
- Packaging cost: ₹7 per order.
- Rider cost based on delivery hour.
- Night-store fixed cost: ₹2,300 per store per night.
- 16 night-enabled stores.
- 56 calendar nights in the analysis period.

### Contribution Formula

Revenue:

Gross Margin × (GMV − Discount) + Delivery Fee

Variable Contribution:

Revenue − Rider Cost − Packaging Cost

Night Net Contribution:

Total Night Variable Contribution − Total Night Fixed Store Cost

The total night fixed operating cost was ₹2,060,800.

After including these fixed costs, night contribution margin was approximately -₹21.52 per order.

This indicates that night-time demand and operating efficiency need improvement before the service can become financially sustainable.

## 9. Business Recommendations

### 1. Improve Night-Time Basket Value

Night average GMV is lower than daytime GMV.

Zippto should test relevant product bundles, minimum basket incentives, and complementary product recommendations to increase average order value.

### 2. Review Night Store Economics

Night operations have significant fixed costs.

Zippto should review store-level demand, operating hours, and staffing requirements to improve fixed-cost utilisation.

### 3. Prioritise Hyderabad

Hyderabad has the weakest night contribution margin.

The company should investigate its store-level costs, order density, and delivery economics before increasing night-time investment there.

### 4. Improve Refund Performance

The night refund rate is higher than the daytime rate.

Zippto should investigate refund reasons, product availability, order accuracy, and delivery-related complaints.

### 5. Optimise Free-Delivery Promotions

Free delivery increased night orders per customer, but treatment customers had lower variable contribution per customer.

Zippto should test targeted promotions and evaluate incremental contribution rather than focusing only on order growth.

### 6. Monitor Performance by City and Week

Night demand and promotion performance should be monitored regularly.

Weekly reporting can help identify declining demand, changes in customer behaviour, and operational problems.

## 10. Limitations

- Application timestamps were treated as IST based on an assumption that requires source-system validation.
- The experiment's financial comparison uses variable contribution before fixed night-store costs.
- The free-delivery experiment should be evaluated further for statistical significance and longer-term customer behaviour.
- City-level contribution calculations use an allocation of four night-enabled stores per city.
- Historical performance may not represent future demand or operating conditions.

## 11. Conclusion

The Zippto Night Owl analysis shows that the service has meaningful customer demand and stronger on-time delivery performance than daytime operations.

However, lower average order value, higher refund rates, and fixed night-store operating costs create significant profitability challenges. Night operations currently generate a negative contribution margin of ₹21.52 per order.

The free-delivery experiment increased night orders per user by 14.85%, and the result was statistically significant. However, the final-week lift was -0.03%, indicating no clear sustained effect. The treatment group also had lower variable contribution per customer than the control group.

Zippto should prioritise improving contribution margin, increasing basket value, reducing refunds, and optimising city-level operating costs. Free-delivery promotions should be tested carefully before wider expansion.

Overall, the analysis recommends improving the financial sustainability of Night Owl operations before expanding the service.

## 12. Tools and Technologies

- Python
- Pandas
- NumPy
- Jupyter Notebook
- SQL
- Power BI
- DAX
- Git and GitHub
- Matplotlib

---

Project: Zippto Night Owl Analysis  
Focus: Business Analytics, Operational Performance, Experiment Analysis, and Profitability  