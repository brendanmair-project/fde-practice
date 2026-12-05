"""Drill 11: walk a cursor-paginated API."""


def paginate(fetch, max_pages=1000):
    """fetch(cursor) -> {"items": [...], "next_cursor": str | None}. Yields every item.

    Stops on a missing cursor, and raises rather than looping forever if the API
    returns a cursor we have already seen or runs past max_pages.
    """
    cursor, seen = None, set()
    for _ in range(max_pages):
        page = fetch(cursor)
        yield from page["items"]
        cursor = page.get("next_cursor")
        if cursor is None:
            return
        if cursor in seen:
            raise RuntimeError(f"cursor repeated: {cursor!r}")
        seen.add(cursor)
    raise RuntimeError(f"exceeded {max_pages} pages")
