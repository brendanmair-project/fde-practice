"""Drill 5: flatten nested JSON events into rows."""


def flatten(obj, prefix="", sep="."):
    """{'a': {'b': 1}, 'c': [5, 6]} -> {'a.b': 1, 'c.0': 5, 'c.1': 6}."""
    out = {}
    if isinstance(obj, dict):
        items = obj.items()
    elif isinstance(obj, list):
        items = enumerate(obj)
    else:
        return {prefix: obj}
    for k, v in items:
        path = f"{prefix}{sep}{k}" if prefix else str(k)
        if isinstance(v, (dict, list)):
            out.update(flatten(v, path, sep))
        else:
            out[path] = v
    return out


def events_to_rows(payload):
    """One flat row per event; a missing 'events' key is an empty batch, not an error."""
    return [flatten(event) for event in payload.get("events", [])]
