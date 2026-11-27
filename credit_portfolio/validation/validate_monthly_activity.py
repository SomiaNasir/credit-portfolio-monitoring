
from pathlib import Path

import duckdb

# Resolve the database location from this script's location.
project_root = Path(__file__).resolve().parents[1]
database_path = project_root / "dev.duckdb"

connection = duckdb.connect(str(database_path), read_only=True)

# Check the account/month grain and basic data integrity.
integrity_query = """
SELECT
    COUNT(*) AS total_records,
    COUNT(DISTINCT (account_id, activity_month)) AS unique_account_months,
    COUNT(*) FILTER (
        WHERE account_id IS NULL OR activity_month IS NULL
    ) AS missing_keys,
    COUNT(*) FILTER (
        WHERE purchases < 0
           OR cash_advances < 0
           OR fees < 0
           OR interest_charged < 0
           OR refunds < 0
           OR payments < 0
    ) AS negative_activity_values,
    COUNT(*) FILTER (
        WHERE net_balance_change != (
            purchases
            + cash_advances
            + fees
            + interest_charged
            - refunds
            - payments
        )
    ) AS calculation_mismatches
FROM main.int_monthly_account_activity
"""

# Compare the activity aggregates against the supplied monthly snapshots.
reconciliation_query = """
WITH comparison AS (
    SELECT
        s.account_id,
        s.snapshot_month,

        s.purchases AS expected_purchases,
        COALESCE(a.purchases, 0) AS actual_purchases,

        s.cash_advances AS expected_cash_advances,
        COALESCE(a.cash_advances, 0) AS actual_cash_advances,

        s.fees AS expected_fees,
        COALESCE(a.fees, 0) AS actual_fees,

        s.interest_charged AS expected_interest,
        COALESCE(a.interest_charged, 0) AS actual_interest,

        s.refunds AS expected_refunds,
        COALESCE(a.refunds, 0) AS actual_refunds,

        s.payments AS expected_payments,
        COALESCE(a.payments, 0) AS actual_payments

    FROM main.stg_monthly_account_snapshots s
    LEFT JOIN main.int_monthly_account_activity a
        ON s.account_id = a.account_id
       AND date_trunc('month', s.snapshot_month)::date = a.activity_month
)

SELECT
    COUNT(*) AS snapshot_months_checked,

    COUNT(*) FILTER (
        WHERE expected_purchases != actual_purchases
           OR expected_cash_advances != actual_cash_advances
           OR expected_fees != actual_fees
           OR expected_interest != actual_interest
           OR expected_refunds != actual_refunds
           OR expected_payments != actual_payments
    ) AS snapshot_mismatches

FROM comparison
"""

# Check that no activity records fall outside the snapshot period.
unmatched_query = """
SELECT COUNT(*)
FROM main.int_monthly_account_activity a
LEFT JOIN main.stg_monthly_account_snapshots s
    ON a.account_id = s.account_id
   AND date_trunc('month', s.snapshot_month)::date = a.activity_month
WHERE s.account_id IS NULL
"""

print("MONTHLY ACTIVITY INTEGRITY CHECKS")
print(connection.execute(integrity_query).fetchdf().to_string(index=False))

print("\nSNAPSHOT RECONCILIATION")
print(connection.execute(reconciliation_query).fetchdf().to_string(index=False))

print("\nACTIVITY WITHOUT A MATCHING SNAPSHOT")
print(connection.execute(unmatched_query).fetchone()[0])

connection.close()
