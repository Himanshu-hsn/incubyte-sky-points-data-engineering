from __future__ import annotations
from datetime import date, datetime
from typing import Dict, Iterable, List

def choose_latest(records: Iterable[Dict]) -> List[Dict]:
    """Latest record per global member_key; ties use source_sequence then ingestion_ts."""
    chosen = {}
    for row in records:
        key = row.get("member_key")
        if not key:
            continue
        def sort_value(value, fallback):
            if value is None:
                return fallback
            if isinstance(value, (date, datetime)):
                return value.isoformat()
            return str(value)
        rank = (
            sort_value(row.get("record_effective_ts"), ""),
            sort_value(row.get("last_flight_date"), ""),
            sort_value(row.get("enrollment_date"), ""),
            sort_value(row.get("source_sequence"), ""),
            sort_value(row.get("ingestion_ts"), ""),
        )
        if key not in chosen or rank > chosen[key][0]:
            chosen[key] = (rank, row)
    return [item[1] for item in chosen.values()]
