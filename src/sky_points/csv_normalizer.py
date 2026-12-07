from __future__ import annotations
import csv
from pathlib import Path
from typing import Dict, Iterable, List
from .dates import parse_source_date, calculate_age, is_stale_member

ALIASES = {
    "id": "source_member_id", "unique id": "source_member_id",
    "name": "member_name", "member name": "member_name",
    "dob": "dob", "date of birth": "dob",
    "tiercode": "tier_code", "tier code": "tier_code", "tier type": "tier_code",
    "enrollmentdate": "enrollment_date", "enrollment date": "enrollment_date",
    "date of enrollment": "enrollment_date",
    "flightdate": "last_flight_date", "flight date": "last_flight_date",
    "date of flight": "last_flight_date",
    "individual or corporate": "member_type",
    "agent_name": "agent_name", "agent name": "agent_name",
    "state": "state", "country": "country", "postcode": "post_code",
    "post code": "post_code", "is_active": "is_active", "active member": "is_active",
}

def normalize_csv(path: str | Path, source_country: str) -> List[Dict]:
    path = Path(path)
    rows: List[Dict] = []
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if not reader.fieldnames:
            raise ValueError(f"{path.name}: missing CSV header")
        for row_number, raw in enumerate(reader, start=2):
            mapped = {}
            for key, value in raw.items():
                canonical = ALIASES.get((key or "").strip().lower())
                if canonical:
                    mapped[canonical] = value.strip() if isinstance(value, str) else value
            errors = []
            member_id = mapped.get("source_member_id")
            member_name = mapped.get("member_name")
            if not member_id:
                errors.append("MISSING_MEMBER_ID")
            if not member_name:
                errors.append("MISSING_MEMBER_NAME")

            parsed = {}
            for field in ("dob", "enrollment_date", "last_flight_date"):
                try:
                    parsed[field] = parse_source_date(mapped.get(field), source_country, field)
                except ValueError:
                    parsed[field] = None
                    errors.append(f"INVALID_{field.upper()}")

            if parsed.get("enrollment_date") is None:
                errors.append("MISSING_OR_INVALID_ENROLLMENT_DATE")

            country = source_country
            # The supplied country extracts are authoritative for their own source country.
            member_key = f"{source_country}:{member_id}" if member_id else None
            rows.append({
                "source_country": source_country,
                "source_member_id": member_id,
                "member_key": member_key,
                "member_name": member_name,
                "dob": parsed.get("dob"),
                "tier_code": mapped.get("tier_code"),
                "enrollment_date": parsed.get("enrollment_date"),
                "last_flight_date": parsed.get("last_flight_date"),
                "member_type": mapped.get("member_type"),
                "agent_name": mapped.get("agent_name"),
                "state": mapped.get("state"),
                "country": country,
                "post_code": mapped.get("post_code"),
                "is_active": mapped.get("is_active"),
                "age": calculate_age(parsed.get("dob")),
                "stale_member": is_stale_member(parsed.get("last_flight_date")),
                "source_file": path.name,
                "source_row_number": row_number,
                "validation_errors": errors,
            })
    return rows
