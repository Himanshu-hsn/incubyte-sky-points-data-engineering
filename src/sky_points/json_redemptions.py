from __future__ import annotations
from datetime import datetime
from typing import Dict, List

def flatten_redemptions(payload: Dict) -> List[Dict]:
    if not isinstance(payload, dict):
        raise ValueError("redemption payload must be a JSON object")
    member_id = str(payload.get("member_id", "")).strip()
    feed_date = str(payload.get("feed_date", "")).strip()
    if not member_id:
        raise ValueError("missing member_id")
    if not feed_date:
        raise ValueError("missing feed_date")
    try:
        datetime.strptime(feed_date, "%Y%m%d")
    except ValueError as exc:
        raise ValueError(f"invalid feed_date: {feed_date}") from exc

    redemptions = payload.get("redemptions")
    if not isinstance(redemptions, list):
        raise ValueError("redemptions must be an array")
    result = []
    for index, item in enumerate(redemptions):
        if not isinstance(item, dict):
            raise ValueError(f"redemptions[{index}] must be an object")
        txn_id = str(item.get("txn_id", "")).strip()
        txn_date = str(item.get("txn_date", "")).strip()
        if not txn_id:
            raise ValueError(f"redemptions[{index}] missing txn_id")
        try:
            datetime.strptime(txn_date, "%Y%m%d")
        except ValueError as exc:
            raise ValueError(f"redemptions[{index}] invalid txn_date") from exc
        miles = item.get("miles_redeemed")
        if not isinstance(miles, int) or miles < 0:
            raise ValueError(f"redemptions[{index}] miles_redeemed must be a non-negative integer")
        result.append({
            "member_id": member_id,
            "feed_date": feed_date,
            "txn_id": txn_id,
            "txn_date": txn_date,
            "partner": item.get("partner"),
            "miles_redeemed": miles,
            "status": item.get("status"),
        })
    return result
