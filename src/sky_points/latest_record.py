
from __future__ import annotations

from datetime import date, datetime
from typing import Dict, Iterable, List, Tuple


def _timestamp(value) -> str:
    """Normalize supported timestamps for chronological comparison."""
    if value is None:
        return ""

    if isinstance(value, (date, datetime)):
        return value.isoformat()

    text = str(value).strip()
    if not text:
        return ""

    try:
        return datetime.fromisoformat(text.replace("Z", "+00:00")).isoformat()
    except ValueError:
        return text


def _sequence(value) -> int:
    """Normalize source sequence; missing or invalid values sort first."""
    try:
        return int(value)
    except (TypeError, ValueError):
        return -1


def choose_latest(records: Iterable[Dict]) -> List[Dict]:
    """
    Select one record per member_key.

    Priority:
    1. Authoritative record_effective_ts, when available.
    2. Ingestion timestamp when no effective timestamp exists.
    3. Source sequence and ingestion timestamp as tie-breakers.

    Flight date and enrollment date are not profile-update timestamps.
    """
    chosen: Dict[str, Tuple[tuple, Dict]] = {}

    for row in records:
        key = row.get("member_key")
        if not key:
            continue

        effective_ts = _timestamp(row.get("record_effective_ts"))
        ingestion_ts = _timestamp(row.get("ingestion_ts"))

        rank = (
            effective_ts or ingestion_ts,
            _sequence(row.get("source_sequence")),
            ingestion_ts,
        )

        if key not in chosen or rank > chosen[key][0]:
            chosen[key] = (rank, row)

    return [item[1] for item in chosen.values()]
