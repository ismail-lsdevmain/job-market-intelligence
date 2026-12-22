import argparse
import json
from pathlib import Path

from .clean import clean_listing
from .himalayas import search_many
from .listings import unique_listings


def main():
    parser = argparse.ArgumentParser(description="Count or clean job listings")
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("path", type=Path, nargs="?", help="Local JSON array")
    source.add_argument("--search", action="append", help="Repeat to combine searches")
    parser.add_argument("--pages", type=int, help="Fetch up to 10 pages per term (default 1)")
    parser.add_argument("--clean-json", action="store_true", help="Print normalized listings")
    args = parser.parse_args()
    try:
        if args.path is not None:
            if args.pages is not None:
                parser.error("--pages requires --search")
            rows = json.loads(args.path.read_text(encoding="utf-8"))
        else:
            rows = search_many(args.search, 1 if args.pages is None else args.pages)
            if not rows:
                print("[]" if args.clean_json else "No matching listings")
                return
        jobs = unique_listings(rows)
        if args.clean_json:
            print(json.dumps([clean_listing(job) for job in jobs.values()]))
            return
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(f"{len(rows)} rows, {len(jobs)} distinct listing IDs")


if __name__ == "__main__":
    main()
