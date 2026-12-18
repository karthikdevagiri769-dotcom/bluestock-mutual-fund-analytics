# Day 1 Data Quality Summary

## Dataset inventory

| Dataset | Rows | Columns | Duplicate rows | Missing cells |
|---|---:|---:|---:|---:|
| `01_fund_master.csv` | 40 | 15 | 0 | 0 |
| `02_nav_history.csv` | 46,000 | 3 | 0 | 0 |
| `03_aum_by_fund_house.csv` | 90 | 5 | 0 | 0 |
| `04_monthly_sip_inflows.csv` | 48 | 6 | 0 | 12 |
| `05_category_inflows.csv` | 144 | 3 | 0 | 0 |
| `06_industry_folio_count.csv` | 21 | 6 | 0 | 0 |
| `07_scheme_performance.csv` | 40 | 19 | 0 | 0 |
| `08_investor_transactions.csv` | 32,778 | 13 | 0 | 0 |
| `09_portfolio_holdings.csv` | 322 | 8 | 0 | 0 |
| `10_benchmark_indices.csv` | 8,050 | 3 | 0 | 0 |

## AMFI code validation

- Unique codes in fund master: 40
- Unique codes in NAV history: 40
- Fund master codes missing from NAV history: 0
- Unique transaction codes absent from fund master: 0
- Observed AMFI code digit lengths: 6

## Anomalies

- 04_monthly_sip_inflows.csv: 12 missing yoy_growth_pct values; these occur before a full prior-year comparison is available (yoy_growth_pct=12).
- MFAPI code 125497 was labelled 'HDFC Top 100 Direct', but API metadata identifies 'SBI SMALL CAP FUND - Direct Plan - Growth' (SBI Mutual Fund); verify before using the fetched NAV.
- MFAPI code 119551 was labelled 'SBI Bluechip', but API metadata identifies 'Aditya Birla Sun Life Banking & PSU Debt Fund - Direct Plan - IDCW-Re-investment' (Aditya Birla Sun Life Mutual Fund); verify before using the fetched NAV.
- MFAPI code 120503 was labelled 'ICICI Bluechip', but API metadata identifies 'Axis ELSS- Tax Saver Fund - Direct Plan - Growth Option' (Axis Mutual Fund); verify before using the fetched NAV.
- MFAPI code 119092 was labelled 'Axis Bluechip', but API metadata identifies 'HDFC Money Market Fund - Direct Plan - Growth Option' (HDFC Mutual Fund); verify before using the fetched NAV.
- MFAPI code 120841 was labelled 'Kotak Bluechip', but API metadata identifies 'Quant Mid Cap Fund - Direct Plan - Growth Option' (quant Mutual Fund); verify before using the fetched NAV.

## Interpretation notes

- AMFI scheme codes are identifiers (observed digit lengths here: 6). Treat them as strings for joins and do not assume the digits encode the fund house or category.
- The supplied investor_transactions dataset is synthetic per the accompanying project brief; use it for practice analysis, not as real customer activity.

