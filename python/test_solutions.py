"""Tests for the 12 FDE Python drill reference solutions. Run: python -m pytest"""
import json
from datetime import date
from decimal import Decimal

import pytest

from d01_aggregate import daily_totals
from d02_clean_records import clean_records, parse_amount, parse_date
from d03_retry_client import Response, RetryError, RetryingClient
from d04_parse_logs import p95, summarize
from d05_flatten_json import events_to_rows, flatten
from d06_token_bucket import TokenBucket
from d07_sliding_window import SlidingWindowLimiter
from d08_latest_per_key import latest_per_key
from d09_reconcile import reconcile
from d10_idempotent_events import EventProcessor
from d11_paginate import paginate
from d12_validate_payload import validate


class Clock:
    def __init__(self):
        self.t = 0.0

    def __call__(self):
        return self.t


def test_d01_daily_totals_only_counts_succeeded_and_uses_decimal():
    rows = [
        {"merchant": "m2", "ts": "2026-03-01T09:00:00Z", "amount": "10.10", "status": "succeeded"},
        {"merchant": "m1", "ts": "2026-03-01T10:00:00Z", "amount": "0.10", "status": "succeeded"},
        {"merchant": "m1", "ts": "2026-03-01T11:00:00Z", "amount": "0.20", "status": "succeeded"},
        {"merchant": "m1", "ts": "2026-03-01T12:00:00Z", "amount": "99", "status": "failed"},
        {"merchant": "m1", "ts": "2026-03-02T00:00:00Z", "amount": "5", "status": "succeeded"},
    ]
    out = daily_totals(rows)
    assert [(r["merchant"], r["day"], r["count"]) for r in out] == [
        ("m1", "2026-03-01", 2), ("m1", "2026-03-02", 1), ("m2", "2026-03-01", 1)]
    assert out[0]["total"] == Decimal("0.30")  # a float sum would give 0.30000000000000004


@pytest.mark.parametrize("text,want", [
    ("$1,200.50", Decimal("1200.50")), ("(12.00)", Decimal("-12.00")),
    ("-7", Decimal("-7")), ("  42 USD", Decimal("42")), ("3.5", Decimal("3.5"))])
def test_d02_parse_amount(text, want):
    assert parse_amount(text) == want


def test_d02_parse_amount_rejects_garbage():
    with pytest.raises(ValueError):
        parse_amount("twelve")


def test_d02_clean_records_splits_good_and_rejects():
    rows = [
        {"id": " a1 ", "amount": "$10.00", "date": "03/01/2026"},
        {"id": "a2", "amount": "oops", "date": "2026-03-01"},
        {"id": "a3", "amount": "5", "date": "31 Feb 2026"},
        {"id": "a4", "amount": "5"},
    ]
    good, rejects = clean_records(rows)
    assert good == [{"id": "a1", "amount": Decimal("10.00"), "date": date(2026, 3, 1)}]
    assert len(rejects) == 3 and all(r["reason"] for r in rejects)
    assert parse_date("1 Mar 2026") == date(2026, 3, 1)


def make_client(script, **kw):
    calls, sleeps = [], []

    def send(method, url, headers=None, **_):
        calls.append(headers)
        step = script[len(calls) - 1]
        if isinstance(step, Exception):
            raise step
        return step

    client = RetryingClient(send, sleep=sleeps.append, rng=lambda: 1.0,
                            key_factory=lambda: "key-1", **kw)
    return client, calls, sleeps


def test_d03_retries_5xx_then_succeeds_with_backoff():
    client, calls, sleeps = make_client([Response(503), ConnectionError("reset"), Response(200, {"ok": 1})])
    assert client.request("GET", "/x").body == {"ok": 1}
    assert len(calls) == 3 and sleeps == [0.5, 1.0]


def test_d03_honours_retry_after_and_caps_it():
    client, _, sleeps = make_client([Response(429, headers={"Retry-After": "3"}),
                                     Response(429, headers={"Retry-After": "999"}), Response(200)])
    client.request("GET", "/x")
    assert sleeps == [3.0, 8.0]


def test_d03_does_not_retry_4xx_and_gives_up_after_max_attempts():
    client, calls, _ = make_client([Response(404)])
    assert client.request("GET", "/x").status == 404 and len(calls) == 1
    client, calls, _ = make_client([Response(500)] * 4)
    with pytest.raises(RetryError) as err:
        client.request("GET", "/x")
    assert err.value.attempts == 4 and len(calls) == 4


def test_d03_post_reuses_one_idempotency_key_across_retries():
    client, calls, _ = make_client([Response(500), Response(201)])
    client.request("POST", "/charges")
    assert [c["Idempotency-Key"] for c in calls] == ["key-1", "key-1"]


LOGS = [
    "2026-03-01T12:00:00Z GET /v1/payments?page=2 200 100ms req=a",
    "2026-03-01T12:00:01Z GET /v1/payments 500 300ms req=b",
    "2026-03-01T12:00:02Z POST /v1/refunds 201 50ms req=c",
    "garbage line",
    "",
]


def test_d04_summarize_groups_by_endpoint_and_counts_malformed():
    stats, malformed = summarize(LOGS)
    assert malformed == 2
    assert stats["GET /v1/payments"] == {"count": 2, "errors": 1, "error_rate": 0.5, "p95_ms": 300}
    assert stats["POST /v1/refunds"]["p95_ms"] == 50


def test_d04_p95_nearest_rank():
    assert p95(list(range(1, 101))) == 95
    assert p95([]) is None


def test_d05_flatten_nested_dicts_and_lists():
    assert flatten({"a": {"b": 1}, "c": [5, {"d": 6}]}) == {"a.b": 1, "c.0": 5, "c.1.d": 6}


def test_d05_events_to_rows_from_json_text():
    payload = json.loads('{"events":[{"id":"e1","data":{"amount":{"value":"5","currency":"USD"}}}]}')
    assert events_to_rows(payload) == [{"id": "e1", "data.amount.value": "5", "data.amount.currency": "USD"}]
    assert events_to_rows({}) == []


def test_d06_token_bucket_refills_over_time_and_caps_at_capacity():
    clock = Clock()
    bucket = TokenBucket(rate=2, capacity=4, clock=clock)
    assert [bucket.allow() for _ in range(5)] == [True] * 4 + [False]
    assert bucket.wait_time() == pytest.approx(0.5)
    clock.t = 0.5
    assert bucket.allow() and not bucket.allow()
    clock.t = 1000  # a long idle period must not bank more than capacity
    assert bucket.allow(4) and not bucket.allow()


def test_d07_sliding_window_is_per_key_and_expires_old_hits():
    clock = Clock()
    lim = SlidingWindowLimiter(limit=2, window=10, clock=clock)
    assert lim.allow("a") and lim.allow("a") and not lim.allow("a")
    assert lim.allow("b")  # another key is unaffected
    clock.t = 10  # the first two hits are now exactly window old and expire
    assert lim.allow("a")


def test_d08_latest_per_key_breaks_ties_on_load_id():
    recs = [
        {"account_id": 1, "updated_at": "2026-03-01", "load_id": 1, "v": "old"},
        {"account_id": 2, "updated_at": "2026-03-05", "load_id": 7, "v": "only"},
        {"account_id": 1, "updated_at": "2026-03-02", "load_id": 2, "v": "tie-low"},
        {"account_id": 1, "updated_at": "2026-03-02", "load_id": 3, "v": "tie-high"},
    ]
    assert [r["v"] for r in latest_per_key(recs)] == ["tie-high", "only"]


LEFT = """payment_id,amount,currency
p1,10.00,usd
p2,20.00,USD
p3,30.00,USD
p4,5.00,USD
p4,5.00,USD
"""
RIGHT = """payment_id,amount,currency
p1,10.00,USD
p2,20.50,USD
p3,30.00,EUR
p5,9.99,USD
"""


def test_d09_reconcile_classifies_every_id():
    out = reconcile(LEFT, RIGHT)
    assert out["matched"] == ["p1"]
    assert [m["payment_id"] for m in out["mismatched"]] == ["p2", "p3"]
    assert out["mismatched"][0]["diff"] == Decimal("-0.50")
    assert out["only_left"] == ["p4"] and out["only_right"] == ["p5"]
    assert out["duplicates_left"] == ["p4"] and out["duplicates_right"] == []


def test_d09_reconcile_tolerance():
    assert "p2" in reconcile(LEFT, RIGHT, tolerance=Decimal("0.50"))["matched"]


def test_d10_events_apply_once_and_failures_stay_retryable():
    seen, fail = [], {"on": True}

    def handler(event):
        if fail["on"] and event["id"] == "e2":
            raise RuntimeError("downstream down")
        seen.append(event["id"])

    p = EventProcessor(handler)
    assert p.process({"id": "e1"}) == "processed"
    assert p.process({"id": "e1"}) == "duplicate"
    with pytest.raises(RuntimeError):
        p.process({"id": "e2"})
    fail["on"] = False
    assert p.process({"id": "e2"}) == "processed"
    assert seen == ["e1", "e2"]


def test_d11_paginate_yields_all_items_lazily():
    pages = {None: {"items": [1, 2], "next_cursor": "b"},
             "b": {"items": [3], "next_cursor": "c"}, "c": {"items": [], "next_cursor": None}}
    fetched = []

    def fetch(cursor):
        fetched.append(cursor)
        return pages[cursor]

    gen = paginate(fetch)
    assert next(gen) == 1 and fetched == [None]  # nothing is fetched ahead of need
    assert [1, 2, 3] == [1] + list(gen)


def test_d11_paginate_detects_cursor_loop():
    def fetch(cursor):
        return {"items": [1], "next_cursor": "same"}

    with pytest.raises(RuntimeError, match="repeated"):
        list(paginate(fetch))


SCHEMA = {
    "id": {"type": str, "required": True},
    "amount": {"type": int, "required": True, "min": 1},
    "currency": {"type": str, "choices": ["USD", "EUR"]},
    "customer": {"type": dict, "schema": {"email": {"type": str, "required": True}}},
}


def test_d12_valid_payload_has_no_errors():
    assert validate({"id": "p1", "amount": 5, "currency": "USD", "customer": {"email": "a@b.c"}}, SCHEMA) == []


def test_d12_reports_every_error_with_its_path():
    errors = validate({"amount": True, "currency": "GBP", "customer": {}}, SCHEMA)
    assert errors == [
        "id: required",
        "amount: expected int, got bool",
        "currency: must be one of ['EUR', 'USD']",
        "customer.email: required",
    ]
    assert validate({"id": "p", "amount": 0}, SCHEMA) == ["amount: must be >= 1"]
