import unittest

from job_market.skills import extract, skill_counts


class SkillTests(unittest.TestCase):
    def test_boundaries_and_punctuation(self):
        self.assertEqual(extract("JavaScript, NoSQL, GitHub, C++/C# and Node.js."),
                         ["C#", "C++", "JavaScript", "Node.js"])

    def test_aliases_count_once_per_description(self):
        report = skill_counts([
            {"description": "AWS, Amazon Web Services, PowerBI and Power BI"},
            {"description": "power bi + aws"},
        ])
        self.assertEqual(report["skill_counts"], {"AWS": 2, "Power BI": 2})
        self.assertEqual(report["skill_pairs"], [{"skills": ("AWS", "Power BI"), "count": 2}])
