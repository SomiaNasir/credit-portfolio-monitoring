with monthly_balances as (
    select
        account_id,
        snapshot_month,
        opening_balance,
        closing_balance,
        lag(closing_balance) over (
            partition by account_id
            order by snapshot_month
        ) as previous_closing_balance
    from {{ ref('stg_monthly_account_snapshots') }}
)

select
    account_id,
    snapshot_month,
    opening_balance,
    previous_closing_balance
from monthly_balances
where previous_closing_balance is not null
  and opening_balance != previous_closing_balance