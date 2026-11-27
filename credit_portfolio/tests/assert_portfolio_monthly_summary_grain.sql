select
    snapshot_month,
    count(*) as record_count
from {{ ref('mart_portfolio_monthly_summary') }}
group by snapshot_month
having count(*) > 1