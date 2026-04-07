## Credit Scoring Dataset — Data Dictionary

These field definitions are based on common credit‑bureau / tradeline engineered variables. **Exact definitions can vary by data provider**, but the meanings below are the typical interpretation of these names.

## Core fields

- **TARGET**: Label you are predicting (often **1 = bad/default**, **0 = good/non‑default**; confirm with your project).
- **ID**: Customer/application identifier (usually **not** used as a model feature).

## Public record / derogatory

- **DerogCnt**: Count of derogatory/public‑record items (serious negative records; exact inclusion varies by source).
- **CollectCnt**: Count of collection items/accounts.
- **BanruptcyInd**: Bankruptcy indicator (0/1).

## Credit inquiries

- **InqCnt06**: Number of inquiries in the last 6 months.
- **InqTimeLast**: Months since the most recent inquiry (0 means very recent).
- **InqFinanceCnt24**: Number of finance/credit inquiries in the last 24 months.

## Tradeline timing (TL = tradeline / credit account)

- **TLTimeFirst**: Months since first/oldest tradeline (credit history length).
- **TLTimeLast**: Months since most recent tradeline (often months since newest account opened or last activity/reporting; depends on dataset).

## Delinquency / late payment

- **TLDel3060Cnt24**: Count of 30–59 days past due events in the last 24 months.
- **TLDel90Cnt24**: Count of 90+ days past due events in the last 24 months.
- **TLDel60Cnt24**: Count of 60+ days past due events in the last 24 months.
- **TLDel60CntAll**: Count of 60+ days past due events over all history.
- **TLBadDerogCnt**: Count of “bad/derogatory” tradelines (accounts considered severely negative).

## Utilization / balances

- **TL50UtilCnt**: Count of tradelines with utilization > 50% (balance/limit > 0.50).
- **TLBalHCPct**: Total balance ÷ total high credit / total credit limit (overall utilization‑like ratio).

## Account status mix

- **TLSatPct**: Percent/share of tradelines satisfactory/current.
- **TLOpenPct**: Percent/share of tradelines currently open.
- **TLOpen24Pct**: Share of tradelines opened in the last 24 months (in some datasets this behaves more like a ratio than a true percent; verify with your file).

