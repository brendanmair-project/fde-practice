"""Drill 4: parse access logs into per-endpoint stats."""
import math
import re
from collections import defaultdict

LINE = re.compile(
    r"^(?P<ts>\S+)\s+(?P<method>[A-Z]+)\s+(?P<path>\S+)\s+(?P<status>\d{3})\s+(?P<ms>\d+)ms\b"
)


def p95(values):
    """Nearest-rank 95th percentile; None for an empty list."""
    if not values:
        return None
    ordered = sorted(values)
    return ordered[math.ceil(0.95 * len(ordered)) - 1]


def summarize(lines):
    """Return ({"METHOD /path": {count, errors, error_rate, p95_ms}}, malformed_count).

    errors are 5xx responses. Malformed lines are counted, not fatal.
    """
    latencies = defaultdict(list)
    errors = defaultdict(int)
    malformed = 0
    for line in lines:
        m = LINE.match(line.strip())
        if not m:
            malformed += 1
            continue
        key = f"{m['method']} {m['path'].split('?')[0]}"
        latencies[key].append(int(m["ms"]))
        if m["status"].startswith("5"):
            errors[key] += 1
    stats = {
        key: {
            "count": len(vals),
            "errors": errors[key],
            "error_rate": round(errors[key] / len(vals), 4),
            "p95_ms": p95(vals),
        }
        for key, vals in sorted(latencies.items())
    }
    return stats, malformed
