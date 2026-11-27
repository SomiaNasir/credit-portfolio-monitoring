
import csv
import random
from datetime import date, datetime, timedelta
from pathlib import Path

RANDOM_SEED = 45
EVENT_COUNT = 15_000

DATA_START_DATE = date(2025, 1, 1)
DATA_END_DATE = date(2025, 12, 31)

DATA_DIR = (
    Path(__file__).resolve().parents[1]
    / "data"
    / "synthetic"
)

ACCOUNTS_FILE = DATA_DIR / "accounts.csv"
OUTPUT_FILE = DATA_DIR / "account_status_history.csv"

STATUSES = [
    "active",
    "delinquent",
    "suspended",
    "closed",
]

TRANSITIONS = {
    "active": ["delinquent", "suspended", "closed"],
    "delinquent": ["active", "suspended", "closed"],
    "suspended": ["active", "closed"],
    "closed": [],
}


def random_datetime(rng: random.Random) -> datetime:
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


def main():
    rng = random.Random(RANDOM_SEED)

    with ACCOUNTS_FILE.open(
        "r",
        newline="",
        encoding="utf-8",
    ) as file:
        reader = csv.DictReader(file)

        account_ids = [
            row["account_id"]
            for row in reader
        ]

    if EVENT_COUNT < len(account_ids):
        raise ValueError(
            "Event count must allow at least one event per account."
        )

    events_per_account = {
        account_id: 1
        for account_id in account_ids
    }

    for _ in range(EVENT_COUNT - len(account_ids)):
        account_id = rng.choice(account_ids)
        events_per_account[account_id] += 1

    events = []
    event_number = 1

    for account_id, event_count in events_per_account.items():
        current_status = "active"
        previous_effective_at = None

        
        for event_index in range(event_count):
            if event_index == 0:
                effective_at = random_datetime(rng)
                previous_status = ""
                new_status = "active"

            else:
                available_transitions = TRANSITIONS[
                    current_status
                ]

                if not available_transitions:
                    break

                # Generate a later effective timestamp.
                remaining_seconds = int(
                    (
                        datetime.combine(
                            DATA_END_DATE,
                            datetime.max.time(),
                        )
                        - previous_effective_at
                    ).total_seconds()
                )

                if remaining_seconds <= 0:
                    break

                effective_at = previous_effective_at + timedelta(
                    seconds=rng.randint(
                        1,
                        remaining_seconds,
                    )
                )

                previous_status = current_status
                new_status = rng.choice(
                    available_transitions
                )

            recorded_at = effective_at + timedelta(
                hours=rng.randint(0, 48)
            )

            events.append(
                {
                    "status_event_id": (
                        f"STAT{event_number:09d}"
                    ),
                    "account_id": account_id,
                    "effective_at": effective_at.isoformat(),
                    "previous_status": previous_status,
                    "account_status": new_status,
                    "recorded_at": recorded_at.isoformat(),
                }
            )

            event_number += 1
            current_status = new_status
            previous_effective_at = effective_at

    events.sort(
        key=lambda event: (
            event["account_id"],
            event["effective_at"],
        )
    )

    fieldnames = [
        "status_event_id",
        "account_id",
        "effective_at",
        "previous_status",
        "account_status",
        "recorded_at",
    ]

    with OUTPUT_FILE.open(
        "w",
        newline="",
        encoding="utf-8",
    ) as file:
        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames,
        )

        writer.writeheader()
        writer.writerows(events)

    print(
        f"Created account_status_history.csv: "
        f"{len(events):,} records"
    )

    print(f"Output file: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
