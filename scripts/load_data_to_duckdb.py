
from pathlib import Path

import duckdb


# Resolve the repository root from this script's location.
PROJECT_ROOT = Path(__file__).resolve().parents[1]

DATA_DIR = PROJECT_ROOT / "data" / "synthetic"
DATABASE_PATH = PROJECT_ROOT / "credit_portfolio" / "dev.duckdb"

# Source CSV filename -> DuckDB table name.
SOURCE_TABLES = {
    "customers.csv": "customers",
    "accounts.csv": "accounts",
    "transactions.csv": "transactions",
    "payments.csv": "payments",
    "monthly_account_snapshots.csv": "monthly_account_snapshots",
    "account_status_history.csv": "account_status_history",
}


def main():
    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)

    connection = duckdb.connect(str(DATABASE_PATH))

    try:
        # Create a dedicated schema for the original source data.
        connection.execute("CREATE SCHEMA IF NOT EXISTS raw")

        print(f"Database: {DATABASE_PATH}")
        print("\nLoading source datasets...\n")

        for filename, table_name in SOURCE_TABLES.items():
            csv_path = DATA_DIR / filename

            if not csv_path.exists():
                raise FileNotFoundError(
                    f"Source file not found: {csv_path}"
                )

            # Preserve source values as text in the raw layer.
            connection.execute(
                f"""
                CREATE OR REPLACE TABLE raw.{table_name} AS
                SELECT *
                FROM read_csv(
                    ?,
                    header = true,
                    all_varchar = true
                )
                """,
                [str(csv_path)],
            )

            row_count = connection.execute(
                f"SELECT COUNT(*) FROM raw.{table_name}"
            ).fetchone()[0]

            print(f"Loaded raw.{table_name}: {row_count:,} records")

        print("\nAll source datasets loaded successfully.")

    finally:
        connection.close()


if __name__ == "__main__":
    main()
