
with source as (

    select *
    from {{ source('portfolio_raw', 'monthly_account_snapshots') }}

),

renamed as (

    select
        account_id,
        cast(snapshot_month as date) as snapshot_month,
        cast(opening_balance as decimal(12, 2)) as opening_balance,
        cast(purchases as decimal(12, 2)) as purchases,
        cast(cash_advances as decimal(12, 2)) as cash_advances,
        cast(fees as decimal(12, 2)) as fees,
        cast(interest_charged as decimal(12, 2)) as interest_charged,
        cast(refunds as decimal(12, 2)) as refunds,
        cast(payments as decimal(12, 2)) as payments,
        cast(closing_balance as decimal(12, 2)) as closing_balance,
        cast(credit_limit as decimal(12, 2)) as credit_limit,
        cast(statement_balance as decimal(12, 2)) as statement_balance,
        cast(minimum_payment_due as decimal(12, 2)) as minimum_payment_due,
        cast(payment_due_date as date) as payment_due_date,
        cast(amount_past_due as decimal(12, 2)) as amount_past_due,
        cast(days_past_due as integer) as days_past_due

    from source

)

select *
from renamed
