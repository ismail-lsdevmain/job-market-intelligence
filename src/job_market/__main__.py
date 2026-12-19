import argparse
import json
from pathlib import Path

from .listings import listing_ids


def main():
    parser = argparse.ArgumentParser(description="Check listing IDs in a JSON file")
    parser.add_argument("path", type=Path)
    args = parser.parse_args()
    try:
        rows = json.loads(args.path.read_text(encoding="utf-8"))
        ids = listing_ids(rows)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(f"{len(rows)} rows, {len(ids)} distinct listing IDs")


if __name__ == "__main__":
    main()
