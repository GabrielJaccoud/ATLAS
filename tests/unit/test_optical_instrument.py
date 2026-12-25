import unittest

from atlas.worlds.optical_instrument import compare, run, simulate, validate


class InstrumentTests(unittest.TestCase):
    def test_repeatable_and_calibrated(self):
        a=run(123)
        self.assertEqual(a,run(123))
        self.assertEqual(a["heldout_records"],2048)
        self.assertTrue(0<=a["alpha"]<=1.5)
        for row in a["methods"].values():
            self.assertLessEqual(row["calibration"]["fpr"],.05+1e-9)
            self.assertTrue(0<=row["heldout"]["tpr"]<=1)

    def test_reject_overlap_and_invalid(self):
        fit=simulate(12,"quiet","fit",48)
        cal=simulate(12,"quiet","cal",48)
        test=simulate(12,"quiet","eval",48)
        with self.assertRaises(ValueError):
            compare(fit,cal,cal)
        with self.assertRaises(ValueError):
            validate({"id":"x","truth":True,"pairs":[[1]*4]*8})
        with self.assertRaises(ValueError):
            validate({"id":"x","truth":0,"pairs":[[-1]*4]*8})
        self.assertEqual(len(compare(fit,cal,test)["methods"]),4)
