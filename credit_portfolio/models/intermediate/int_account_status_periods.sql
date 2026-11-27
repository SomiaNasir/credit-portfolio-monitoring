with status_events as (
    select
        status_event_id,
        account_id,
        effective_at as valid_from,
        account_status,
        previous_status,
        recorded_at,

        lead(effective_at) over (
            partition by account_id
            order by effective_at
        ) as next_status_change_at

    from {{ ref('stg_account_status_history') }}
),

status_periods as (
    select
        status_event_id,
        account_id,
        account_status,
        previous_status,
        valid_from,
        next_status_change_at as valid_to,
        recorded_at
    from status_events
)

select *
from status_periods