from collections import Counter

from .skills import skill_counts


def summarize(jobs: list[dict]) -> dict:
    """Profile cleaned listings after GUID deduplication."""
    companies = Counter(job["company_slug"] for job in jobs if job["company_slug"])
    months = Counter(job["published"][:7] for job in jobs if job["published"])
    return {
        "listings": len(jobs),
        "missing_description": sum(not job["description"] for job in jobs),
        "missing_company_slug": len(jobs) - companies.total(),
        "missing_publication_date": len(jobs) - months.total(),
        "distinct_company_slugs": len(companies),
        "largest_company_count": max(companies.values(), default=0),
        "by_month": dict(sorted(months.items())),
        **skill_counts(jobs),
    }
