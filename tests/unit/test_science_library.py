import unittest

from atlas.research.assimilation import research_capsule
from atlas.research.science_library import abba, bias_power, identifiability, instrument_calibration, synthetic_benchmark
from atlas.research.source_identity import SourceIndex, aliases, source_key


class ScienceTests(unittest.TestCase):
    def test_abba(self):
        self.assertEqual(abba([12, 11, 12, 15])["estimate"], 2)
        self.assertEqual(abba([0] * 4)["drift_moments"], [0, 0, 2])
        self.assertEqual(abba([0] * 8)["drift_moments"], [0, 0, 0])
        self.assertTrue(synthetic_benchmark()["cases"][0]["passed"])

    def test_power(self):
        self.assertAlmostEqual(bias_power(0, 1, 0, .05)["worst_case_power"], .05)
        self.assertLess(bias_power(3, 1, .5, .05)["worst_case_power"], bias_power(3, 1, 0, .05)["worst_case_power"])
        with self.assertRaises(ValueError):
            bias_power(3, 0, 0, .05)

    def test_intervals(self):
        self.assertFalse(identifiability([0, 1], [1, 2])["discriminating"])
        self.assertEqual(identifiability([0, 1], [2, 3])["gap"], 1)

    def test_calibration(self):
        self.assertEqual(instrument_calibration(0, 10, 1, 21, 11)["estimate"], 5)
        self.assertTrue(instrument_calibration(0, 10, 1, 21, 22)["extrapolation"])
        with self.assertRaises(ValueError):
            instrument_calibration(0, 10, 1, 1, 11)

    def test_source(self):
        self.assertEqual(source_key("DOI:10.1234/ABC"), source_key("https://doi.org/10.1234/abc"))
        self.assertEqual(source_key("https://example.com/p?id=2&utm_source=x"), source_key("https://example.com/p?id=2"))
        self.assertNotEqual(source_key("https://example.com/p?id=2"), source_key("https://example.com/p?id=3"))
        index = SourceIndex()
        index.add("one", aliases({"source_id": "10.1234/ABC", "source_url": "https://example.com/articles/p"}))
        self.assertEqual(index.match(aliases({"source_url": "https://doi.org/10.1234/abc"})), ["one"])
        self.assertEqual(index.match(aliases({"source_url": "https://example.com/articles/p"})), ["one"])

    def test_mutable_and_multi_claim_urls(self):
        for url in ("https://services.example.org/forecast.txt",
                    "https://github.com/org/repo/blob/main/docs/research/reports/day.md",
                    "https://example.org/program/challenges"):
            a = aliases({"source_id": "reading-1", "source_url": url})
            b = aliases({"source_id": "reading-2", "source_url": url})
            self.assertFalse(a & b)

    def test_capsule(self):
        result = research_capsule("a", ["source1"], ["m2", "m1"])
        self.assertTrue(result["approval_required"])
        self.assertEqual(result["dependency_edges"], [["m1", "m2"]])
        self.assertEqual(result, research_capsule("a", ["source1"], ["m1", "m2"]))


if __name__ == "__main__":
    unittest.main()
