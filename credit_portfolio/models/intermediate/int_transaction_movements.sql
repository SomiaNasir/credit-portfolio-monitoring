
with posted_transactions as (

    select *
    from {{ ref('stg_transactions') }}
    where transaction_status = 'posted'

),

standardised_movements as (

    select
        transaction_id as movement_id,
        account_id,
        posted_at as movement_timestamp,
        transaction_type as movement_type,
        merchant_category,
        amount as original_amount,

        case
            when transaction_type = 'refund'
                then -amount
            else amount
        end as movement_amount,

        'transaction' as movement_source

    from posted_transactions

)

select *
from standardised_movements
