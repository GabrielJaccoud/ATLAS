import unittest
from benchmark import run
class TestMFC(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.r=run()
    def test_disordered(self): self.assertEqual(self.r["phase"][0]["fraction_at_zero"],1.)
    def test_ordered(self): self.assertGreater(self.r["phase"][1]["fraction_at_unit"],.99)
    def test_context_controls(self):
        d=self.r["memory"]["scores"]
        self.assertEqual(d["baseline"],d["retrieval_only"])
        self.assertEqual(d["baseline"],d["context_only"])
    def test_same_fit(self): self.assertLess(self.r["memory"]["max_training_difference"],1e-12)
    def test_transfer(self):
        d=self.r["memory"]["scores"]
        self.assertGreater(d["inhibitory_learning"]["new_context"]-d["overwrite"]["new_context"],.1)
    def test_naive_false_positive(self): self.assertGreater(self.r["common_driver"][0]["methods"]["naive"]["rejection"],.99)
    def test_good_adjustment(self): self.assertLess(abs(self.r["common_driver"][0]["methods"]["adjust_true_driver"]["rejection"]-.05),.02)
    def test_noisy_proxy(self): self.assertGreater(self.r["common_driver"][0]["methods"]["adjust_noisy_proxy"]["rejection"],.9)
    def test_power(self): self.assertGreater(self.r["common_driver"][1]["methods"]["adjust_true_driver"]["rejection"],.85)
    def test_rotation(self): self.assertLess(self.r["latent_layers"]["rotation_max_delta"],1e-12)
    def test_hidden_extra(self): self.assertEqual(self.r["latent_layers"]["extra_hidden_state_max_delta"],0.)
if __name__=="__main__": unittest.main()
