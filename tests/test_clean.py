import json
import subprocess
import sys
import unittest

from job_market.clean import clean_listing


class CleanTests(unittest.TestCase):
    def test_description_keeps_technical_terms(self):
        row = clean_listing({
            "guid": "a", "title": "  Data\n Analyst ",
            "companyName": "  A   Labs ", "pubDate": 86399,
            "description": "<p>C<b>++</b>&nbsp;&amp; SQL</p><style>hide</style>"
                           "<li>Node.js</li><li>R</li><script>skip()</script>",
        })
        self.assertEqual(row["description"], "C++ & SQL Node.js R")
        self.assertEqual(row["title"], "Data Analyst")
        self.assertEqual(row["company"], "A Labs")
        self.assertEqual(row["published"], "1970-01-01")

    def test_missing_optional_fields(self):
        row = clean_listing({"guid": "a", "title": "Analyst", "description": None})
        self.assertEqual(row["description"], "")
        self.assertIsNone(row["company"])
        self.assertIsNone(row["published"])

    def test_invalid_fields_identify_the_listing(self):
        for fields in [{"title": " "}, {"description": []}, {"pubDate": True},
                       {"pubDate": 10**30}]:
            with self.subTest(fields=fields), self.assertRaisesRegex(ValueError, "bad-id"):
                clean_listing({"guid": "bad-id", "title": "Analyst", **fields})

    def test_export_keeps_both_jobs_on_shared_page(self):
        output = subprocess.check_output([
            sys.executable, "-m", "job_market", "examples/listings.json", "--clean-json"
        ])
        self.assertEqual([row["guid"] for row in json.loads(output)],
                         ["example-1", "example-2"])
