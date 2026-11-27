
import csv
import random
from datetime import date, timedelta
from pathlib import Path

RANDOM_SEED = 42

CUSTOMER_COUNT = 10_000
ACCOUNT_COUNT = 12_000

DATA_START_DATE = date(2015, 1, 1)
DATA_END_DATE = date(2024, 12, 31)

OUTPUT_DIR = (
    Path(__file__).resolve().parents[1]
    / "data"
    / "synthetic"
)


def random_date(
    start_date: date,
    end_date: date,
    rng: random.Random,
) -> date:
    days_between = (end_date - start_date).days
    return start_date + timedelta(
        days=rng.randint(0, days_between)
    )


def subtract_years(reference_date: date, years: int) -> date:
    try:
        return reference_date.replace(
            year=reference_date.year - years
        )
    except ValueError:
        return reference_date.replace(
            year=reference_date.year - years,
            day=28,
        )


def generate_customers(rng: random.Random) -> list[dict]:
    customers = []

    employment_statuses = [
        "employed",
        "self_employed",
        "unemployed",
        "retired",
        "student",
    ]

    for number in range(1, CUSTOMER_COUNT + 1):
        customer_since = random_date(
            DATA_START_DATE,
            DATA_END_DATE,
            rng,
        )

        age_at_joining = rng.randint(18, 75)

        date_of_birth = (
            subtract_years(customer_since, age_at_joining)
            - timedelta(days=rng.randint(0, 364))
        )

        customers.append(
            {
                "customer_id": f"CUST{number:06d}",
                "date_of_birth": date_of_birth.isoformat(),
                "customer_since": customer_since.isoformat(),
                "employment_status": rng.choice(
                    employment_statuses
                ),
                "annual_income": rng.randint(18_000, 150_000),
            }
        )

    return customers


def generate_accounts(
    customers: list[dict],
    rng: random.Random,
) -> list[dict]:
    accounts = []

    customer_by_id = {
        customer["customer_id"]: customer
        for customer in customers
    }

    customer_ids = list(customer_by_id)

    additional_owners = [
        rng.choice(customer_ids)
        for _ in range(ACCOUNT_COUNT - CUSTOMER_COUNT)
    ]

    account_owners = customer_ids + additional_owners
    rng.shuffle(account_owners)

    for number, customer_id in enumerate(
        account_owners,
        start=1,
    ):
        customer = customer_by_id[customer_id]

        customer_join_date = date.fromisoformat(
            customer["customer_since"]
        )

        account_open_date = random_date(
            customer_join_date,
            DATA_END_DATE,
            rng,
        )

        accounts.append(
            {
                "account_id": f"ACC{number:06d}",
                "customer_id": customer_id,
                "account_open_date": account_open_date.isoformat(),
                "credit_limit": rng.randrange(500, 20_001, 500),
                "interest_rate": f"{rng.uniform(12.9, 39.9):.2f}",
                "account_type": rng.choice(
                    ["standard", "rewards", "cashback"]
                ),
            }
        )

    return accounts


def write_csv(
    records: list[dict],
    output_file: Path,
) -> None:
    if not records:
        raise ValueError(
            f"Cannot write empty dataset: {output_file}"
        )

    with output_file.open(
        "w",
        newline="",
        encoding="utf-8",
    ) as file:
        writer = csv.DictWriter(
            file,
            fieldnames=records[0].keys(),
        )

        writer.writeheader()
        writer.writerows(records)

    print(
        f"Created {output_file.name}: "
        f"{len(records):,} records"
    )


def main() -> None:
    rng = random.Random(RANDOM_SEED)

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    customers = generate_customers(rng)
    accounts = generate_accounts(customers, rng)

    write_csv(
        customers,
        OUTPUT_DIR / "customers.csv",
    )

    write_csv(
        accounts,
        OUTPUT_DIR / "accounts.csv",
    )

    print("\nFoundation data generation completed.")
    print(f"Output directory: {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
