"""Tests for the NEXUS -> existing ATLAS world-lab crosscheck."""
import math
import unittest

from atlas.worlds.nexus import design_review, measured_positive


def protocol():
    return {
        "version": "0.1.0",
        "mode": "synthetic",
        "models": [
            {"id": "a", "label": "A", "prior": 1, "bridge": "first"},
            {"id": "b", "label": "B", "prior": 1, "bridge": "second"},
        ],
        "tests": [
            {"id": "t", "label": "Test", "cost": 1, "predictions": {"a": .8, "b": .2},
             "sensitivity": 1, "specificity": 1},
        ],
        "observations": [{"ignored": True}],
    }


class TestNexusAdapter(unittest.TestCase):
    def test_measured_probability(self):
        self.assertAlmostEqual(measured_positive(.8, .8, .9), .66)

    def test_existing_engine_entropy(self):
        result = design_review({"protocol": protocol(), "analysis": {"posterior": [0, 1]}})
        expected = 1 + .8 * math.log2(.8) + .2 * math.log2(.2)
        self.assertAlmostEqual(result["ranking"][0]["expected_information_gain_bits"], expected)
        self.assertEqual(result["observations_used"], 0)
        self.assertFalse(result["operational_promotion"])

    def test_equivalent_mechanisms(self):
        p = protocol()
        p["tests"][0]["predictions"]["a"] = .2
        self.assertAlmostEqual(design_review(p)["ranking"][0]["expected_information_gain_bits"], 0)

    def test_bad_calibration_rejected(self):
        p = protocol()
        p["tests"][0]["sensitivity"] = 1.1
        with self.assertRaises(ValueError):
            design_review(p)

    def test_uninformative_measurement(self):
        p = protocol()
        p["tests"][0].update(sensitivity=.5, specificity=.5)
        self.assertAlmostEqual(design_review(p)["ranking"][0]["expected_information_gain_bits"], 0)


if __name__ == "__main__":
    unittest.main()
