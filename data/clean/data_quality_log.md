# Data quality log – Customer Churn

Raw rows: 7,043 · columns: 38

- Duplicate Customer IDs: 0
- 1,526 customers without internet: 9 internet fields set to "No Internet", GB download set to 0
- 682 customers without phone: Multiple Lines = "No Phone", long-distance charge = 0
- 3,877 customers with no accepted offer: Offer = "No Offer"
- 5,174 non-churned customers: Churn Category/Reason = "Not churned"
- 120 rows with a negative Monthly Charge (min -10.0). For valid rows, Total Charges / (Monthly Charge x Tenure) has median 1.00, so these are rebuilt as Total Charges / Tenure (rounded to 2 dp)
- Total Revenue = Charges - Refunds + Extra Data + Long Distance holds for 7,043/7,043 rows
- Zip population joined: 7,043/7,043 matched

Clean rows: 7,043 (no rows dropped) · columns: 44
