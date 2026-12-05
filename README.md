# fde-practice

Practice problems for forward-deployed and solutions engineering work on payments data: twelve Python drills and eight SQL drills, each with a reference solution and tests. Everything uses small synthetic data. Nothing here comes from a real employer or customer.

## What is in it

**Python (`python/`)**: twelve drills, one file each, with tests in `test_solutions.py`.

| Drill | Skill |
|---|---|
| d01 aggregate | Daily totals per merchant, money as `Decimal` |
| d02 clean records | Parse messy amounts and dates, reject bad rows |
| d03 retry client | API client with retries, backoff and idempotency |
| d04 parse logs | Per-endpoint stats from access logs, p95 latency |
| d05 flatten json | Flatten nested events into rows |
| d06 token bucket | Token-bucket limiter with an injectable clock |
| d07 sliding window | Per-key sliding-window limiter |
| d08 latest per key | Latest record per key, deterministic tie-break |
| d09 reconcile | Reconcile two payment files |
| d10 idempotent events | Process webhook events exactly once |
| d11 paginate | Walk a cursor-paginated API |
| d12 validate payload | Validate JSON and report every error with its path |

**SQL (`sql/`)**: eight queries on a small payments schema (`schema.sql`, `seed.sql`), checked against an in-memory SQLite database in `test_sql_drills.py`: success rate by processor, stuck payments, latest record per merchant, over-refunded payments, settlement mismatches, rolling volume, top merchants per country, duplicate payments.

## How to run

Needs Python 3.10 or newer and pytest.

```bash
python -m pip install pytest
python -m pytest
```

Each drill's docstring states the task, so you can cover the solution, write your own, and run the tests against it.

## Notes

The solutions are reference answers, not the only valid ones. SQL is written for SQLite so the tests need no database server.

## Licence

MIT, see `LICENSE`.
