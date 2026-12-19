import unittest

from job_market.listings import listing_ids


class ListingTests(unittest.TestCase):
    def test_shared_application_page_does_not_merge_jobs(self):
        rows = [{"guid": key, "applicationLink": "https://example.org/jobs"}
                for key in ("a", "b", "a")]
        self.assertEqual(listing_ids(rows), {"a", "b"})

    def test_empty_search(self):
        with self.assertRaisesRegex(ValueError, "No listings"):
            listing_ids([])

    def test_bad_identifier_includes_row_number(self):
        for bad in [None, {}, {"guid": 1}, {"guid": "  "}]:
            with self.subTest(row=bad), self.assertRaisesRegex(ValueError, "Listing 2"):
                listing_ids([{"guid": "a"}, bad])
