import pytest
from sky_points.json_redemptions import flatten_redemptions

def test_pdf_json_example_flattens_two_transactions():
    payload = {
      "member_id":"223457","feed_date":"20240115",
      "redemptions":[
        {"txn_id":"RX10091","txn_date":"20240110","partner":"AeroLink","miles_redeemed":12000,"status":"COMPLETED"},
        {"txn_id":"RX10092","txn_date":"20240113","partner":"SkyPoints","miles_redeemed":5000,"status":"PENDING"}
      ]
    }
    rows = flatten_redemptions(payload)
    assert len(rows) == 2
    assert rows[0]["member_id"] == "223457"
    assert rows[1]["miles_redeemed"] == 5000

def test_negative_miles_rejected():
    with pytest.raises(ValueError):
        flatten_redemptions({"member_id":"1","feed_date":"20240115","redemptions":[
          {"txn_id":"x","txn_date":"20240110","miles_redeemed":-1}
        ]})
