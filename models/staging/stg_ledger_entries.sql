with source as (
    select
        nullif(trim(account_id), '') as account_id,
        try_to_date(posting_month || '-01') as posting_month,
        lower(trim(entry_type)) as entry_type,
        try_to_decimal(amount, 18, 2) as amount,
        nullif(trim(transaction_id), '') as transaction_id,
        loaded_at
    from {{ source('raw_finance', 'ledger_entries') }}
)
select
    account_id,
    posting_month,
    entry_type,
    amount,
    transaction_id,
    loaded_at
from source
where account_id is not null
  and posting_month is not null
  and entry_type in ('debit', 'credit')
  and amount is not null
  and amount >= 0
