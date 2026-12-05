"""Drill 2: normalise messy amounts and split good rows from rejects."""
import re
from datetime import datetime
from decimal import Decimal, InvalidOperation

_AMOUNT = re.compile(r"^\(?-?\d[\d,]*(\.\d+)?\)?$")


def parse_amount(text):
    """'$1,200.50' -> Decimal('1200.50'); '(12.00)' and '-12' are negative.

    A trailing currency code ('USD') is ignored. Raises ValueError otherwise.
    """
    s = re.sub(r"\s*[A-Za-z]{3}$", "", str(text).strip()).replace("$", "").strip()
    if not _AMOUNT.match(s):
        raise ValueError(f"bad amount: {text!r}")
    negative = s.startswith("(") or s.startswith("-")
    digits = s.strip("()-").replace(",", "")
    try:
        value = Decimal(digits)
    except InvalidOperation as exc:  # pragma: no cover - the regex already guards this
        raise ValueError(f"bad amount: {text!r}") from exc
    return -value if negative else value


def parse_date(text):
    """Accept 2026-03-01, 03/01/2026 and 1 Mar 2026."""
    for fmt in ("%Y-%m-%d", "%m/%d/%Y", "%d %b %Y"):
        try:
            return datetime.strptime(text.strip(), fmt).date()
        except ValueError:
            continue
    raise ValueError(f"bad date: {text!r}")


def clean_records(rows):
    """Return (good, rejects). A reject is {"row", "reason"}; nothing is dropped silently."""
    good, rejects = [], []
    for row in rows:
        try:
            good.append({
                "id": row["id"].strip(),
                "amount": parse_amount(row["amount"]),
                "date": parse_date(row["date"]),
            })
        except (KeyError, ValueError, AttributeError) as exc:
            rejects.append({"row": row, "reason": str(exc)})
    return good, rejects
