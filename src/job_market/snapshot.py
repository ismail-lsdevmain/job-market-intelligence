"""Write the dashboard sample only after both analyses succeed."""

import json
from datetime import UTC, datetime
from pathlib import Path

from .browser import export_browser
from .clean import clean_listing
from .evaluation import evaluate
from .himalayas import search_many
from .listings import unique_listings
from .summary import summarize


def main():
    queries = ["data analyst", "data scientist"]
    rows = search_many(queries, pages=2)
    jobs = [clean_listing(job) for job in unique_listings(rows).values()]
    summary = summarize(jobs)
    report = {
        "date": datetime.now(UTC).date().isoformat(),
        "queries": queries,
        "listings": len(jobs),
        "skills": summary["skill_counts"],
        "pairs": [[*item["skills"], item["count"]] for item in summary["skill_pairs"]],
        "evaluation": evaluate(jobs),
        "browser": export_browser(jobs),
    }
    Path("web/report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
