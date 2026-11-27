
with source as (

    select *
    from {{ source('portfolio_raw', 'transactions') }}

),

renamed as (

    select
        transaction_id,
        account_id,
        cast(transaction_timestamp as timestamp) as transaction_timestamp,
        cast(posted_at as timestamp) as posted_at,
        transaction_type,
        merchant_category,
        cast(amount as decimal(12, 2)) as amount,
        transaction_status

    from source

)

select *
from renamed
