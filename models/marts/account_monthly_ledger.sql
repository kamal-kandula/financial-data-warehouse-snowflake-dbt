select
    account_id,
    date_trunc('month', posting_month)::date as posting_month,
    sum(case when entry_type = 'debit' then amount else 0 end) as debits,
    sum(case when entry_type = 'credit' then amount else 0 end) as credits,
    sum(case when entry_type = 'credit' then amount else -amount end) as net_movement,
    count(*) as transaction_count,
    count(distinct transaction_id) as unique_transaction_count
from {{ ref('stg_ledger_entries') }}
group by 1, 2
