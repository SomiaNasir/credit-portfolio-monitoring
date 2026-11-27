select
    account_id,
    snapshot_month,
    count(*) as record_count
from {{ ref('fct_account_monthly_performance') }}
group by account_id, snapshot_month
having count(*) > 1