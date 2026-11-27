
select
    account_id,
    activity_month,
    count(*) as record_count

from {{ ref('int_monthly_account_activity') }}

group by
    account_id,
    activity_month

having count(*) > 1
