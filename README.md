# Credit Portfolio Monitoring Data Platform

An end-to-end data engineering portfolio project that builds a synthetic
credit portfolio monitoring platform using Python, dbt Core, DuckDB and
SQL.

The platform transforms operational credit account data into
account-level and portfolio-level reporting marts, with a focus on data
quality, financial reconciliation, account status history and credit
utilisation.

## Architecture
See the [source data entity-relationship diagram (ERD)](docs/source_erd.md) for the relationships between the six source datasets.

**Python → CSV source data → DuckDB raw layer → dbt staging → dbt
intermediate → dbt marts**

### Technology

-   **Python** -- synthetic source-data generation, validation and
    ingestion
-   **DuckDB** -- analytical database
-   **dbt Core** -- SQL transformations, modelling and testing
-   **dbt-duckdb** -- dbt adapter for DuckDB
-   **SQL** -- business logic and data quality tests
-   **Git** -- version control

## Data

Six synthetic datasets represent:

-   Customers
-   Credit accounts
-   Transactions
-   Payments
-   Monthly account snapshots
-   Account status history

The datasets contain approximately **777,000 records**.

## Data models

### Staging

Standardises source fields and data types.

### Intermediate

-   Standardises posted transaction movements.
-   Aggregates monthly account activity.
-   Converts account status events into effective-dated periods.

### Marts

-   `fct_account_monthly_performance` -- account-level monthly balances,
    activity, credit utilisation and status.
-   `mart_portfolio_monthly_summary` -- portfolio-level balances,
    utilisation and account status metrics.

## Data quality and testing

The project includes checks for:

-   Unique identifiers and account-month grain
-   Referential integrity
-   Financial balance reconciliation
-   Valid account status transitions and chronology
-   Monthly activity calculations
-   Credit utilisation
-   Portfolio summary metrics

The full dbt build completed successfully: **46 PASS, 0 WARN, 0 ERROR**.

## Important modelling decisions

-   Only posted transactions and processed payments affect account
    balances.
-   Refunds reduce outstanding balances.
-   Negative closing balances are retained, while credit utilisation is
    floored at zero.
-   Unknown historical account statuses remain `NULL` rather than being
    inferred.
-   Portfolio delinquency rate uses accounts with known statuses as its
    denominator.

## Limitations

This project uses synthetic data for demonstration and learning. It does
not represent a live lending platform. Some arrears-related snapshot
fields are placeholders, and account status events are illustrative
rather than derived from payment behaviour.

## How to run the project

The following instructions are for Windows and assume Python is
installed.

### 1. Clone the repository

``` cmd
git clone https://github.com/SomiaNasir/credit-portfolio-monitoring.git
cd credit-portfolio-monitoring
```

### 2. Create and activate a virtual environment

``` cmd
python -m venv .venv
.venv\Scripts\activate
```

### 3. Install dependencies

``` cmd
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

The requirements file pins the project dependencies:

-   `dbt-core==1.12.7`
-   `dbt-duckdb==1.11.1`

### 4. Generate the synthetic source datasets

Run the scripts from the repository root, in this order:

``` cmd
python scripts\generate_foundation_data.py
python scripts\generate_transactions.py
python scripts\generate_payments.py
python scripts\generate_monthly_snapshots.py
python scripts\generate_status_history.py
```

The scripts generate six CSV files in `data\synthetic\`.

### 5. Validate the generated source data

``` cmd
python scripts\validate_source_data.py
```

The validation script checks the generated source datasets before they
are loaded into DuckDB.

### 6. Load the source data into DuckDB

``` cmd
python scripts\load_data_to_duckdb.py
```

This creates or updates the DuckDB database at:

``` text
credit_portfolio/dev.duckdb
```

The script loads the six CSV files into the `raw` schema and preserves
source values as text. Data type standardisation takes place in the dbt
staging models.

### 7. Configure and check the dbt connection

The dbt project uses the profile name `credit_portfolio`. Ensure a
matching `credit_portfolio` profile is configured in your local dbt
profiles file (`%USERPROFILE%\.dbt\profiles.yml`) and points to the
database at `credit_portfolio/dev.duckdb`.

From the dbt project directory, check the connection:

``` cmd
cd credit_portfolio
dbt debug
```

A successful debug check confirms that dbt can find the project profile
and connect to DuckDB.

### 8. Build models and run tests

From the `credit_portfolio` directory:

``` cmd
dbt build
```

`dbt build` builds the models and runs the applicable data tests. The
project is configured to materialise staging and intermediate models as
views and mart models as tables.

To run models and tests separately:

``` cmd
dbt run
dbt test
```

### 9. Review the output

The main reporting models are:

-   `fct_account_monthly_performance`
-   `mart_portfolio_monthly_summary`

They are built in the DuckDB database under the dbt target schema
configured in the local profile.

## Repository structure

``` text
credit-portfolio-monitoring/
├── credit_portfolio/
│   ├── models/
│   │   ├── staging/
│   │   ├── intermediate/
│   │   └── marts/
│   ├── tests/
│   ├── macros/
│   ├── dbt_project.yml
│   └── README.md
├── data/
│   └── synthetic/
├── docs/
├── scripts/
│   ├── generate_foundation_data.py
│   ├── generate_transactions.py
│   ├── generate_payments.py
│   ├── generate_monthly_snapshots.py
│   ├── generate_status_history.py
│   ├── validate_source_data.py
│   └── load_data_to_duckdb.py
└── requirements.txt
```

The DuckDB database, virtual environment and generated dbt artefacts are
local working files and are not required to be committed to Git.

## Project purpose

This project demonstrates practical data engineering skills including
source-data generation, ingestion, layered data modelling, reusable SQL
transformations, financial validation, automated data quality testing
and version control.
