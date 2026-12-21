import argparse
import json
from pathlib import Path

from .himalayas import search_many
from .listings import listing_ids


def main():
    parser = argparse.ArgumentParser(description="Count distinct job listings")
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("path", type=Path, nargs="?", help="Local JSON array")
    source.add_argument("--search", action="append", help="Repeat to combine searches")
    parser.add_argument("--pages", type=int, help="Fetch up to 10 pages per term (default 1)")
    args = parser.parse_args()
    try:
        if args.path is not None:
            if args.pages is not None:
                parser.error("--pages requires --search")
            rows = json.loads(args.path.read_text(encoding="utf-8"))
        else:
            rows = search_many(args.search, 1 if args.pages is None else args.pages)
            if not rows:
                print("No matching listings")
                return
        ids = listing_ids(rows)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(f"{len(rows)} rows, {len(ids)} distinct listing IDs")


if __name__ == "__main__":
    main()
