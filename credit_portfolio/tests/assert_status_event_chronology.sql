with status_events as (
    select
        status_event_id,
        account_id,
        effective_at,
        recorded_at,
        lag(effective_at) over (
            partition by account_id
            order by effective_at
        ) as previous_effective_at
    from {{ ref('stg_account_status_history') }}
)

select *
from status_events
where
    (previous_effective_at is not null
        and effective_at <= previous_effective_at)
    or recorded_at < effective_at