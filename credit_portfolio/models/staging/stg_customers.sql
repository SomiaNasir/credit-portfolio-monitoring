
with source as (

    select *
    from {{ source('portfolio_raw', 'customers') }}

),

renamed as (

    select
        customer_id,
        cast(date_of_birth as date) as date_of_birth,
        cast(customer_since as date) as customer_since,
        employment_status,
        cast(annual_income as decimal(12, 2)) as annual_income

    from source

)

select *
from renamed
