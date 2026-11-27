select
    status_event_id,
    count(*) as record_count
from {{ ref('int_account_status_periods') }}
group by status_event_id
having count(*) > 1