# Credit Portfolio Monitoring Data Platform

## Overview

An end-to-end data engineering portfolio project that builds a synthetic credit portfolio monitoring platform using Python, dbt Core, DuckDB and SQL.

The platform transforms operational credit account data into account-level and portfolio-level reporting marts, with a focus on data quality, financial reconciliation, account status history and credit utilisation.

## Architecture

**Python → CSV source data → DuckDB raw layer → dbt staging → dbt intermediate → dbt marts**

### Technology

- Python – synthetic data generation and ingestion
- DuckDB – analytical database
- dbt Core – SQL transformations, modelling and testing
- SQL – business logic and data quality tests
- Git – version control

## Data

Six synthetic datasets representing:

- Customers
- Credit accounts
- Transactions
- Payments
- Monthly account snapshots
- Account status history

The datasets contain approximately 777,000 records.

## Data models

**Staging**
- Standardises source fields and data types.

**Intermediate**
- Standardises posted transaction movements.
- Aggregates monthly account activity.
- Converts account status events into effective-dated periods.

**Marts**
- `fct_account_monthly_performance` – account-level monthly balances, activity, credit utilisation and status.
- `mart_portfolio_monthly_summary` – portfolio-level balances, utilisation and account status metrics.

## Data quality and testing

The project includes checks for:

- Unique identifiers and account-month grain
- Referential integrity
- Financial balance reconciliation
- Valid account status transitions and chronology
- Monthly activity calculations
- Credit utilisation
- Portfolio summary metrics

The full dbt build completed successfully: **46 PASS, 0 WARN, 0 ERROR**.

## Important modelling decisions

- Only posted transactions and processed payments affect account balances.
- Refunds reduce outstanding balances.
- Negative closing balances are retained, while credit utilisation is floored at zero.
- Unknown historical account statuses remain NULL rather than being inferred.
- Portfolio delinquency rate uses accounts with known statuses as its denominator.

## Limitations

This project uses synthetic data for demonstration and learning. It does not represent a live lending platform. Some arrears-related snapshot fields are placeholders, and account status events are illustrative rather than derived from payment behaviour.

## Running the project

1. Install dependencies from `requirements.txt`.
2. Generate the synthetic datasets using the scripts in `scripts/`.
3. Load the datasets into DuckDB.
4. Run dbt models and tests from the `credit_portfolio` directory.

The project is designed to demonstrate data engineering practices including layered modelling, reusable transformations, financial validation and automated data quality testing.