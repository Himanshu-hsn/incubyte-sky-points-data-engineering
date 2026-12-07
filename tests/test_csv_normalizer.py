from pathlib import Path
from sky_points.csv_normalizer import normalize_csv

ROOT = Path(__file__).resolve().parents[1]

def test_ind_extract_normalizes_three_records():
    rows = normalize_csv(ROOT/"data/source/IND(in).csv", "IND")
    assert len(rows) == 3
    assert rows[0]["member_key"] == "IND:1"
    assert rows[0]["member_name"] == "Vikas"
    assert rows[0]["dob"].isoformat() == "1998-12-01"

def test_usa_extract_compact_dates():
    rows = normalize_csv(ROOT/"data/source/USA(in).csv", "USA")
    assert len(rows) == 3
    assert rows[0]["enrollment_date"].isoformat() == "2022-06-15"
    assert rows[0]["last_flight_date"].isoformat() == "2022-08-20"

def test_aus_bad_enrollment_is_quarantinable():
    rows = normalize_csv(ROOT/"data/source/AUS(Sheet1).csv", "AUS")
    assert len(rows) == 3
    assert "INVALID_ENROLLMENT_DATE" in rows[1]["validation_errors"]
    assert rows[0]["dob"] is None
