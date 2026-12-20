"""Read numbered pages from the Himalayas search API."""

import json
import time
from urllib.parse import urlencode
from urllib.request import urlopen

SEARCH_URL = "https://himalayas.app/jobs/api/search"


def fetch_page(query: str, page: int) -> dict:
    params = urlencode({"q": query, "page": page, "ai_training": "hide"})
    with urlopen(f"{SEARCH_URL}?{params}", timeout=30) as response:
        return json.load(response)


def search(query: str, pages: int) -> list[dict]:
    query = query.strip()
    if not query:
        raise ValueError("Enter a search term")
    if not 1 <= pages <= 10:
        raise ValueError("Request between 1 and 10 pages")

    rows = []
    for page in range(1, pages + 1):
        if page > 1:
            time.sleep(1.5)
        data = fetch_page(query, page)
        if not isinstance(data, dict) or not isinstance(data.get("jobs"), list):
            raise ValueError(f"Missing jobs array on page {page}")
        batch = data["jobs"]
        if not batch:
            break
        if data.get("offset") != len(rows):
            raise ValueError(f"Unexpected offset on page {page}")
        rows.extend(batch)
        total = data.get("totalCount")
        if isinstance(total, int) and len(rows) >= total:
            break
    return rows
