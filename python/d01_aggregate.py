"""Drill 1: aggregate successful payments per merchant per day."""
from collections import defaultdict
from decimal import Decimal


def daily_totals(rows):
    """rows: dicts with merchant, ts (ISO 8601), amount (str) and status.

    Only status == "succeeded" counts. Returns a list of
    {"merchant", "day", "count", "total"} dicts sorted by merchant then day.
    Money is Decimal, never float.
    """
    acc = defaultdict(lambda: [0, Decimal("0")])
    for r in rows:
        if r["status"] != "succeeded":
            continue
        key = (r["merchant"], r["ts"][:10])  # the date part of an ISO timestamp
        acc[key][0] += 1
        acc[key][1] += Decimal(r["amount"])
    return [
        {"merchant": m, "day": d, "count": c, "total": t}
        for (m, d), (c, t) in sorted(acc.items())
    ]
