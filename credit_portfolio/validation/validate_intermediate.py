import duckdb

connection = duckdb.connect("dev.duckdb", read_only=True)

query = """
SELECT
    COUNT(*) AS total_records,
    COUNT(DISTINCT movement_id) AS unique_ids,

    COUNT(*) FILTER (
        WHERE movement_id IS NULL
           OR account_id IS NULL
           OR movement_timestamp IS NULL
    ) AS missing_required_fields,

    COUNT(*) FILTER (
        WHERE (movement_type = 'refund' AND movement_amount >= 0)
           OR (movement_type != 'refund' AND movement_amount <= 0)
    ) AS invalid_movement_signs

FROM main.int_transaction_movements
"""

results = connection.execute(query).fetchdf()

print("Transaction movement integrity checks:")
print(results.to_string(index=False))

connection.close()