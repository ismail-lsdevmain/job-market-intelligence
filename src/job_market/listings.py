"""Validate listing identifiers before joining data from different searches."""


def unique_listings(rows: list[dict]) -> dict[str, dict]:
    """Keep the first record for each trimmed GUID in input order."""
    if not isinstance(rows, list):
        raise ValueError("Expected a JSON array of listings")
    if not rows:
        raise ValueError("No listings returned")

    by_id = {}
    for index, row in enumerate(rows, start=1):
        guid = row.get("guid") if isinstance(row, dict) else None
        if not isinstance(guid, str) or not guid.strip():
            raise ValueError(f"Listing {index} needs a nonempty string guid")
        key = guid.strip()
        if key not in by_id:
            by_id[key] = {**row, "guid": key}
    return by_id


def listing_ids(rows: list[dict]) -> set[str]:
    return set(unique_listings(rows))
