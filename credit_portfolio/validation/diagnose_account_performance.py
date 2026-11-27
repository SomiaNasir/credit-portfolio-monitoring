import duckdb

connection = duckdb.connect("dev.duckdb", read_only=True)

queries = {
    "STATUS COVERAGE": """
        SELECT
            COUNT(*) AS missing_status_records,
            MIN(snapshot_month) AS earliest_snapshot,
            MAX(snapshot_month) AS latest_snapshot
        FROM main.fct_account_monthly_performance
        WHERE account_status IS NULL
    """,
    "NEGATIVE BALANCES": """
        SELECT
            COUNT(*) AS negative_balance_records,
            MIN(closing_balance) AS lowest_balance,
            COUNT(DISTINCT account_id) AS affected_accounts
        FROM main.fct_account_monthly_performance
        WHERE closing_balance < 0
    """,
    "SAMPLE NEGATIVE BALANCES": """
        SELECT
            account_id,
            snapshot_month,
            closing_balance,
            credit_limit,
            credit_utilisation
        FROM main.fct_account_monthly_performance
        WHERE closing_balance < 0
        LIMIT 10
    """
}

for title, query in queries.items():
    print(f"\n{title}")
    print(connection.execute(query).fetchdf().to_string(index=False))

connection.close()