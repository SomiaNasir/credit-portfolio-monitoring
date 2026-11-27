
import csv
from collections import defaultdict
from decimal import Decimal
from pathlib import Path

DATA_DIR = (
    Path(__file__).resolve().parents[1]
    / "data"
    / "synthetic"
)

EXPECTED_COUNTS = {
    "customers.csv": 10_000,
    "accounts.csv": 12_000,
    "transactions.csv": 500_000,
    "payments.csv": 100_000,
    "monthly_account_snapshots.csv": 144_000,
}

def read_csv(filename):
    with (DATA_DIR / filename).open(
        "r",
        newline="",
        encoding="utf-8",
    ) as file:
        return list(csv.DictReader(file))


def check(condition, message):
    if not condition:
        raise ValueError(f"VALIDATION FAILED: {message}")

    print(f"PASS: {message}")


def validate_counts(datasets):
    for filename, expected_count in EXPECTED_COUNTS.items():
        actual_count = len(datasets[filename])

        check(
            actual_count == expected_count,
            f"{filename}: {actual_count:,} records",
        )

    status_count = len(
        datasets["account_status_history.csv"]
    )

    check(
        status_count > 0,
        f"account_status_history.csv: {status_count:,} records",
    )


def validate_unique_ids(datasets):
    primary_keys = {
        "customers.csv": "customer_id",
        "accounts.csv": "account_id",
        "transactions.csv": "transaction_id",
        "payments.csv": "payment_id",
        "account_status_history.csv": "status_event_id",
    }

    for filename, key in primary_keys.items():
        values = [
            row[key]
            for row in datasets[filename]
        ]

        check(
            len(values) == len(set(values)),
            f"{filename}: unique {key}",
        )


def validate_foreign_keys(datasets):
    customer_ids = {
        row["customer_id"]
        for row in datasets["customers.csv"]
    }

    account_ids = {
        row["account_id"]
        for row in datasets["accounts.csv"]
    }

    check(
        all(
            row["customer_id"] in customer_ids
            for row in datasets["accounts.csv"]
        ),
        "Every account references an existing customer",
    )

    for filename in [
        "transactions.csv",
        "payments.csv",
        "monthly_account_snapshots.csv",
        "account_status_history.csv",
    ]:
        check(
            all(
                row["account_id"] in account_ids
                for row in datasets[filename]
            ),
            f"Every account reference in {filename} is valid",
        )


def validate_customer_account_relationships(datasets):
    account_customer_ids = {
        row["customer_id"]
        for row in datasets["accounts.csv"]
    }

    check(
        account_customer_ids == {
            row["customer_id"]
            for row in datasets["customers.csv"]
        },
        "Every customer has at least one account",
    )


def validate_transactions(datasets):
    allowed_types = {
        "purchase",
        "cash_advance",
        "fee",
        "interest",
        "refund",
    }

    allowed_statuses = {
        "posted",
        "pending",
        "declined",
        "reversed",
    }

    rows = datasets["transactions.csv"]

    check(
        all(
            row["transaction_type"] in allowed_types
            for row in rows
        ),
        "Transaction types are valid",
    )

    check(
        all(
            row["transaction_status"] in allowed_statuses
            for row in rows
        ),
        "Transaction statuses are valid",
    )

    check(
        all(
            Decimal(row["amount"]) > 0
            for row in rows
        ),
        "Transaction amounts are positive",
    )

    check(
        all(
            bool(row["posted_at"])
            == (row["transaction_status"] == "posted")
            for row in rows
        ),
        "Only posted transactions have posting timestamps",
    )


def validate_payments(datasets):
    allowed_statuses = {
        "processed",
        "pending",
        "declined",
        "reversed",
    }

    rows = datasets["payments.csv"]

    check(
        all(
            row["payment_status"] in allowed_statuses
            for row in rows
        ),
        "Payment statuses are valid",
    )

    check(
        all(
            Decimal(row["amount"]) > 0
            for row in rows
        ),
        "Payment amounts are positive",
    )

    check(
        all(
            bool(row["processed_at"])
            == (row["payment_status"] == "processed")
            for row in rows
        ),
        "Only processed payments have processing timestamps",
    )


def validate_status_history(datasets):
    rows = datasets["account_status_history.csv"]

    events_by_account = defaultdict(list)

    for row in rows:
        events_by_account[row["account_id"]].append(row)

    allowed_statuses = {
        "active",
        "delinquent",
        "suspended",
        "closed",
    }

    for account_id, events in events_by_account.items():
        events.sort(key=lambda row: row["effective_at"])

        check(
            events[0]["previous_status"] == "",
            f"{account_id}: first event has no previous status",
        )

        check(
            events[0]["account_status"] == "active",
            f"{account_id}: initial status is active",
        )

        previous_effective_at = None
        previous_status = None

        for event in events:
            check(
                event["account_status"] in allowed_statuses,
                f"{account_id}: valid account status",
            )

            check(
                event["recorded_at"] >= event["effective_at"],
                f"{account_id}: recorded_at is not before effective_at",
            )

            if previous_effective_at is not None:
                check(
                    event["effective_at"] > previous_effective_at,
                    f"{account_id}: status events are chronological",
                )

                check(
                    event["previous_status"] == previous_status,
                    f"{account_id}: previous status matches preceding event",
                )

            previous_effective_at = event["effective_at"]
            previous_status = event["account_status"]

    check(
        len(events_by_account) == 12_000,
        "Every account has status history",
    )


def validate_snapshots(datasets):
    rows = datasets["monthly_account_snapshots.csv"]

    snapshots_by_account = defaultdict(list)

    seen_keys = set()

    for row in rows:
        key = (
            row["account_id"],
            row["snapshot_month"],
        )

        check(
            key not in seen_keys,
            "Snapshot account/month combinations are unique",
        )

        seen_keys.add(key)
        snapshots_by_account[row["account_id"]].append(row)

        opening = Decimal(row["opening_balance"])

        expected_closing = (
            opening
            + Decimal(row["purchases"])
            + Decimal(row["cash_advances"])
            + Decimal(row["fees"])
            + Decimal(row["interest_charged"])
            - Decimal(row["refunds"])
            - Decimal(row["payments"])
        )

        check(
            expected_closing == Decimal(row["closing_balance"]),
            "Monthly closing balance reconciles",
        )

        check(
            Decimal(row["credit_limit"]) > 0,
            "Snapshot credit limits are positive",
        )

    for account_id, snapshots in snapshots_by_account.items():
        snapshots.sort(key=lambda row: row["snapshot_month"])

        check(
            len(snapshots) == 12,
            f"{account_id}: 12 monthly snapshots",
        )

        for previous, current in zip(
            snapshots,
            snapshots[1:],
        ):
            check(
                Decimal(current["opening_balance"])
                == Decimal(previous["closing_balance"]),
                f"{account_id}: opening balance carries forward",
            )


def main():
    print("Loading source datasets...")

    filenames = [
        "customers.csv",
        "accounts.csv",
        "transactions.csv",
        "payments.csv",
        "monthly_account_snapshots.csv",
        "account_status_history.csv",
    ]

    datasets = {
        filename: read_csv(filename)
        for filename in filenames
    }

    print("\nStarting validation...\n")

    validate_counts(datasets)
    validate_unique_ids(datasets)
    validate_foreign_keys(datasets)
    validate_customer_account_relationships(datasets)
    validate_transactions(datasets)
    validate_payments(datasets)
    validate_status_history(datasets)
    validate_snapshots(datasets)

    print("\nAll source data validations passed.")


if __name__ == "__main__":
    main()
