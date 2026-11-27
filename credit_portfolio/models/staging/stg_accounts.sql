
with source as (

    select *
    from {{ source('portfolio_raw', 'accounts') }}

),

renamed as (

    select
        account_id,
        customer_id,
        cast(account_open_date as date) as account_open_date,
        cast(credit_limit as decimal(12, 2)) as credit_limit,
        cast(interest_rate as decimal(5, 2)) as interest_rate,
        account_type

    from source

)

select *
from renamed
