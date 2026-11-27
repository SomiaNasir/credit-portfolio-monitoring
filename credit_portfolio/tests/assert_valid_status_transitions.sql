select
    status_event_id,
    account_id,
    previous_status,
    account_status
from {{ ref('stg_account_status_history') }}
where
    (previous_status = 'active'
        and account_status not in ('delinquent', 'suspended', 'closed'))
    or
    (previous_status = 'delinquent'
        and account_status not in ('active', 'suspended', 'closed'))
    or
    (previous_status = 'suspended'
        and account_status not in ('active', 'closed'))
    or
    (previous_status = 'closed')
    or
    (previous_status is null
        and account_status != 'active')