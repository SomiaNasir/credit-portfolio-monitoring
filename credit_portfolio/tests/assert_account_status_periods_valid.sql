with status_periods as (
    select
        account_id,
        valid_from,
        valid_to,
        lead(valid_from) over (
            partition by account_id
            order by valid_from
        ) as next_valid_from
    from {{ ref('int_account_status_periods') }}
)

select *
from status_periods
where
    (valid_to is not null and valid_to <= valid_from)
    or
    (valid_to is distinct from next_valid_from)