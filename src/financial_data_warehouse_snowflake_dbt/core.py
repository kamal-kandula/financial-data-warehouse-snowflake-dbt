from __future__ import annotations
from collections import defaultdict
from typing import Any

def validate_records(records: list[dict[str,Any]]) -> list[str]:
    if not isinstance(records,list): return ["records must be a list"]
    return [f"record[{i}] must be an object" for i,r in enumerate(records) if not isinstance(r,dict)]
def analyze(records: list[dict[str,Any]]) -> list[dict[str,Any]]:
    grouped=defaultdict(lambda:{"debits":0.0,"credits":0.0,"transactions":0})
    for r in records:
        account=r.get("account_id"); period=r.get("posting_month"); kind=str(r.get("entry_type","debit")).lower()
        if not account or not period: continue
        amount=float(r.get("amount",0))
        if amount<0: raise ValueError("ledger amounts must be non-negative")
        if kind not in {"debit","credit"}: raise ValueError(f"unsupported entry_type: {kind}")
        bucket=grouped[(str(account),str(period))]; bucket["debits" if kind=="debit" else "credits"]+=amount; bucket["transactions"]+=1
    return [{"account_id":k[0],"posting_month":k[1],"debits":round(v["debits"],2),"credits":round(v["credits"],2),"net_movement":round(v["credits"]-v["debits"],2),"transaction_count":v["transactions"]} for k,v in sorted(grouped.items())]

