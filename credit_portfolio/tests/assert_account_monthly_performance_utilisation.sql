select *
from {{ ref('fct_account_monthly_performance') }}
where credit_utilisation < 0
   or (
       credit_limit > 0
       and credit_utilisation
           != greatest(closing_balance, 0) / credit_limit
   )