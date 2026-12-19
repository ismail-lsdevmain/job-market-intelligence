"""Validate listing identifiers before joining data from different searches."""


def listing_ids(rows: list[dict]) -> set[str]:
    if not isinstance(rows, list):
        raise ValueError("Expected a JSON array of listings")
    if not rows:
        raise ValueError("No listings returned")

    ids = set()
    for index, row in enumerate(rows, start=1):
        guid = row.get("guid") if isinstance(row, dict) else None
        if not isinstance(guid, str) or not guid.strip():
            raise ValueError(f"Listing {index} needs a nonempty string guid")
        ids.add(guid.strip())
    return ids
