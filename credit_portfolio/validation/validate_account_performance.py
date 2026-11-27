import duckdb

connection = duckdb.connect("dev.duckdb", read_only=True)

query = """
SELECT
    COUNT(*) AS total_records,
    COUNT(DISTINCT account_id || '_' || CAST(snapshot_month AS VARCHAR))
        AS unique_account_months,
    COUNT(*) FILTER (WHERE account_status IS NULL)
        AS missing_status,
    COUNT(*) FILTER (
    WHERE credit_utilisation !=
        CASE
            WHEN credit_limit > 0
                THEN greatest(closing_balance, 0) / credit_limit
            ELSE NULL
        END
    ) AS utilisation_mismatches,
    COUNT(*) FILTER (
        WHERE credit_utilisation < 0
    ) AS negative_utilisation
FROM main.fct_account_monthly_performance
"""

print(connection.execute(query).fetchdf().to_string(index=False))

connection.close()