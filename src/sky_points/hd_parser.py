
from __future__ import annotations

from typing import Dict, Iterable, List


FIELD_ALIASES = {
    "member_name": "member_name",
    "member_id": "member_id",
    "enrollment_date": "enrollment_date",
    "last_flight_date": "last_flight_date",
    "tier_code": "tier_code",
    "agent_name": "agent_name",
    "state": "state",
    "country": "country",
    "post_code": "post_code",
    "postcode": "post_code",
    "dob": "dob",
    "is_active": "is_active",
    "active_member": "is_active",
}


def parse_hd_lines(lines: Iterable[str]) -> List[Dict[str, str]]:
    """Parse H/D member feeds and preserve row-level errors for quarantine."""

    header = None
    records = []

    for line_number, raw_line in enumerate(lines, start=1):
        line = raw_line.strip("\r\n").lstrip("\ufeff").strip()

        # Ignore blank lines and fixture/documentation comments.
        if not line or line.startswith("#"):
            continue

        parts = line.split("|")
        record_type = parts[0].strip().upper()

        if record_type == "H":
            header = [
                FIELD_ALIASES.get(
                    field.strip().lower(),
                    field.strip().lower()
                )
                for field in parts[1:]
            ]

            if len(header) not in (10, 11):
                raise ValueError(
                    f"line {line_number}: unsupported H header "
                    f"field count {len(header)}"
                )

            if len(set(header)) != len(header):
                raise ValueError(
                    f"line {line_number}: duplicate header fields"
                )

        elif record_type == "D":
            if header is None:
                raise ValueError(
                    f"line {line_number}: detail record before header"
                )

            values = parts[1:]
            record = dict(zip(header, values))

            errors = []

            if len(values) != len(header):
                errors.append("DETAIL_FIELD_COUNT_MISMATCH")

            record["__source_line_number"] = str(line_number)
            record["__parse_errors"] = errors

            if len(values) > len(header):
                record["__extra_fields"] = values[len(header):]

            records.append(record)

        else:
            raise ValueError(
                f"line {line_number}: unsupported record type "
                f"{record_type!r}"
            )

    if header is None:
        raise ValueError("feed has no H header record")

    return records

