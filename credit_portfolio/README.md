# Credit Portfolio dbt Project

This directory contains the dbt Core project used to transform the
synthetic credit portfolio source data in DuckDB.

For the complete project overview and end-to-end setup instructions, see
the [repository README](../README.md).

## Architecture
The [source data ERD](../docs/source_erd.md) shows the relationships between the source datasets.

The dbt project follows a layered modelling approach:

``` text
raw source tables
      |
      v
  staging
      |
      v
 intermediate
      |
      v
    marts
```

### Staging models

Staging models read from the DuckDB `raw` schema, standardise source
columns and cast fields to appropriate data types.

### Intermediate models

Intermediate models implement reusable business transformations:

-   `int_transaction_movements` -- standardises posted transaction
    movements, including refund treatment.
-   `int_monthly_account_activity` -- aggregates monthly transaction and
    payment activity at account-month grain.
-   `int_account_status_periods` -- converts account status events into
    effective-dated periods.

### Mart models

-   `fct_account_monthly_performance` -- account-month fact table
    containing balances, activity, utilisation and account status.
-   `mart_portfolio_monthly_summary` -- monthly portfolio-level metrics
    and status summaries.

## Materialisations

The project configures model materialisations in `dbt_project.yml`:

  Layer          Materialisation
  -------------- -----------------
  Staging        View
  Intermediate   View
  Marts          Table

## Running dbt

Run dbt commands from this directory, after generating and validating
the source data and loading it into DuckDB from the repository root.

Check the configured profile and database connection:

``` cmd
dbt debug
```

Build models and run tests:

``` cmd
dbt build
```

Alternatively, run models and tests separately:

``` cmd
dbt run
dbt test
```

The project profile is named `credit_portfolio` and must be configured
in the local dbt profiles file at `%USERPROFILE%\.dbt\profiles.yml`.
Configure its DuckDB path to point to `credit_portfolio/dev.duckdb`. See
the repository README for the full setup sequence.

## Testing and data quality

The project uses dbt tests and SQL validation to check areas including:

-   Unique identifiers and account-month grain
-   Referential integrity
-   Financial balance reconciliation
-   Account status chronology
-   Monthly activity calculations
-   Credit utilisation
-   Portfolio summary metrics

The completed project build passed **46 tests with 0 warnings and 0
errors**.

## Modelling decisions

-   Only posted transactions and processed payments contribute to
    account activity.
-   Refunds reduce outstanding balances.
-   Negative closing balances are retained; utilisation is floored at
    zero.
-   Historical statuses remain unknown (`NULL`) when no effective status
    event exists by the snapshot date.
-   The portfolio delinquency rate uses accounts with known statuses as
    its denominator.

## Limitations

The source data is synthetic. Some arrears-related snapshot fields are
placeholders, and account status events are illustrative rather than
derived from payment behaviour.
