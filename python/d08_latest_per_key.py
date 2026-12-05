"""Drill 8: keep the latest record per key, with a deterministic tie-break."""


def latest_per_key(records, key="account_id", order=("updated_at", "load_id")):
    """One record per key: the max by `order`. Output keeps first-seen key order."""
    best = {}
    for rec in records:
        k = rec[key]
        rank = tuple(rec[f] for f in order)
        if k not in best or rank > best[k][0]:
            best[k] = (rank, rec)
    return [rec for _, rec in best.values()]
