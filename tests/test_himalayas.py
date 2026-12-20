import unittest
from unittest.mock import patch

from job_market.himalayas import search
from job_market.listings import listing_ids


@patch("job_market.himalayas.time.sleep")
@patch("job_market.himalayas.fetch_page")
class SearchTests(unittest.TestCase):
    def test_overlap_and_shared_link(self, fetch, sleep):
        a, b = [{"guid": key, "applicationLink": "https://example.org/jobs"}
                for key in ("a", "b")]
        fetch.side_effect = [
            {"offset": 0, "jobs": [a, b], "totalCount": 3},
            {"offset": 2, "jobs": [a], "totalCount": 3},
        ]
        rows = search("data analyst", 5)
        self.assertEqual(len(rows), 3)
        self.assertEqual(listing_ids(rows), {"a", "b"})
        fetch.assert_called_with("data analyst", 2)
        sleep.assert_called_once_with(1.5)

    def test_empty_search(self, fetch, sleep):
        fetch.return_value = {"jobs": []}
        self.assertEqual(search("unknown", 3), [])
        sleep.assert_not_called()

    def test_page_limit(self, fetch, sleep):
        fetch.return_value = {"offset": 0, "jobs": [{"guid": "a"}], "totalCount": 50}
        self.assertEqual(len(search("analyst", 1)), 1)
        fetch.assert_called_once_with("analyst", 1)

    def test_bad_request(self, fetch, sleep):
        for query, pages in [(" ", 1), ("sql", 0), ("sql", 11)]:
            with self.assertRaises(ValueError):
                search(query, pages)
        fetch.assert_not_called()

    def test_malformed_page(self, fetch, sleep):
        for bad in [{}, {"jobs": None}, {"offset": 20, "jobs": [{"guid": "a"}]}]:
            fetch.return_value = bad
            with self.assertRaises(ValueError):
                search("developer", 1)
