select *
from {{ ref('mart_portfolio_monthly_summary') }}
where total_accounts != 12000
   or total_credit_limit <= 0
   or total_outstanding_balance < 0
   or portfolio_credit_utilisation < 0
   or delinquency_rate < 0
   or delinquency_rate > 1