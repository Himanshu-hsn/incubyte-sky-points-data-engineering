from datetime import date
from sky_points.latest_record import choose_latest

def test_latest_record_wins_country_move():
    rows = [
      {"member_key":"GLOBAL-223457","member_id":"223457","country_code":"IND",
       "record_effective_ts":"2024-01-01T00:00:00","last_flight_date":date(2024,1,1)},
      {"member_key":"GLOBAL-223457","member_id":"223457","country_code":"AUS",
       "record_effective_ts":"2024-03-01T00:00:00","last_flight_date":date(2024,3,1)}
    ]
    latest = choose_latest(rows)
    assert len(latest) == 1
    assert latest[0]["country_code"] == "AUS"

def test_country_qualified_extract_keys_do_not_collide():
    rows = [
      {"member_key":"IND:1","member_name":"Vikas"},
      {"member_key":"USA:1","member_name":"Sam"},
      {"member_key":"AUS:1","member_name":"Mike"}
    ]
    assert len(choose_latest(rows)) == 3
