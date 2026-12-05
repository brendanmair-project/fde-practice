"""Runs the 8 payments-schema SQL drill answers against a seeded in-memory SQLite database."""
import sqlite3
from pathlib import Path

import pytest

HERE = Path(__file__).parent


@pytest.fixture(scope="module")
def db():
    conn = sqlite3.connect(":memory:")
    conn.executescript((HERE / "schema.sql").read_text() + (HERE / "seed.sql").read_text())
    yield conn
    conn.close()


def run(db, name):
    return db.execute((HERE / name).read_text()).fetchall()


def test_q1_success_rate_excludes_pending_and_splits_by_processor(db):
    rows = run(db, "q1_success_rate.sql")
    assert ("2026-03-01", "proc_b", 2, 1, 0.5) in rows
    assert ("2026-03-04", "proc_b", 1, 0, 0.0) in rows
    assert not any(r[0] == "2026-03-09" for r in rows)  # the only pending payment


def test_q2_stuck_payments_are_old_succeeded_and_unsettled(db):
    assert [r[0] for r in run(db, "q2_stuck_payments.sql")] == [9, 11]


def test_q3_latest_succeeded_payment_per_merchant(db):
    assert [(r[0], r[1]) for r in run(db, "q3_latest_per_merchant.sql")] == [
        (1, 13), (2, 5), (3, 6), (4, 9), (5, 10)]


def test_q4_over_refunded_sums_refunds_before_joining(db):
    assert run(db, "q4_over_refunded.sql") == [(1, 10000, 11000, 1000)]


def test_q5_every_succeeded_payment_is_classified(db):
    rows = run(db, "q5_settlement_mismatch.sql")
    status = {r[0]: r[3] for r in rows}
    assert len(rows) == 10
    assert status[2] == "AMOUNT_MISMATCH" and status[9] == status[11] == "UNSETTLED"
    assert sum(1 for s in status.values() if s == "OK") == 7


def test_q6_rolling_total_runs_over_daily_rows(db):
    rows = {(r[0], r[1]): r[3] for r in run(db, "q6_rolling_volume.sql")}
    assert rows[(1, "2026-03-08")] == 39000 and rows[(2, "2026-03-02")] == 40000


def test_q7_top_two_per_country(db):
    assert [(r[0], r[1], r[3]) for r in run(db, "q7_top_merchants_per_country.sql")] == [
        ("CA", "Delta", 1), ("CA", "Cedar", 2), ("US", "Bolt", 1), ("US", "Acme", 2)]


def test_q8_duplicate_pair_found_once(db):
    assert run(db, "q8_duplicate_payments.sql") == [(1, 2, 1, 10000, 5.0)]
