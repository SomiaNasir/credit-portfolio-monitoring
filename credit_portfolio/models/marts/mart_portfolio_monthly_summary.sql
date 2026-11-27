with account_performance as (
    select *
    from {{ ref('fct_account_monthly_performance') }}
),
monthly_summary as (
    select
        snapshot_month,
        count(*) as total_accounts,
        count(account_status) as accounts_with_known_status,
        count(*) - count(account_status) as unknown_status_accounts,
        count(*) filter (
            where account_status = 'delinquent'
        ) as delinquent_accounts,
        count(*) filter (
            where account_status = 'suspended'
        ) as suspended_accounts,
        count(*) filter (
            where account_status = 'closed'
        ) as closed_accounts,
        sum(credit_limit) as total_credit_limit,
        sum(greatest(closing_balance, 0)) as total_outstanding_balance,
        sum(greatest(closing_balance, 0))
            / nullif(sum(credit_limit), 0) as portfolio_credit_utilisation,
        count(*) filter (
            where account_status = 'delinquent'
        )::decimal
            / nullif(count(account_status), 0) as delinquency_rate
    from account_performance
    group by snapshot_month
)
select *
from monthly_summary