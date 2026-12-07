from datetime import date
import pytest
from sky_points.dates import parse_source_date, calculate_age, is_stale_member

def test_ind_slash_date():
    assert parse_source_date("12/1/1998", "IND", "dob") == date(1998,12,1)

def test_usa_compact_date():
    assert parse_source_date("6152022", "USA", "flight") == date(2022,6,15)

def test_aus_iso_date():
    assert parse_source_date("2022-03-12", "AUS", "dob") == date(2022,3,12)

def test_invalid_aus_date_rejected():
    with pytest.raises(ValueError):
        parse_source_date("2021-13-13", "AUS", "enrollment")

def test_exact_age_before_birthday():
    assert calculate_age(date(2000,12,20), date(2026,12,7)) == 25

def test_stale_strictly_greater_than_90_days():
    assert is_stale_member(date(2026,9,8), date(2026,12,7)) is False
    assert is_stale_member(date(2026,9,7), date(2026,12,7)) is True
