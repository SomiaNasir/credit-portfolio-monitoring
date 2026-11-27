
with source as (

    select *
    from {{ source('portfolio_raw', 'account_status_history') }}

),

renamed as (

    select
        status_event_id,
        account_id,
        cast(effective_at as timestamp) as effective_at,
        previous_status,
        account_status,
        cast(recorded_at as timestamp) as recorded_at

    from source

)

select *
from renamed
