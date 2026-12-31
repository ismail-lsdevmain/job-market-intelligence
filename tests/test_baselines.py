import importlib.util
import unittest

from job_market.clean import clean_listing
from job_market.listings import unique_listings


@unittest.skipUnless(importlib.util.find_spec("sklearn"), "install .[ml] for model tests")
class BaselineTests(unittest.TestCase):
    def setUp(self):
        rows = [
            ("a", "Senior Data Analyst", "Data analyst: SQL reports"),
            ("b", "Data Scientist", "Python experiments"),
            ("c", "Data Analyst", "SQL dashboards"),
            ("a", "Data Scientist", "Duplicate"),
            ("d", "Data Analyst / Data Scientist", "Mixed role"),
            ("e", "ML Engineer", "ML Engineer"),
        ]
        raw = [dict(guid=g, title=t, description=d, applicationLink="https://example.org")
               for g, t, d in rows]
        self.jobs = [clean_listing(row) for row in unique_listings(raw).values()]

    def test_examples_stay_with_their_guid(self):
        from job_market.baselines import examples

        rows = list(examples(self.jobs))
        self.assertEqual([row[0] for row in rows], ["a", "b", "c"])
        self.assertEqual(rows[0][2], ": SQL reports")
        self.assertEqual(rows[1][2], "Python experiments")

    def test_fit_and_predict(self):
        from job_market.baselines import predict

        result = predict(self.jobs, "Python experiments and experiments")
        self.assertEqual(result["training_counts"], {"Data Analyst": 2, "Data Scientist": 1})
        self.assertEqual(result["predictions"], {
            "majority": "Data Analyst", "naive_bayes": "Data Scientist",
            "logistic": "Data Scientist",
        })

    def test_insufficient_data(self):
        from job_market.baselines import predict

        for jobs in ([], self.jobs[:1]):
            with self.assertRaisesRegex(ValueError, "two supported roles"):
                predict(jobs, "SQL")
        with self.assertRaisesRegex(ValueError, "description words"):
            predict(self.jobs, "Data Scientist")

    def test_skill_totals_follow_guid_and_exclude_ambiguous_titles(self):
        from job_market.snapshot import role_skills

        self.jobs[0]["description"] = "SQL SQL and Python"
        report = role_skills(self.jobs)
        self.assertEqual(report["Data Analyst"], {
            "listings": 2, "skills": {"Python": 1, "SQL": 2},
        })
        self.assertEqual(report["Data Scientist"]["skills"], {"Python": 1})
        self.assertEqual(len(report), 2)
