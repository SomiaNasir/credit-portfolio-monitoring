
with transaction_activity as (

    select
        account_id,
        cast(date_trunc('month', movement_timestamp) as date) as activity_month,
        movement_type,
        movement_amount
    from {{ ref('int_transaction_movements') }}

),

payment_activity as (

    select
        account_id,
        cast(date_trunc('month', processed_at) as date) as activity_month,
        'payment' as movement_type,
        -amount as movement_amount
    from {{ ref('stg_payments') }}
    where payment_status = 'processed'

),

all_activity as (

    select * from transaction_activity

    union all

    select * from payment_activity

),

monthly_activity as (

    select
        account_id,
        activity_month,

        sum(case when movement_type = 'purchase'
            then movement_amount else 0 end) as purchases,

        sum(case when movement_type = 'cash_advance'
            then movement_amount else 0 end) as cash_advances,

        sum(case when movement_type = 'fee'
            then movement_amount else 0 end) as fees,

        sum(case when movement_type = 'interest'
            then movement_amount else 0 end) as interest_charged,

        sum(case when movement_type = 'refund'
            then -movement_amount else 0 end) as refunds,

        sum(case when movement_type = 'payment'
            then -movement_amount else 0 end) as payments,

        sum(movement_amount) as net_balance_change

    from all_activity

    group by
        account_id,
        activity_month

)

select *
from monthly_activity
