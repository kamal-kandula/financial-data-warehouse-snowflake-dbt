# Financial Data Warehouse — Snowflake + dbt

A small, runnable finance analytics project with a Python ledger reconciliation baseline and an executable dbt transformation layer for Snowflake.

## Implemented

- Validate ledger rows and aggregate debit, credit, net movement, and transaction counts by account and posting month in Python.
- Stage raw ledger entries in dbt with type conversion and invalid-row filtering.
- Build an account-month mart with debit, credit, net movement, and transaction counts.
- Add dbt schema tests for required keys, valid entry types, and required amounts.
- Provide an example Snowflake dbt profile using environment variables.
- Run the Python domain and API tests without Snowflake credentials.

The dbt project is a real transformation project, but it has not been run against a live Snowflake account in this environment. No warehouse deployment or production data is claimed.

## Python setup

```bash
python -m venv .venv
source .venv/bin/activate
# Windows PowerShell: .venv\\Scripts\\Activate.ps1
python -m pip install -e ".[dev]"
pytest -q
```

## Run dbt against Snowflake

Install the optional adapter:

```bash
python -m pip install -e ".[warehouse]"
```

Set `DBT_PROFILES_DIR` to the directory containing a copy of `profiles.yml.example` named `profiles.yml`. Configure these environment variables: `SNOWFLAKE_ACCOUNT`, `SNOWFLAKE_USER`, `SNOWFLAKE_PASSWORD`, `SNOWFLAKE_DATABASE`, and `SNOWFLAKE_WAREHOUSE`. Optional values are `SNOWFLAKE_ROLE`, `SNOWFLAKE_SCHEMA`, `DBT_RAW_DATABASE`, and `DBT_RAW_SCHEMA`.

The raw source table is `RAW.LEDGER_ENTRIES` by default and must contain `ACCOUNT_ID`, `POSTING_MONTH` (YYYY-MM), `ENTRY_TYPE` (`debit` or `credit`), `AMOUNT`, `TRANSACTION_ID`, and `LOADED_AT`.

```bash
dbt debug --project-dir .
dbt run --project-dir .
dbt test --project-dir .
```

## Models

- `models/staging/stg_ledger_entries.sql`: type-safe staging and invalid-row filtering.
- `models/marts/account_monthly_ledger.sql`: monthly account-level ledger mart.
- `models/schema.yml`: dbt data-quality tests.
- `models/sources.yml`: raw source declaration.

## API

```bash
uvicorn financial_data_warehouse_snowflake_dbt.api:app --reload
```

Open `http://127.0.0.1:8000/docs` for the Python ledger analysis API.

## Scope and controls

Amounts are assumed to be in a consistent source currency; this project does not perform FX conversion. Reconciliation to bank statements, chart-of-accounts governance, role-based access, PII controls, incremental strategies, and warehouse-specific performance tuning must be designed for the target organization.

## License

MIT