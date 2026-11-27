
select
    account_id,
    activity_month,
    net_balance_change,
    purchases,
    cash_advances,
    fees,
    interest_charged,
    refunds,
    payments

from {{ ref('int_monthly_account_activity') }}

where net_balance_change != (
    purchases
    + cash_advances
    + fees
    + interest_charged
    - refunds
    - payments
)
