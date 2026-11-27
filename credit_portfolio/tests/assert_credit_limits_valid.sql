select
    account_id,
    snapshot_month,
    credit_limit
from {{ ref('stg_monthly_account_snapshots') }}
where credit_limit <= 0