"""Project 02 – Customer Churn: cleaning script.
Input : data/raw/telecom_customer_churn.csv, telecom_zipcode_population.csv  (Kaggle: shilongzhuang/telecom-customer-churn-by-maven-analytics)
Output: data/clean/customers_clean.csv, data/clean/data_quality_log.md
Usage : python clean_churn.py <raw_dir> <clean_dir>
"""
import sys, pandas as pd, numpy as np

raw, out = sys.argv[1], sys.argv[2]
d = pd.read_csv(f'{raw}/telecom_customer_churn.csv')
pop = pd.read_csv(f'{raw}/telecom_zipcode_population.csv')
log = [f'# Data quality log – Customer Churn\n', f'Raw rows: {len(d):,} · columns: {d.shape[1]}\n']

# 1. structure checks
dup = d['Customer ID'].duplicated().sum(); log.append(f'- Duplicate Customer IDs: {dup}')
d.columns = [c.strip() for c in d.columns]

# 2. structural missing values (not data errors: the service does not exist for that customer)
no_net = d['Internet Service'].eq('No'); no_phone = d['Phone Service'].eq('No')
net_cols = ['Internet Type', 'Online Security', 'Online Backup', 'Device Protection Plan', 'Premium Tech Support',
            'Streaming TV', 'Streaming Movies', 'Streaming Music', 'Unlimited Data']
assert d.loc[no_net, net_cols].isna().all().all() and d.loc[~no_net, net_cols].notna().all().all()
d.loc[no_net, net_cols] = 'No Internet'
d.loc[no_net, 'Avg Monthly GB Download'] = 0
log.append(f'- {no_net.sum():,} customers without internet: 9 internet fields set to "No Internet", GB download set to 0')
assert d.loc[no_phone, ['Multiple Lines', 'Avg Monthly Long Distance Charges']].isna().all().all()
d.loc[no_phone, 'Multiple Lines'] = 'No Phone'; d.loc[no_phone, 'Avg Monthly Long Distance Charges'] = 0
log.append(f'- {no_phone.sum():,} customers without phone: Multiple Lines = "No Phone", long-distance charge = 0')
n_offer = d['Offer'].isna().sum(); d['Offer'] = d['Offer'].fillna('No Offer')
log.append(f'- {n_offer:,} customers with no accepted offer: Offer = "No Offer"')
not_ch = d['Customer Status'].ne('Churned')
assert d.loc[not_ch, ['Churn Category', 'Churn Reason']].isna().all().all() and d.loc[~not_ch, ['Churn Category', 'Churn Reason']].notna().all().all()
d.loc[not_ch, ['Churn Category', 'Churn Reason']] = 'Not churned'
log.append(f'- {not_ch.sum():,} non-churned customers: Churn Category/Reason = "Not churned"')

# 3. invalid values
neg = d['Monthly Charge'] < 0
ok = ~neg
ratio = d.loc[ok, 'Total Charges'] / (d.loc[ok, 'Monthly Charge'] * d.loc[ok, 'Tenure in Months'])
log.append(f'- {neg.sum()} rows with a negative Monthly Charge (min {d["Monthly Charge"].min()}). For valid rows, '
           f'Total Charges / (Monthly Charge x Tenure) has median {ratio.median():.2f}, so these are rebuilt as '
           'Total Charges / Tenure (rounded to 2 dp)')
d.loc[neg, 'Monthly Charge'] = (d.loc[neg, 'Total Charges'] / d.loc[neg, 'Tenure in Months']).round(2)

# 4. revenue reconciliation
calc = d['Total Charges'] - d['Total Refunds'] + d['Total Extra Data Charges'] + d['Total Long Distance Charges']
bad = (calc - d['Total Revenue']).abs() > 0.05
log.append(f'- Total Revenue = Charges - Refunds + Extra Data + Long Distance holds for {(~bad).sum():,}/{len(d):,} rows')

# 5. derived fields
d['Churned'] = (d['Customer Status'] == 'Churned').astype(int)
d['Age Group'] = pd.cut(d['Age'], [18, 30, 40, 50, 60, 70, 81], right=False,
                        labels=['19-29', '30-39', '40-49', '50-59', '60-69', '70-80'])
d['Tenure Group'] = pd.cut(d['Tenure in Months'], [0, 6, 12, 24, 36, 48, 60, 72],
                           labels=['0-6', '7-12', '13-24', '25-36', '37-48', '49-60', '61-72'])
d['Monthly Charge Band'] = pd.cut(d['Monthly Charge'], [0, 30, 60, 90, 200], labels=['<30', '30-60', '60-90', '90+'])
d['Referral Group'] = np.where(d['Number of Referrals'] == 0, 'None', np.where(d['Number of Referrals'] <= 2, '1-2', '3+'))
d = d.merge(pop, on='Zip Code', how='left')
log.append(f'- Zip population joined: {d["Population"].notna().sum():,}/{len(d):,} matched')
assert d['Customer ID'].is_unique and len(d) == 7043
d.to_csv(f'{out}/customers_clean.csv', index=False)
log.append(f'\nClean rows: {len(d):,} (no rows dropped) · columns: {d.shape[1]}')
open(f'{out}/data_quality_log.md', 'w').write('\n'.join(log) + '\n')
print('\n'.join(log))
