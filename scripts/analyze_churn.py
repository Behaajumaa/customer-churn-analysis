"""Project 02 – Customer Churn: analysis. Writes out/analysis.json with every number used in the report and dashboard.
Usage: python analyze_churn.py clean/customers_clean.csv out/analysis.json"""
import sys, json, pandas as pd, numpy as np
d = pd.read_csv(sys.argv[1], keep_default_na=False); R = {}
N = len(d); ch = d[d.Churned == 1]
rate = lambda g: round(100 * g.Churned.mean(), 1)
def by(col, order=None, min_n=0):
    g = d.groupby(col, observed=True).agg(customers=('Churned', 'size'), churned=('Churned', 'sum'))
    g['rate'] = (100 * g.churned / g.customers).round(1)
    g = g[g.customers >= min_n]
    if order: g = g.reindex(order)
    return {str(k): {kk: (float(vv) if kk == 'rate' else int(vv)) for kk, vv in v.items()} for k, v in g.iterrows()}

R['kpi'] = dict(customers=N, churned=len(ch), stayed=int((d['Customer Status'] == 'Stayed').sum()),
                joined=int((d['Customer Status'] == 'Joined').sum()), churn_rate=rate(d),
                revenue_total=round(d['Total Revenue'].sum(), 0), revenue_lost=round(ch['Total Revenue'].sum(), 0),
                mrr_lost=round(ch['Monthly Charge'].sum(), 0), mrr_total=round(d['Monthly Charge'].sum(), 0),
                avg_tenure_churned=round(ch['Tenure in Months'].mean(), 1),
                avg_tenure_stayed=round(d[d['Customer Status'] == 'Stayed']['Tenure in Months'].mean(), 1),
                avg_monthly_churned=round(ch['Monthly Charge'].mean(), 2),
                avg_monthly_stayed=round(d[d['Customer Status'] == 'Stayed']['Monthly Charge'].mean(), 2))
R['kpi']['revenue_lost_pct'] = round(100 * R['kpi']['revenue_lost'] / R['kpi']['revenue_total'], 1)
R['kpi']['mrr_lost_pct'] = round(100 * R['kpi']['mrr_lost'] / R['kpi']['mrr_total'], 1)

# reasons (treemap)
R['category'] = ch['Churn Category'].value_counts().to_dict()
R['reasons'] = ch.groupby(['Churn Category', 'Churn Reason']).size().sort_values(ascending=False).to_dict()
R['reasons'] = {f'{a} | {b}': int(v) for (a, b), v in R['reasons'].items()}
# segments
R['contract'] = by('Contract', ['Month-to-Month', 'One Year', 'Two Year'])
R['internet_type'] = by('Internet Type')
R['offer'] = by('Offer')
R['payment'] = by('Payment Method')
R['age_group'] = by('Age Group')
R['tenure_group'] = by('Tenure Group', ['0-6', '7-12', '13-24', '25-36', '37-48', '49-60', '61-72'])
R['charge_band'] = by('Monthly Charge Band', ['<30', '30-60', '60-90', '90+'])
R['referrals'] = by('Referral Group', ['None', '1-2', '3+'])
R['dependents'] = by(np.where(d['Number of Dependents'] > 0, 'Has dependents', 'No dependents'))
R['married'] = by('Married')
R['tech_support'] = by('Premium Tech Support'); R['security'] = by('Online Security')
R['unlimited'] = by('Unlimited Data')
# heatmap contract x internet type
h = d.pivot_table(index='Contract', columns='Internet Type', values='Churned', aggfunc='mean')
R['heat_contract_internet'] = {i: {c: round(100 * h.loc[i, c], 2) for c in h.columns} for i in h.index}
# churn rate by tenure month (line) – customers who reached that tenure bucket
t = d.groupby('Tenure in Months').Churned.agg(['mean', 'size'])
R['tenure_curve'] = {int(k): round(100 * v, 1) for k, v in t['mean'].items()}
# cities (map) – top churn cities by count, min 30 customers for rate
c = d.groupby('City').agg(customers=('Churned', 'size'), churned=('Churned', 'sum'),
                          lat=('Latitude', 'mean'), lon=('Longitude', 'mean'))
c['rate'] = (100 * c.churned / c.customers).round(1)
R['top_cities_churned'] = c.sort_values('churned', ascending=False).head(10).round(3).to_dict('index')
R['top_cities_rate_min30'] = c[c.customers >= 30].sort_values('rate', ascending=False).head(5).round(3).to_dict('index')
R['san_diego_competitor'] = int(((d.City == 'San Diego') & (d['Churn Category'] == 'Competitor')).sum())
# scatter data summary: monthly charge vs tenure by status
R['scatter_means'] = d.groupby('Customer Status')[['Tenure in Months', 'Monthly Charge']].mean().round(1).to_dict('index')
# revenue waterfall components
R['revenue_parts'] = {k: round(d[k].sum(), 0) for k in ['Total Charges', 'Total Refunds', 'Total Extra Data Charges',
                                                        'Total Long Distance Charges', 'Total Revenue']}
# risk segment: month-to-month + fiber + no tech support + no referrals
risk = (d.Contract == 'Month-to-Month') & (d['Internet Type'] == 'Fiber Optic') & (d['Premium Tech Support'] == 'No')
R['risk_segment'] = dict(customers=int(risk.sum()), rate=rate(d[risk]), share_of_churn=round(100 * d[risk].Churned.sum() / len(ch), 1))
# current at-risk (still active) customers in that segment with tenure <= 12
act = d['Customer Status'] != 'Churned'
R['at_risk_active'] = dict(customers=int((risk & act).sum()), mrr=round(d.loc[risk & act, 'Monthly Charge'].sum(), 0))
json.dump(R, open(sys.argv[2], 'w'), indent=1, default=float)
print(json.dumps({k: R[k] for k in ['kpi', 'category', 'contract', 'internet_type', 'offer', 'tenure_group', 'age_group',
                                    'charge_band', 'referrals', 'heat_contract_internet', 'risk_segment', 'at_risk_active',
                                    'payment', 'tech_support', 'dependents', 'revenue_parts', 'scatter_means']}, indent=0, default=float))
print(list(R['reasons'].items())[:10]); print(R['top_cities_churned']); print(R['top_cities_rate_min30']); print(R['san_diego_competitor'])
