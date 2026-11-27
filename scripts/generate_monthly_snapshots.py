
import calendar
import csv
from collections import defaultdict
from datetime import date, timedelta
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

DATA_DIR = (
    Path(__file__).resolve().parents[1]
    / "data"
    / "synthetic"
)

TRANSACTIONS_FILE = DATA_DIR / "transactions.csv"
PAYMENTS_FILE = DATA_DIR / "payments.csv"
ACCOUNTS_FILE = DATA_DIR / "accounts.csv"
OUTPUT_FILE = DATA_DIR / "monthly_account_snapshots.csv"

YEAR = 2025
MONTHS = range(1, 13)

ZERO = Decimal("0.00")
TWO_PERCENT = Decimal("0.02")
MINIMUM_PAYMENT = Decimal("25.00")


def money(value: Decimal) -> Decimal:
    return value.quantize(
        Decimal("0.01"),
        rounding=ROUND_HALF_UP,
    )


def create_monthly_totals():
    totals = defaultdict(
        lambda: {
            "purchases": ZERO,
            "cash_advances": ZERO,
            "fees": ZERO,
            "interest_charged": ZERO,
            "refunds": ZERO,
            "payments": ZERO,
        }
    )

    return totals


def load_transactions(totals):
    with TRANSACTIONS_FILE.open(
        "r",
        newline="",
        encoding="utf-8",
    ) as file:
        reader = csv.DictReader(file)

        for row in reader:
            if row["transaction_status"] != "posted":
                continue

            if not row["posted_at"]:
                continue

            posted_date = date.fromisoformat(
                row["posted_at"][:10]
            )

            if posted_date.year != YEAR:
                continue

            month_key = (
                row["account_id"],
                posted_date.month,
            )

            transaction_type = row["transaction_type"]
            amount = Decimal(row["amount"])

            if transaction_type == "purchase":
                totals[month_key]["purchases"] += amount

            elif transaction_type == "cash_advance":
                totals[month_key]["cash_advances"] += amount

            elif transaction_type == "fee":
                totals[month_key]["fees"] += amount

            elif transaction_type == "interest":
                totals[month_key]["interest_charged"] += amount

            elif transaction_type == "refund":
                totals[month_key]["refunds"] += amount


def load_payments(totals):
    with PAYMENTS_FILE.open(
        "r",
        newline="",
        encoding="utf-8",
    ) as file:
        reader = csv.DictReader(file)

        for row in reader:
            if row["payment_status"] != "processed":
                continue

            if not row["processed_at"]:
                continue

            processed_date = date.fromisoformat(
                row["processed_at"][:10]
            )

            if processed_date.year != YEAR:
                continue

            month_key = (
                row["account_id"],
                processed_date.month,
            )

            totals[month_key]["payments"] += Decimal(
                row["amount"]
            )


def load_accounts():
    with ACCOUNTS_FILE.open(
        "r",
        newline="",
        encoding="utf-8",
    ) as file:
        reader = csv.DictReader(file)

        return [
            row["account_id"]
            for row in reader
        ]


def generate_snapshots(account_ids, totals):
    snapshots = []

    for account_id in account_ids:
        opening_balance = ZERO

        for month in MONTHS:
            month_totals = totals[
                (account_id, month)
            ]

            purchases = money(month_totals["purchases"])
            cash_advances = money(
                month_totals["cash_advances"]
            )
            fees = money(month_totals["fees"])
            interest = money(
                month_totals["interest_charged"]
            )
            refunds = money(month_totals["refunds"])
            payments = money(month_totals["payments"])

            closing_balance = money(
                opening_balance
                + purchases
                + cash_advances
                + fees
                + interest
                - refunds
                - payments
            )

            statement_balance = max(
                closing_balance,
                ZERO,
            )

            if statement_balance > ZERO:
                minimum_payment_due = min(
                    statement_balance,
                    max(
                        MINIMUM_PAYMENT,
                        money(
                            statement_balance * TWO_PERCENT
                        ),
                    ),
                )
            else:
                minimum_payment_due = ZERO

            last_day = calendar.monthrange(
                YEAR,
                month,
            )[1]

            snapshot_date = date(
                YEAR,
                month,
                last_day,
            )

            payment_due_date = (
                snapshot_date.replace(day=1)
                + timedelta(days=32)
            ).replace(day=25)

            snapshots.append(
                {
                    "account_id": account_id,
                    "snapshot_month": snapshot_date.isoformat(),
                    "opening_balance": f"{opening_balance:.2f}",
                    "purchases": f"{purchases:.2f}",
                    "cash_advances": f"{cash_advances:.2f}",
                    "fees": f"{fees:.2f}",
                    "interest_charged": f"{interest:.2f}",
                    "refunds": f"{refunds:.2f}",
                    "payments": f"{payments:.2f}",
                    "closing_balance": f"{closing_balance:.2f}",
                    "credit_limit": "",
                    "statement_balance": f"{statement_balance:.2f}",
                    "minimum_payment_due": f"{minimum_payment_due:.2f}",
                    "payment_due_date": payment_due_date.isoformat(),
                    "amount_past_due": "0.00",
                    "days_past_due": "0",
                }
            )

            opening_balance = closing_balance

    return snapshots


def main():
    print("Loading transaction and payment data...")

    totals = create_monthly_totals()

    load_transactions(totals)
    load_payments(totals)

    account_ids = load_accounts()

    print(f"Loaded {len(account_ids):,} accounts.")

    print("Generating monthly snapshots...")

    snapshots = generate_snapshots(
        account_ids,
        totals,
    )

    with ACCOUNTS_FILE.open(
        "r",
        newline="",
        encoding="utf-8",
    ) as file:
        account_reader = csv.DictReader(file)

        credit_limits = {
            row["account_id"]: row["credit_limit"]
            for row in account_reader
        }

    for snapshot in snapshots:
        snapshot["credit_limit"] = credit_limits[
            snapshot["account_id"]
        ]

    fieldnames = [
        "account_id",
        "snapshot_month",
        "opening_balance",
        "purchases",
        "cash_advances",
        "fees",
        "interest_charged",
        "refunds",
        "payments",
        "closing_balance",
        "credit_limit",
        "statement_balance",
        "minimum_payment_due",
        "payment_due_date",
        "amount_past_due",
        "days_past_due",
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
        writer.writerows(snapshots)

    print(
        f"Created monthly_account_snapshots.csv: "
        f"{len(snapshots):,} records"
    )

    print(f"Output file: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
