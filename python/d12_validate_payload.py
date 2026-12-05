"""Drill 12: validate a JSON payload and report every error with its path."""


def validate(payload, schema, path=""):
    """schema: {field: {"type": type, "required": bool, "choices": [...], "min": n, "schema": {...}}}.

    Returns a list of "path: message" strings; an empty list means valid.
    bool is rejected where int is expected (True is an int in Python).
    """
    errors = []
    for name, rule in schema.items():
        where = f"{path}{name}"
        if name not in payload or payload[name] is None:
            if rule.get("required", False):
                errors.append(f"{where}: required")
            continue
        value, want = payload[name], rule["type"]
        if not isinstance(value, want) or (want is int and isinstance(value, bool)):
            errors.append(f"{where}: expected {want.__name__}, got {type(value).__name__}")
            continue
        if "choices" in rule and value not in rule["choices"]:
            errors.append(f"{where}: must be one of {sorted(rule['choices'])}")
        if "min" in rule and value < rule["min"]:
            errors.append(f"{where}: must be >= {rule['min']}")
        if "schema" in rule:
            errors.extend(validate(value, rule["schema"], f"{where}."))
    return errors
