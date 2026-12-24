"""Count explicit skill mentions in cleaned descriptions."""

import re
from collections import Counter
from itertools import combinations

_NAMES = (
    "AWS", "Azure", "C++", "C#", "Docker", "Git", "Java", "JavaScript",
    "Kubernetes", "Node.js", "Pandas", "Power BI", "Python", "React", "SQL",
    "Scikit-learn", "Tableau", "TypeScript",
)
_LOOKUP = {name.lower(): name for name in _NAMES}
_LOOKUP.update({
    "amazon web services": "AWS", "nodejs": "Node.js", "powerbi": "Power BI",
    "react.js": "React", "reactjs": "React", "sklearn": "Scikit-learn",
})
_terms = "|".join(re.escape(term) for term in sorted(_LOOKUP, key=len, reverse=True))
_PATTERN = re.compile(rf"(?<!\w)(?:{_terms})(?![\w+#])")


def extract(description: str) -> list[str]:
    return sorted({_LOOKUP[token] for token in _PATTERN.findall(description.lower())})


def skill_counts(jobs: list[dict]) -> dict:
    counts = Counter()
    pairs = Counter()
    matched = 0
    for job in jobs:
        skills = extract(job["description"])
        if skills:
            matched += 1
            counts.update(skills)
            pairs.update(combinations(skills, 2))
    return {
        "listings_with_skills": matched,
        "skill_counts": dict(sorted(counts.items())),
        "skill_pairs": [
            {"skills": pair, "count": count}
            for pair, count in sorted(pairs.items(), key=lambda item: (-item[1], item[0]))
        ],
    }
