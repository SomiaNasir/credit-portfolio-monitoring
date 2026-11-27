
import csv
import random
from datetime import date, datetime, timedelta
from pathlib import Path

RANDOM_SEED = 43
TRANSACTION_COUNT = 500_000

DATA_START_DATE = date(2025, 1, 1)
DATA_END_DATE = date(2025, 12, 31)

INPUT_DIR = (
    Path(__file__).resolve().parents[1]
    / "data"
    / "synthetic"
)

OUTPUT_FILE = INPUT_DIR / "transactions.csv"

TRANSACTION_TYPES = [
    "purchase",
    "cash_advance",
    "fee",
    "interest",
    "refund",
]

TRANSACTION_STATUSES = [
    "posted",
    "pending",
    "declined",
    "reversed",
]

MERCHANT_CATEGORIES = [
    "groceries",
    "retail",
    "travel",
    "fuel",
    "dining",
    "entertainment",
    "utilities",
    "other",
]


def random_timestamp(
    rng: random.Random,
) -> datetime:
    start = datetime.combine(
        DATA_START_DATE,
        datetime.min.time(),
    )

    end = datetime.combine(
        DATA_END_DATE,
        datetime.max.time(),
    )

    seconds_between = int((end - start).total_seconds())

    return start + timedelta(
        seconds=rng.randint(0, seconds_between)
    )


def generate_transactions(
    account_ids: list[str],
    rng: random.Random,
):
    for number in range(1, TRANSACTION_COUNT + 1):
        transaction_timestamp = random_timestamp(rng)

        transaction_type = rng.choices(
            TRANSACTION_TYPES,
            weights=[75, 5, 5, 10, 5],
            k=1,
        )[0]

        transaction_status = rng.choices(
            TRANSACTION_STATUSES,
            weights=[85, 8, 4, 3],
            k=1,
        )[0]

        # Only posted transactions have a posting date.
        posted_at = ""

        if transaction_status == "posted":
            posted_at = (
                transaction_timestamp
                + timedelta(days=rng.randint(0, 3))
            ).isoformat()

        amount = round(
            rng.uniform(1, 1_000),
            2,
        )

        yield {
            "transaction_id": f"TXN{number:09d}",
            "account_id": rng.choice(account_ids),
            "transaction_timestamp": (
                transaction_timestamp.isoformat()
            ),
            "posted_at": posted_at,
            "transaction_type": transaction_type,
            "merchant_category": (
                rng.choice(MERCHANT_CATEGORIES)
                if transaction_type == "purchase"
                else "not_applicable"
            ),
            "amount": f"{amount:.2f}",
            "transaction_status": transaction_status,
        }


def main():
    rng = random.Random(RANDOM_SEED)

    accounts_file = INPUT_DIR / "accounts.csv"

    with accounts_file.open(
        "r",
        newline="",
        encoding="utf-8",
    ) as file:
        reader = csv.DictReader(file)
        account_ids = [
            row["account_id"]
            for row in reader
        ]

    if not account_ids:
        raise ValueError("No account IDs found.")

    with OUTPUT_FILE.open(
        "w",
        newline="",
        encoding="utf-8",
    ) as file:
        fieldnames = [
            "transaction_id",
            "account_id",
            "transaction_timestamp",
            "posted_at",
            "transaction_type",
            "merchant_category",
            "amount",
            "transaction_status",
        ]

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames,
        )

        writer.writeheader()

        writer.writerows(
            generate_transactions(account_ids, rng)
        )

    print(
        f"Created transactions.csv: "
        f"{TRANSACTION_COUNT:,} records"
    )

    print(f"Output file: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
