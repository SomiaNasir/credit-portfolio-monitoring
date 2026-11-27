# Data Reconciliation Investigation: Monthly Account Activity

## 1. Overview

During development of the `int_monthly_account_activity` dbt model, an independent reconciliation against the monthly account snapshots initially reported a large number of mismatches.

Rather than changing the model or excluding records to force a passing result, I investigated the discrepancy by examining the join keys, date conventions and underlying source events.

The investigation identified two separate issues:

1. A date-grain mismatch between the activity model and snapshot data.
2. Valid January 2026 financial activity outside the coverage period of the 2025 snapshots.

Both were explained and verified.

## 2. Data platform context

The project uses Python, dbt Core, SQL and DuckDB to build a synthetic credit portfolio monitoring platform.

The relevant models are:

- `stg_transactions`: cleaned transaction source data.
- `stg_payments`: cleaned payment source data.
- `stg_monthly_account_snapshots`: supplied monthly account-level financial snapshots.
- `int_transaction_movements`: standardised posted transaction movements.
- `int_monthly_account_activity`: monthly aggregation of posted transactions and processed payments.

The activity model aggregates financial events to one row per account per month.

Its financial calculation is:

**Net balance change = Purchases + Cash advances + Fees + Interest − Refunds − Payments**

Only posted transactions and processed payments contribute to financial activity.

## 3. Initial problem

The first reconciliation compared the monthly activity model against the supplied monthly snapshots.

The initial results were:

| Validation | Result |
|---|---:|
| Snapshot months checked | 144,000 |
| Snapshot mismatches | 139,690 |
| Activity records | 141,540 |
| Activity records without a matching snapshot | 141,540 |

The results suggested that the reconciliation was failing completely.

However, the activity model had already passed its initial integrity checks:

- 141,540 total records.
- 141,540 distinct account-month combinations.
- No missing account IDs or activity months.
- No negative activity category values.
- No calculation mismatches.

This indicated that the join and reconciliation logic needed investigation before assuming the underlying financial calculations were incorrect.

## 4. Investigation and root cause

### Issue 1: Different monthly date conventions

I inspected sample dates from both models.

Snapshot dates:

| Account | Snapshot month |
|---|---|
| ACC000001 | 2025-01-31 |
| ACC000001 | 2025-02-28 |
| ACC000001 | 2025-03-31 |

Activity dates:

| Account | Activity month |
|---|---|
| ACC000001 | 2025-01-01 |
| ACC000001 | 2025-02-01 |
| ACC000001 | 2025-03-01 |

The snapshot dataset used month-end dates, whereas the activity model used the first day of each month.

The original reconciliation compared the dates directly. Consequently, records representing the same calendar month failed to join.

Account identifiers matched independently of the dates, confirming that the issue was the monthly date convention.

### Resolution

I normalised the snapshot date to the first day of its month in the reconciliation join:

```sql
ON s.account_id = a.account_id
AND date_trunc('month', s.snapshot_month)::date = a.activity_month
```

This aligned the monthly grain on both sides without changing the underlying activity or snapshot data.

After correcting the join, the reconciliation reported zero snapshot mismatches across all 144,000 snapshot months.

### Issue 2: Activity outside snapshot coverage

The corrected reconciliation still reported 1,850 activity records without a corresponding snapshot.

I grouped these unmatched records by activity month.

| Activity month | Unmatched records | Net balance change |
|---|---:|---:|
| 2026-01-01 | 1,850 | 498,735.05 |

All unmatched activity belonged to January 2026.

The monthly snapshots only covered January to December 2025.

The synthetic transaction generation process allowed posting dates to occur up to three days after the original transaction timestamp. Therefore, some transactions dated in December 2025 were posted in January 2026.

This was a data coverage boundary rather than a failed 2025 reconciliation.

### Source event verification

I independently queried the January 2026 source events.

| Event type | Event records | Distinct accounts |
|---|---:|---:|
| Posted transactions | 1,739 | 1,629 |
| Processed payments | 256 | 253 |
| Combined events | 1,995 | 1,850 |

The combined distinct account count was 1,850.

I then compared this with the activity model:

| Validation | Result |
|---|---:|
| January 2026 activity rows | 1,850 |
| Distinct accounts in activity | 1,850 |
| Distinct accounts in January source events | 1,850 |

The counts matched exactly.

Multiple financial events for an account were correctly aggregated into a single account-month record.

## 5. Final reconciliation results

After correcting the date comparison and investigating the January 2026 activity:

| Validation | Final result |
|---|---:|
| Activity records | 141,540 |
| Unique account-months | 141,540 |
| Missing required keys | 0 |
| Negative activity category values | 0 |
| Calculation mismatches | 0 |
| Snapshot months checked | 144,000 |
| Snapshot mismatches | 0 |
| Activity outside snapshot coverage | 1,850 |
| Unexplained unmatched activity | 0 |

The 141,540 activity records consist of:

- 139,690 account-month records within the 2025 snapshot coverage.
- 1,850 account-month records in January 2026.

The snapshot reconciliation uses zero activity when an account-month has no corresponding activity record. This allows months with no posted transactions or processed payments to be compared correctly against the supplied snapshots.

## 6. Engineering decisions

The investigation resulted in the following decisions:

1. **Preserve valid financial events.** January 2026 activity remains in the intermediate model rather than being silently filtered out to force reconciliation.
2. **Align date conventions explicitly.** Snapshot dates are normalised to monthly grain during reconciliation.
3. **Separate data defects from coverage limitations.** Activity outside the snapshot reporting period is treated as an explained coverage exception.
4. **Validate against independent source data.** The January 2026 activity was checked against the underlying transaction and payment records.
5. **Retain evidence of the investigation.** Initial failures, diagnostics and final results are documented.

## 7. Conclusion

The investigation demonstrated how an apparently widespread financial reconciliation failure can result from differences in date-grain conventions and reporting-period coverage.

The original date comparison was corrected, and all 144,000 monthly snapshot records reconciled successfully with the activity data.

The remaining 1,850 unmatched account-month records were traced to valid January 2026 posted transactions and processed payments, outside the 2025 snapshot coverage.

No financial activity was removed to achieve a passing reconciliation.

This investigation demonstrates practical experience with data quality validation, SQL debugging, financial reconciliation, date-grain alignment, source-level investigation and the handling of reporting-period boundaries.

## 8. Evidence and reproducibility

Supporting validation scripts:

- `credit_portfolio/validation/validate_monthly_activity.py`
- `credit_portfolio/validation/check_january_2026.py`

Recommended screenshots, captured from the actual implementation:

1. `reconciliation_initial_failure.png` — initial reconciliation results.
2. `reconciliation_date_diagnostic.png` — snapshot and activity date examples.
3. `reconciliation_corrected.png` — zero snapshot mismatches after month normalisation.
4. `reconciliation_january_2026.png` — January source event counts and activity row comparison.

Store screenshots under `docs/evidence/`.

**Scope note:** The synthetic monthly snapshots cover 2025 only. January 2026 activity is validated against source events, but cannot be reconciled to a January 2026 snapshot because that snapshot is not part of the generated dataset.