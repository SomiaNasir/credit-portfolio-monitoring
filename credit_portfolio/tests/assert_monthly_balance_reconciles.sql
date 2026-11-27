select
    account_id,
    snapshot_month,
    opening_balance,
    purchases,
    cash_advances,
    fees,
    interest_charged,
    refunds,
    payments,
    closing_balance
from {{ ref('stg_monthly_account_snapshots') }}
where closing_balance != (
    opening_balance
    + purchases
    + cash_advances
    + fees
    + interest_charged
    - refunds
    - payments
)