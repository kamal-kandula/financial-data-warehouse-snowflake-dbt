"""Ledger aggregation by account and posting month."""
from __future__ import annotations

import math
from datetime import datetime
from collections import defaultdict
from typing import Any


def validate_records(records: Any) -> list[str]:
    if not isinstance(records, list):
        return ["records must be a list"]
    errors: list[str] = []
    for index, row in enumerate(records):
        if not isinstance(row, dict):
            errors.append(f"record[{index}] must be an object")
            continue
        if not isinstance(row.get("account_id"), str) or not row["account_id"].strip():
            errors.append(f"record[{index}].account_id must be non-empty text")
        posting_month = row.get("posting_month")
        try:
            parsed_month = datetime.strptime(posting_month, "%Y-%m")
            if parsed_month.strftime("%Y-%m") != posting_month:
                raise ValueError
        except (TypeError, ValueError):
            errors.append(f"record[{index}].posting_month must be a valid YYYY-MM month")
        kind = str(row.get("entry_type", "debit")).lower()
        if kind not in {"debit", "credit"}:
            errors.append(f"record[{index}].entry_type must be debit or credit")
        try:
            amount = float(row.get("amount"))
        except (TypeError, ValueError):
            errors.append(f"record[{index}].amount must be numeric")
            continue
        if not math.isfinite(amount) or amount < 0:
            errors.append(f"record[{index}].amount must be finite and non-negative")
    return errors


def analyze(records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    errors = validate_records(records)
    if errors:
        raise ValueError("; ".join(errors))
    grouped: dict[tuple[str, str], dict[str, float | int]] = defaultdict(
        lambda: {"debits": 0.0, "credits": 0.0, "transactions": 0}
    )
    for row in records:
        key = (row["account_id"], row["posting_month"])
        kind = str(row.get("entry_type", "debit")).lower()
        bucket = grouped[key]
        bucket["debits" if kind == "debit" else "credits"] += float(row["amount"])
        bucket["transactions"] += 1
    return [
        {
            "account_id": key[0],
            "posting_month": key[1],
            "debits": round(values["debits"], 2),
            "credits": round(values["credits"], 2),
            "net_movement": round(values["credits"] - values["debits"], 2),
            "transaction_count": values["transactions"],
        }
        for key, values in sorted(grouped.items())
    ]
