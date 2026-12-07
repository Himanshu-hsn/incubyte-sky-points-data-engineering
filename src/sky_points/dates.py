from __future__ import annotations
from datetime import date, datetime
import re
from typing import Optional

def parse_source_date(value: object, source_country: str, field: str) -> Optional[date]:
    """Parse the supplied extract's documented date convention; reject unknown values."""
    if value is None:
        return None
    raw = str(value).strip()
    if not raw or raw.upper() in {"NULL", "NONE", "N/A"}:
        return None

    if source_country == "IND":
        formats = ("%m/%d/%Y", "%Y%m%d")
    elif source_country == "USA":
        # Compact M[M]D[D]YYYY values such as 6152022 are MM/DD/YYYY without separators.
        if re.fullmatch(r"\d{7,8}", raw):
            raw = raw.zfill(8)
            try:
                return datetime.strptime(raw, "%m%d%Y").date()
            except ValueError as exc:
                raise ValueError(f"invalid USA compact {field}: {value!r}") from exc
        formats = ("%m/%d/%Y", "%Y-%m-%d")
    elif source_country == "AUS":
        formats = ("%Y-%m-%d", "%Y%m%d")
    else:
        formats = ("%Y%m%d", "%Y-%m-%d")

    for fmt in formats:
        try:
            return datetime.strptime(raw, fmt).date()
        except ValueError:
            pass
    raise ValueError(f"invalid {source_country} {field}: {value!r}")

def calculate_age(dob: Optional[date], as_of: Optional[date] = None) -> Optional[int]:
    if dob is None:
        return None
    as_of = as_of or date.today()
    return as_of.year - dob.year - ((as_of.month, as_of.day) < (dob.month, dob.day))

def is_stale_member(last_flight_date: Optional[date], as_of: Optional[date] = None) -> Optional[bool]:
    if last_flight_date is None:
        return None
    as_of = as_of or date.today()
    return (as_of - last_flight_date).days > 90
