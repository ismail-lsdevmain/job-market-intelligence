import json
import unittest
from contextlib import redirect_stdout
from io import StringIO
from unittest.mock import patch

from job_market.__main__ import main


class SummaryTests(unittest.TestCase):
    def report(self, rows):
        output = StringIO()
        with patch("sys.argv", ["job_market", "--search", "data", "--summary"]), \
             patch("job_market.__main__.search_many", return_value=rows), \
             redirect_stdout(output):
            main()
        return json.loads(output.getvalue())

    def test_counts_distinct_jobs_even_with_a_shared_link(self):
        common = {"title": "Analyst", "companySlug": "labs",
                  "applicationLink": "https://example.org/jobs"}
        first = dict(common, guid="a", pubDate=2678400, description="SQL and Python, SQL")
        report = self.report([
            first, first, dict(common, guid="b", pubDate=0),
            {"guid": "c", "title": "Engineer", "description": "<br>"},
        ])
        self.assertEqual(report, {
            "listings": 3, "missing_description": 2, "missing_company_slug": 1,
            "missing_publication_date": 1, "distinct_company_slugs": 1,
            "largest_company_count": 2, "by_month": {"1970-01": 1, "1970-02": 1},
            "listings_with_skills": 1, "skill_counts": {"Python": 1, "SQL": 1},
            "skill_pairs": [{"skills": ["Python", "SQL"], "count": 1}],
        })

    def test_empty_search(self):
        report = self.report([])
        self.assertEqual(report["listings"], 0)
        self.assertEqual(report["largest_company_count"], 0)
        self.assertEqual(report["by_month"], {})
        self.assertEqual(report["skill_counts"], {})
        self.assertEqual(report["skill_pairs"], [])

    def test_title_only_and_unrecognized_text(self):
        report = self.report([{"guid": "a", "title": "Python", "description": "NoSQL"}])
        self.assertEqual(report["listings_with_skills"], 0)
        self.assertEqual(report["skill_counts"], {})
