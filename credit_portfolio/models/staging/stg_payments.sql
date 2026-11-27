
with source as (

    select *
    from {{ source('portfolio_raw', 'payments') }}

),

renamed as (

    select
        payment_id,
        account_id,
        cast(payment_timestamp as timestamp) as payment_timestamp,
        cast(processed_at as timestamp) as processed_at,
        cast(amount as decimal(12, 2)) as amount,
        payment_method,
        payment_status

    from source

)

select *
from renamed
