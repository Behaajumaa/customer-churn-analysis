# Project 02 — Customer Churn Analysis

**Business question:** Which customers is the telecom company losing, why, and where should retention money go first?

**Dataset:** [Telecom Customer Churn (Maven Analytics)](https://www.kaggle.com/datasets/shilongzhuang/telecom-customer-churn-by-maven-analytics) on Kaggle. 7,043 customers of a California telecom company at the end of Q2 2022, 38 fields: demographics, location (city, zip, latitude/longitude), tenure, offers, services, charges, revenue, status (Stayed / Churned / Joined) and churn category and reason. A second file gives the population of each zip code.

**Why this dataset:** location, tenure, revenue and churn reasons support a wider range of visuals than bars and donuts: a map, treemap, heatmap, tenure curve, scatter plot, lollipop chart and waterfall.

**Tools:** Python (pandas, matplotlib) for cleaning and analysis · Figma for the dashboard design · Power BI for the bilingual report.

**Palette — "Violet & Ice" (v2):** `#27005D` deep purple · `#9400FF` violet · `#AED2FF` ice blue · `#E4F1FF` pale blue (v1 used "Wine & Sand")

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

- **Design:** made in Figma (JUSSOR DASHBOARD file, "JUSSOR Dashboard – Enhanced" page).
  - **v4 (current, `design/p02v4_dashboard_mockup.png`):** v3 with the zip-code map replaced by a clearer **churn-by-region** bar chart (zip prefixes grouped into 9 California regions; San Diego region churns at 41% against 22–28% elsewhere).
  - **v3:** top navigation bar, a dark "story" panel with a churn-rate ring, stacked stats and a call-to-action, and a bento grid of numbered cards (01 Where · 02 When · 03 Why · 04 Who · 05 Cost · 06 Fix). Violet & Ice palette, Plus Jakarta Sans, English | العربية switch.
  - **v2 / v1:** earlier palettes (Violet & Ice with a signal-tower wallpaper; Wine & Sand).
- **Power BI (`powerbi/Customer Churn Analysis.pbip`):** two pages, **English** and **العربية**, switched with the English | العربية button in the header (Ctrl+click in Power BI Desktop, a normal click once published).
  - The Arabic page is a mirrored right-to-left layout with translated titles, labels, regions, churn categories, contracts, offers and waterfall steps.
  - Every number and card title is a measure, so the sentences change with the Contract pills and the City dropdown.
  - Backgrounds: `design/p02v3_powerbi_background_en.png` / `_ar.png` (static labels only; built by `scripts/build_bg_pbi_p02_v2.py`). The report is generated by `scripts/build_pbip_p02.py`.
  - The charts (ring, region and city bars, tenure columns, treemap, heatmap, waterfall, offers lollipop) are drawn as SVG images by DAX measures (`scripts/svg_measures.py`), because Power BI's own visuals cannot round bar corners. They match the Figma design exactly, including rounded bars, rounded heatmap cells and the lollipop dots, and they still update with the Contract pills and City dropdown. They are images, so clicking a bar doesn't cross-filter the other charts.
  - Remaining differences from Figma: chart text uses Segoe UI instead of Plus Jakarta Sans; the Segments and Customers tabs were dropped because those pages don't exist.

- **Power BI V2 (`powerbi/Customer Churn Analysis V2.pbip`):** an English-only copy with native Power BI charts (no SVG images, so bars cross-filter and show tooltips) and an Ocean Blue palette: `#0D47A1` · `#2196F3` · `#90CAF9` · `#E3F2FD` (an earlier Crimson & Navy try is archived). No Arabic page, button or Arabic measures/columns. Background `design/p02v2_blue_powerbi_background.png`; generated by `scripts/build_pbip_p02_v2.py` and `scripts/build_bg_pbi_p02_blue.py`.

- **Power BI V3 (`powerbi/Customer Churn Analysis V3.pbip`):** same as V2 with one alert colour. Blues (`#0D47A1` · `#2196F3` · `#90CAF9` · `#E3F2FD`) carry the structure and healthy values; deep orange `#F4511E` (with peach `#FFAB91` in between) is used only where churn or loss is the message: the churned slice of the ring, churn rates of 30% and above, the −$139K waterfall bar, the worst city and the Competitor tile. Blue and orange stay distinguishable for colour-blind readers. Generated by `scripts/build_pbip_p02_v3.py` and `scripts/build_bg_pbi_p02_blue_orange.py`.

## Folder

```
data/raw      Kaggle zip + 3 CSVs (customers, data dictionary, zip population)
data/clean    customers_clean.csv, data_quality_log.md
scripts       clean_churn.py, analyze_churn.py, report_charts.py
report        analysis.json (every number in this report)
charts        report charts (PNG)
design        Figma mockups + Power BI backgrounds (EN/AR)
powerbi       Power BI project (PBIP), English and Arabic pages
```
