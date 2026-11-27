
import csv
import random
from datetime import date, datetime, timedelta
from pathlib import Path

RANDOM_SEED = 44
PAYMENT_COUNT = 100_000

DATA_START_DATE = date(2025, 1, 1)
DATA_END_DATE = date(2025, 12, 31)

INPUT_DIR = (
    Path(__file__).resolve().parents[1]
    / "data"
    / "synthetic"
)

OUTPUT_FILE = INPUT_DIR / "payments.csv"

PAYMENT_METHODS = [
    "direct_debit",
    "bank_transfer",
    "debit_card",
]

PAYMENT_STATUSES = [
    "processed",
    "pending",
    "declined",
    "reversed",
]


def random_timestamp(rng: random.Random) -> datetime:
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


def generate_payments(
    account_ids: list[str],
    rng: random.Random,
):
    for number in range(1, PAYMENT_COUNT + 1):
        payment_timestamp = random_timestamp(rng)

        payment_status = rng.choices(
            PAYMENT_STATUSES,
            weights=[85, 8, 4, 3],
            k=1,
        )[0]

        # Only processed payments have a processing timestamp.
        processed_at = ""

        if payment_status == "processed":
            processed_at = (
                payment_timestamp
                + timedelta(days=rng.randint(0, 2))
            ).isoformat()

        amount = round(
            rng.uniform(10, 2_000),
            2,
        )

        yield {
            "payment_id": f"PAY{number:09d}",
            "account_id": rng.choice(account_ids),
            "payment_timestamp": payment_timestamp.isoformat(),
            "processed_at": processed_at,
            "amount": f"{amount:.2f}",
            "payment_method": rng.choice(PAYMENT_METHODS),
            "payment_status": payment_status,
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
            "payment_id",
            "account_id",
            "payment_timestamp",
            "processed_at",
            "amount",
            "payment_method",
            "payment_status",
        ]

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames,
        )

        writer.writeheader()

        writer.writerows(
            generate_payments(account_ids, rng)
        )

    print(
        f"Created payments.csv: "
        f"{PAYMENT_COUNT:,} records"
    )

    print(f"Output file: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
