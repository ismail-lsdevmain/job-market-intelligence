import importlib.util
import unittest


@unittest.skipUnless(importlib.util.find_spec("sklearn"), "install .[ml] for evaluation")
class EvaluationTests(unittest.TestCase):
    def test_employers_never_cross_folds(self):
        from job_market.evaluation import grouped_folds

        groups = list("aabbccdd")
        seen = []
        for train, test in grouped_folds(list("AB" * 4), groups):
            self.assertTrue({groups[i] for i in train}.isdisjoint(groups[i] for i in test))
            seen.extend(test)
        self.assertEqual(sorted(seen), list(range(8)))

    def test_reject_insufficient_coverage(self):
        from job_market.evaluation import grouped_folds

        for labels, groups in [("AB", "ab"), ("AAB", "abc"), ("AAA", "abc")]:
            with self.assertRaises(ValueError):
                grouped_folds(list(labels), list(groups))

    def test_report_excludes_missing_employers_and_duplicate_text(self):
        from job_market.evaluation import evaluate

        jobs = [
            dict(guid=slug + title, company_slug=slug, title=title, description=text + " " + slug)
            for slug in "abc"
            for title, text in [("Data Analyst", "SQL reports"), ("Data Scientist", "Python")]
        ]
        jobs.append(dict(jobs[0], guid="extra", company_slug="other", description="SQL REPORTS A"))
        jobs.append(dict(jobs[1], guid="unknown", company_slug=None, description="new"))
        report = evaluate(jobs)
        self.assertEqual(report["excluded"], 2)
        self.assertEqual(report["employers"], 3)
        self.assertEqual(report["roles"], {"Data Analyst": 3, "Data Scientist": 3})
        self.assertEqual(report["leader"], "naive_bayes")
        self.assertEqual(report["scores"]["logistic"]["macro_f1"], 1)
        self.assertEqual(report["matrix_order"], ["Data Analyst", "Data Scientist"])
        self.assertEqual(report["scores"]["majority"]["confusion"], [[3, 0], [3, 0]])
        self.assertIn("sql", report["logistic_terms"]["Data Analyst"])
        self.assertEqual(report["logistic_terms"]["Data Scientist"], ["python"])

    def test_multiclass_terms(self):
        from job_market.evaluation import logistic_terms

        terms = logistic_terms(["sql", "python", "react"], ["A", "B", "C"])
        self.assertEqual(terms, {"A": ["sql"], "B": ["python"], "C": ["react"]})
