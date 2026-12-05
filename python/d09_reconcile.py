"""Drill 9: reconcile two payment files."""
import csv
import io
from collections import Counter
from decimal import Decimal


def load(text):
    """CSV text with payment_id, amount, currency -> ({id: row}, [duplicate ids])."""
    rows, seen = {}, Counter()
    for r in csv.DictReader(io.StringIO(text.strip())):
        pid = r["payment_id"].strip()
        seen[pid] += 1
        rows[pid] = {"amount": Decimal(r["amount"].strip()), "currency": r["currency"].strip().upper()}
    return rows, sorted(p for p, n in seen.items() if n > 1)


def reconcile(left_text, right_text, tolerance=Decimal("0")):
    """Classify every payment id across the two files.

    matched: same amount (within tolerance) and currency
    mismatched: on both sides but amount or currency differs
    only_left / only_right: present on one side
    duplicates_left / duplicates_right: ids repeated inside one file (reported, not guessed at)
    """
    left, dup_l = load(left_text)
    right, dup_r = load(right_text)
    result = {"matched": [], "mismatched": [], "only_left": [], "only_right": [],
              "duplicates_left": dup_l, "duplicates_right": dup_r}
    for pid in sorted(left.keys() | right.keys()):
        a, b = left.get(pid), right.get(pid)
        if a is None:
            result["only_right"].append(pid)
        elif b is None:
            result["only_left"].append(pid)
        elif a["currency"] == b["currency"] and abs(a["amount"] - b["amount"]) <= tolerance:
            result["matched"].append(pid)
        else:
            result["mismatched"].append(
                {"payment_id": pid, "left": a, "right": b, "diff": a["amount"] - b["amount"]})
    return result
