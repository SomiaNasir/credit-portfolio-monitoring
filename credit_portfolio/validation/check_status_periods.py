import duckdb

connection = duckdb.connect("dev.duckdb", read_only=True)

query = """
SELECT
    account_id,
    account_status,
    valid_from,
    valid_to
FROM main.int_account_status_periods
WHERE account_id IN (
    SELECT account_id
    FROM main.int_account_status_periods
    GROUP BY account_id
    HAVING COUNT(*) > 1
)
ORDER BY account_id, valid_from
LIMIT 20
"""

results = connection.execute(query).fetchdf()

print("STATUS PERIODS FOR ACCOUNTS WITH MULTIPLE EVENTS")
print(results.to_string(index=False))

connection.close()