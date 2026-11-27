select
    account_id,
    snapshot_month,
    count(*) as record_count
from {{ ref('stg_monthly_account_snapshots') }}
group by
    account_id,
    snapshot_month
having count(*) > 1