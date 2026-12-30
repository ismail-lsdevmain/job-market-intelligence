import importlib.util
import json
import shutil
import subprocess
import unittest


@unittest.skipUnless(importlib.util.find_spec("sklearn"), "install .[ml]")
class BrowserTests(unittest.TestCase):
    def setUp(self):
        self.jobs = [
            dict(guid="a", company_slug="one", title="Data Analyst", description="SQL reports"),
            dict(guid="b", company_slug="two", title="Data Scientist", description="Python models"),
        ]

    def test_missing_role(self):
        from job_market.browser import export_browser

        self.assertIsNone(export_browser(self.jobs[:1]))

    @unittest.skipUnless(shutil.which("node"), "requires Node")
    def test_js_margin_matches_sklearn(self):
        from job_market.baselines import features
        from job_market.browser import export_browser, fit_browser

        pipeline = fit_browser(self.jobs)
        queries = ["SQL SQL, Python", "models", "Machine Learning Engineer SQL"]
        script = """
            import {predict} from './web/predict.mjs';
            const [model, texts] = JSON.parse(process.argv[1]);
            console.log(JSON.stringify(texts.map(t => predict(t, model))));
        """
        payload = [export_browser(self.jobs), queries + ["", "unknown constructor"]]
        results = json.loads(subprocess.check_output([
            "node", "--input-type=module", "-e", script, json.dumps(payload)
        ]))
        self.assertEqual(results[-2:], [None, None])
        for query, result in zip(queries, results[:-2], strict=True):
            words = [features(query)]
            self.assertAlmostEqual(result["margin"], pipeline.decision_function(words)[0])
            self.assertEqual(result["role"], pipeline.predict(words)[0])
