"""Write the dashboard sample only after both analyses succeed."""

import json
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path

from .baselines import examples
from .skills import extract
from .browser import export_browser
from .clean import clean_listing
from .evaluation import evaluate
from .himalayas import search_many
from .listings import unique_listings
from .summary import summarize


def role_skills(jobs):
    descriptions = {job["guid"]: job["description"] for job in jobs}
    counts = {}
    listings = Counter()
    for guid, _, _, role in examples(jobs):
        counts.setdefault(role, Counter()).update(extract(descriptions[guid]))
        listings[role] += 1
    return {
        role: {"listings": listings[role], "skills": dict(sorted(counts[role].items()))}
        for role in sorted(counts)
    }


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
        "roleSkills": role_skills(jobs),
        "browser": export_browser(jobs),
    }
    Path("web/report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
