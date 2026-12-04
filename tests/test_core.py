import pytest

from financial_data_warehouse_snowflake_dbt import core


def test_aggregates_debits_and_credits_by_account_and_month():
    rows = [
        {"account_id": "cash", "posting_month": "2026-01", "entry_type": "debit", "amount": 30},
        {"account_id": "cash", "posting_month": "2026-01", "entry_type": "credit", "amount": 50},
        {"account_id": "revenue", "posting_month": "2026-01", "entry_type": "credit", "amount": 80},
    ]
    result = core.analyze(rows)
    assert result[0]["net_movement"] == 20
    assert result[0]["transaction_count"] == 2
    assert result[1]["credits"] == 80


@pytest.mark.parametrize("amount", [-1, float("nan"), float("inf"), "bad"])
def test_invalid_amount_is_rejected(amount):
    assert core.validate_records([{
        "account_id": "a", "posting_month": "2026-01", "amount": amount
    }])


def test_invalid_entry_type_is_rejected():
    row = {"account_id": "a", "posting_month": "2026-01", "amount": 1, "entry_type": "refund"}
    with pytest.raises(ValueError):
        core.analyze([row])


def test_missing_account_and_period_are_rejected():
    assert core.validate_records([{"amount": 10}])


def test_empty_input():
    assert core.analyze([]) == []


@pytest.mark.parametrize("posting_month", ["2026-00", "2026-13", "2026-1", "2026/01"])
def test_invalid_posting_month_is_rejected(posting_month):
    row = {"account_id": "cash", "posting_month": posting_month, "entry_type": "debit", "amount": 10}
    assert any("valid YYYY-MM" in error for error in core.validate_records([row]))
