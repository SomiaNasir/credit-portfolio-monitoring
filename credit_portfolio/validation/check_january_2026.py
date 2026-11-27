
import duckdb

connection = duckdb.connect("dev.duckdb", read_only=True)

query = """
WITH january_events AS (
    SELECT
        'posted_transactions' AS event_type,
        account_id
    FROM main.stg_transactions
    WHERE transaction_status = 'posted'
      AND strftime(posted_at, '%Y-%m') = '2026-01'

    UNION ALL

    SELECT
        'processed_payments' AS event_type,
        account_id
    FROM main.stg_payments
    WHERE payment_status = 'processed'
      AND strftime(processed_at, '%Y-%m') = '2026-01'
)
SELECT
    event_type,
    COUNT(*) AS event_records,
    COUNT(DISTINCT account_id) AS distinct_accounts
FROM january_events
GROUP BY event_type
ORDER BY event_type
"""

print("JANUARY 2026 SOURCE EVENTS")
print(connection.execute(query).fetchdf().to_string(index=False))

print("\nCOMBINED DISTINCT ACCOUNTS")
print(connection.execute("""
    WITH january_events AS (
        SELECT account_id
        FROM main.stg_transactions
        WHERE transaction_status = 'posted'
          AND strftime(posted_at, '%Y-%m') = '2026-01'

        UNION ALL

        SELECT account_id
        FROM main.stg_payments
        WHERE payment_status = 'processed'
          AND strftime(processed_at, '%Y-%m') = '2026-01'
    )
    SELECT COUNT(DISTINCT account_id)
    FROM january_events
""").fetchone()[0])

print("\nJANUARY 2026 ACTIVITY ROWS")
print(connection.execute("""
    SELECT
        COUNT(*) AS activity_rows,
        COUNT(DISTINCT account_id) AS distinct_accounts
    FROM main.int_monthly_account_activity
    WHERE activity_month = DATE '2026-01-01'
""").fetchdf().to_string(index=False))

connection.close()
