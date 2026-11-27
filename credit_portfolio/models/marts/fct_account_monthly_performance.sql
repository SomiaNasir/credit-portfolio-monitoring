with monthly_snapshots as (
    select *
    from {{ ref('stg_monthly_account_snapshots') }}
),

monthly_activity as (
    select *
    from {{ ref('int_monthly_account_activity') }}
),

account_status as (
    select *
    from {{ ref('int_account_status_periods') }}
),

account_performance as (
    select
        snapshots.account_id,
        snapshots.snapshot_month,

        snapshots.opening_balance,
        snapshots.closing_balance,
        snapshots.credit_limit,
        snapshots.statement_balance,
        snapshots.minimum_payment_due,
        snapshots.payment_due_date,
        snapshots.amount_past_due,
        snapshots.days_past_due,

        coalesce(activity.purchases, 0) as purchases,
        coalesce(activity.cash_advances, 0) as cash_advances,
        coalesce(activity.fees, 0) as fees,
        coalesce(activity.interest_charged, 0) as interest_charged,
        coalesce(activity.refunds, 0) as refunds,
        coalesce(activity.payments, 0) as payments,
        coalesce(activity.net_balance_change, 0) as net_balance_change,

        case
            when snapshots.credit_limit > 0
                then greatest(snapshots.closing_balance, 0)
                    / snapshots.credit_limit
            else null
        end as credit_utilisation,

        status.account_status

    from monthly_snapshots as snapshots

    left join monthly_activity as activity
        on snapshots.account_id = activity.account_id
        and date_trunc('month', snapshots.snapshot_month)::date
            = activity.activity_month

    left join account_status as status
        on snapshots.account_id = status.account_id
        and status.valid_from < snapshots.snapshot_month + interval '1 day'
        and (
            status.valid_to is null
            or status.valid_to >= snapshots.snapshot_month + interval '1 day'
        )
)

select *
from account_performance