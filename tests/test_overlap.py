import unittest
from unittest.mock import call, patch

from job_market.himalayas import search_many
from job_market.listings import unique_listings


class OverlapTests(unittest.TestCase):
    @patch("job_market.himalayas.time.sleep")
    @patch("job_market.himalayas.fetch_page")
    def test_overlap_across_pages_and_queries(self, fetch, sleep):
        link = "https://example.org/jobs"
        first = {"guid": " a ", "applicationLink": link, "title": "First"}
        second = {"guid": "b", "applicationLink": link}
        fetch.side_effect = [
            {"offset": 0, "jobs": [first], "totalCount": 2},
            {"offset": 1, "jobs": [second], "totalCount": 2},
            {"offset": 0, "jobs": [{"guid": "a", "title": "Later"}], "totalCount": 1},
        ]
        rows = search_many(["analyst", " analyst ", "scientist"], 2)
        self.assertEqual(fetch.call_args_list, [
            call("analyst", 1), call("analyst", 2), call("scientist", 1)
        ])
        self.assertEqual(sleep.call_count, 2)
        self.assertEqual(len(rows), 3)
        jobs = unique_listings(rows)
        self.assertEqual(list(jobs), ["a", "b"])
        self.assertEqual(jobs["a"]["title"], "First")
        self.assertEqual(jobs["a"]["guid"], "a")
        self.assertEqual(first["guid"], " a ")

    @patch("job_market.himalayas.time.sleep")
    @patch("job_market.himalayas.search")
    def test_skip_empty_results(self, search, sleep):
        search.side_effect = [[], [{"guid": "b"}]]
        self.assertEqual(search_many(["empty", "developer"], 1), [{"guid": "b"}])

    @patch("job_market.himalayas.search")
    def test_validate_all_terms_before_requesting(self, search):
        with self.assertRaises(ValueError):
            search_many(["analyst", " "], 1)
        search.assert_not_called()
