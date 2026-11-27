
# Operational Source Data Model

## Purpose

This ERD defines the source-level data structures for the
synthetic credit portfolio monitoring platform.

It describes the operational source data, not the final
dimensional models built in dbt.

## Entity Relationship Diagram

```mermaid
erDiagram
    CUSTOMERS ||--o{ ACCOUNTS : owns
    ACCOUNTS ||--o{ TRANSACTIONS : records
    ACCOUNTS ||--o{ PAYMENTS : receives
    ACCOUNTS ||--o{ MONTHLY_ACCOUNT_SNAPSHOTS : has
    ACCOUNTS ||--o{ ACCOUNT_STATUS_HISTORY : records

    CUSTOMERS {
        string customer_id PK
        date date_of_birth
        date customer_since
        string employment_status
        decimal annual_income
    }

    ACCOUNTS {
        string account_id PK
        string customer_id FK
        date account_open_date
        decimal credit_limit
        decimal interest_rate
        string account_type
    }

    TRANSACTIONS {
    string transaction_id PK
    string account_id FK
    timestamp transaction_timestamp
    timestamp posted_at
    string transaction_type
    string merchant_category
    decimal amount
    string transaction_status
    }

    PAYMENTS {
    string payment_id PK
    string account_id FK
    timestamp payment_timestamp
    timestamp processed_at
    decimal amount
    string payment_method
    string payment_status
    }

    
    MONTHLY_ACCOUNT_SNAPSHOTS {
        string account_id PK, FK
        date snapshot_month PK
        decimal opening_balance
        decimal purchases
        decimal cash_advances
        decimal fees
        decimal interest_charged
        decimal refunds
        decimal payments
        decimal closing_balance
        decimal credit_limit
        decimal statement_balance
        decimal minimum_payment_due
        date payment_due_date
        decimal amount_past_due
        int days_past_due
    }


    ACCOUNT_STATUS_HISTORY {
        string status_event_id PK
        string account_id FK
        timestamp effective_at
        string previous_status
        string account_status
        timestamp recorded_at
    }

```

## Table Grain

| Source | Grain |
|---|---|
| Customers | One row per customer |
| Accounts | One row per account |
| Transactions | One row per transaction |
| Payments | One row per payment |
| Monthly snapshots | One row per account per month |
| Account status history | One row per account status event |

## Key Relationships

- One customer can own multiple accounts.
- Each account belongs to one customer.
- Each account can have multiple transactions and payments.
- Each account can have one monthly snapshot per month.
- Each account can have multiple status history events.

## Key Constraints

- All primary keys must be unique and non-null.
- Every account must reference an existing customer.
- Every transaction and payment must reference an existing account.
- Every monthly snapshot must reference an existing account.
- Every status history event must reference an existing account.
- The combination of account_id and snapshot_month must be unique.
- The first status history event establishes the account's initial status.
- The previous_status of the first event must be null.
- Subsequent status events must record the preceding status.
- effective_at represents when a status change takes effect.
- recorded_at represents when the change is recorded by the source system.
