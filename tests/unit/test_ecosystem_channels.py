import unittest

from atlas.worlds.ecosystem_channels import sweep


class ChannelTests(unittest.TestCase):
    def test_signal_degrades_and_null_baseline(self):
        data=sweep(seed=33,n=5000)
        optical=data["results"][:5]
        radio=data["results"][5:]
        self.assertLess(optical[0]["ber"],.03)
        self.assertGreater(optical[-1]["ber"],.45)
        self.assertLess(radio[0]["ber"],.02)
        self.assertGreater(radio[-1]["ber"],.45)
        self.assertGreater(optical[0]["mutual_information_bits"],optical[-1]["mutual_information_bits"])
        for r in radio:
            self.assertLess(abs(r["ideal_ber"]-r["ber"]),.025)
        self.assertFalse(data["matched_energy"])


if __name__=="__main__":
    unittest.main()
