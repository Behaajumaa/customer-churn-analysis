<img src="brand/header.webp" width="100%" alt="Customer churn analysis: month-to-month customers leave most. 89% of customers who left had a month-to-month contract.">

# Project 02 — Customer Churn Analysis

**Business question:** Which customers is the telecom company losing, why, and where should retention money go first?

**Dataset:** [Telecom Customer Churn (Maven Analytics)](https://www.kaggle.com/datasets/shilongzhuang/telecom-customer-churn-by-maven-analytics) on Kaggle. 7,043 customers of a California telecom company at the end of Q2 2022, 38 fields: demographics, location (city, zip, latitude/longitude), tenure, offers, services, charges, revenue, status (Stayed / Churned / Joined) and churn category and reason. A second file gives the population of each zip code.

**Why this dataset:** location, tenure, revenue and churn reasons support a wider range of visuals than bars and donuts: a map, treemap, heatmap, tenure curve, scatter plot, lollipop chart and waterfall.

**Tools:** Python (pandas, matplotlib) for cleaning and analysis · Figma for the dashboard design · Power BI for the report.

---

## 1. Data cleaning (`scripts/clean_churn.py`)

| Issue found | Rows | Fix |
|---|---:|---|
| Internet fields blank for customers with no internet | 1,526 | Set to "No Internet" (structural, not missing); GB download = 0 |
| Multiple Lines and long-distance charge blank for customers with no phone | 682 | Set to "No Phone" / 0 |
| Offer blank | 3,877 | Set to "No Offer" |
| Churn category and reason blank for customers who did not churn | 5,174 | Set to "Not churned" |
| Negative Monthly Charge (down to −$10) | 120 | Rebuilt as Total Charges ÷ Tenure. For valid rows that ratio equals the monthly charge (median 1.00). |
| Duplicate IDs | 0 | Checked |
| Revenue reconciliation | 7,043 / 7,043 | Total Revenue = Charges − Refunds + Extra Data + Long Distance holds for every row |

Result: **7,043 clean rows (none dropped)**. Every blank was explained by the customer's services or status, so no row had to be removed. Added fields: churn flag, age group, tenure group, monthly-charge band, referral group, zip population. The full log is in `data/clean/data_quality_log.md`.

---

## 2. Headline numbers

| Metric | Value |
|---|---:|
| Customers | 7,043 (4,720 stayed · 1,869 churned · 454 joined this quarter) |
| **Churn rate** | **26.5%** (churned ÷ all customers) |
| Lifetime revenue from churned customers | $3.68M of $21.37M (17.2%) |
| **Monthly recurring revenue lost** | **$139K a month, 32% of the starting monthly revenue ($436K)** |
| Average tenure | 18 months for churners vs 41 months for customers who stayed |
| Average monthly bill | $74.43 for churners vs $62.98 for customers who stayed |

Churned customers paid **18% more per month** than those who stayed. The company is losing its higher-value customers, not its cheapest ones.

---

## 3. Key findings

### 3.1 Contract type is the strongest driver
![Heatmap](charts/2_heatmap.png)

- Month-to-month contracts churn at **45.8%**, compared with 10.7% for one-year and 2.5% for two-year contracts.
- They account for **89%** of all churn (1,655 of 1,869).
- Month-to-month **plus Fiber Optic** is the worst combination: **59%** churn.

### 3.2 The first year is the danger zone
![Tenure curve](charts/1_tenure_curve.png)

- Customers in their first 6 months churn at **53%**, falling to 7% after 5 years.
- **55% of all churners left within their first 12 months.**

### 3.3 Competitors are the main reason
![Treemap](charts/3_treemap.png)

- **45%** of churners left for a competitor (841 customers).
- The top reasons are "Competitor had better devices" (313) and "Competitor made better offer" (311).
- Attitude of support staff (220) is the third reason, and a fixable one.

### 3.4 San Diego is a local emergency
![Map](charts/4_map.png)

- San Diego churns at **65%**, against 26.5% company-wide: 185 of 285 customers.
- **146** of those churners gave the same reason, "Competitor made better offer". That points to a local competitor campaign.
- Nearby Fallbrook (60.5%) and Temecula (57.9%) show the same pattern.

### 3.5 Offer E is not retaining anyone
![Offers](charts/6_offers.png)

- Customers whose last accepted offer was **Offer E churn at 53%**, against 7% for Offer A.
- Offer E goes almost only to new month-to-month customers (average tenure 3.7 months). It is being used to acquire customers and is not keeping them.

### 3.6 High bills plus short tenure
![Scatter](charts/5_scatter.png)

- Churn is concentrated in the top-left of the scatter plot: short tenure and $70–$100 monthly bills.
- Customers paying under $30 churn at 9.7%; those paying $60–$90 churn at 33.8%.

### 3.7 Other signals

| Factor | Churn rate |
|---|---|
| Premium Tech Support: no vs yes | 41.6% vs 15.2% |
| Online Security: no vs yes | 41.8% vs 14.6% |
| Payment method: bank withdrawal / mailed check vs credit card | 34.0% / 36.9% vs 14.5% |
| Dependents: none vs has dependents | 32.6% vs 6.5% |
| Age 70–80 vs age 19–29 | 41.6% vs 21.7% |
| Referrals: 3 or more vs none | 4.8% vs 32.6% |
| Gender: male vs female | 26.2% vs 26.9% (no real difference) |

---

## 4. The high-risk segment

**Month-to-month + Fiber Optic + no Premium Tech Support:**

- 1,583 customers (22% of the base) with a **62% churn rate**.
- They produce **53% of all churn**.
- **597 of them are still active**, worth **$51K a month** in recurring revenue. They are the first group to call.

---

## 5. Recommendations

1. **Convert month-to-month customers to annual contracts in their first 6 months.** For example, offer a discount or device upgrade for signing a 12-month contract. This is the single biggest lever.
2. **Run a San Diego counter-offer campaign now.** Match the competitor's offer for the 285 local customers and track churn monthly in Fallbrook and Temecula.
3. **Redesign or retire Offer E.** Move its budget to an Offer A-style package, which is linked to the lowest churn (7%).
4. **Bundle Tech Support and Online Security free for the first year for Fiber Optic customers.** Both cut churn by about two thirds.
5. **Coach support staff.** "Attitude of support person" caused 220 churns, and fixing it costs little.
6. **Encourage credit card autopay and referrals.** Both are linked to much lower churn.

> These are associations in a single-quarter snapshot, not proven causes. A/B test the retention offers before rolling them out.

---

## 6. Dashboard

Power BI report: `powerbi/Customer Churn Analysis V3.pbip`. Open it in Power BI Desktop.

- **Native Power BI charts**, so clicking a bar filters the other visuals and tooltips work.
- **One alert colour.** Blues (`#0D47A1` · `#2196F3` · `#90CAF9` · `#E3F2FD`) carry the structure and healthy values. Deep orange `#F4511E` (with peach `#FFAB91` in between) is used only where churn or loss is the message: the churned slice of the ring, churn rates of 30% and above, the −$139K waterfall bar, the worst city and the Competitor tile. Blue and orange stay distinguishable for colour-blind readers.
- **Background:** `design/p02v3_blue_orange_powerbi_background.png`, built by `scripts/build_bg_pbi_p02_blue_orange.py`.
- **Build script:** the report is generated by `scripts/build_pbip_p02_v3.py`.

## Folder

```
data/raw      Kaggle zip + 3 CSVs (customers, data dictionary, zip population)
data/clean    customers_clean.csv, data_quality_log.md
scripts       clean_churn.py, analyze_churn.py, report_charts.py
report        analysis.json (every number in this report)
charts        report charts (PNG)
design        Power BI background (PNG, SVG)
powerbi       Power BI project (PBIP)
```

---

<a href="https://behaajumaa.github.io/"><picture><source media="(prefers-color-scheme: dark)" srcset="brand/mark-dark.svg"><img src="brand/mark-light.svg" width="28" alt="Behaa Jumaa logo"></picture></a>

**Behaa Jumaa**, data analyst. [Portfolio](https://behaajumaa.github.io/) · [LinkedIn](https://www.linkedin.com/in/behaa-jumaa/) · [More projects](https://github.com/Behaajumaa)
