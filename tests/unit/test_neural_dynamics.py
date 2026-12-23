import math
import unittest
from dataclasses import replace

from atlas.worlds.neural_dynamics import Config, benchmark, bell_demo, endocrine_profile, simulate


class TestNeuralDynamics(unittest.TestCase):
    def test_seed_reproducibility(self):
        self.assertEqual(simulate(Config()),simulate(Config()))

    def test_correlation_does_not_imply_causal_influence(self):
        result=simulate(Config(architecture="isolated",coupling=0,shared_drive=.45))
        self.assertGreater(result["metrics"]["mean_pair_correlation"],.8)
        self.assertEqual(result["metrics"]["perturbation_remote"],0)

    def test_network_propagates_virtual_perturbation(self):
        result=simulate(Config())
        self.assertGreater(result["metrics"]["perturbation_remote"],.0001)
        self.assertGreater(result["metrics"]["perturbation_local"],0)

    def test_optical_hypothesis_default_is_off_and_blockable(self):
        base=Config(architecture="isolated",coupling=0,optical_gain=.4)
        self.assertGreater(simulate(base)["metrics"]["perturbation_remote"],0)
        self.assertEqual(simulate(replace(base,optical_block=True))["metrics"]["perturbation_remote"],0)
        self.assertEqual(simulate(replace(base,optical_gain=0))["metrics"]["perturbation_remote"],0)
        self.assertEqual(simulate(replace(base,source_rate=0))["metrics"]["perturbation_remote"],0)

    def test_endocrine_direction_and_separate_clocks(self):
        a=simulate(Config(hour=2))
        b=simulate(Config(hour=2,night_light=1))
        c=simulate(Config(hour=12))
        self.assertGreater(a["selected_endocrine"]["melatonin"],b["selected_endocrine"]["melatonin"])
        self.assertGreater(a["selected_endocrine"]["melatonin"],c["selected_endocrine"]["melatonin"])
        self.assertEqual(len(a["endocrine"]),120)
        # Organoid-free endocrine overlay does not alter neural simulation.
        self.assertEqual(a["neural"],c["neural"])

    def test_hpa_feedback_and_stress_response(self):
        a=endocrine_profile(Config(stress=0))
        b=endocrine_profile(Config(stress=1))
        self.assertGreater(sum(x["cortisol"] for x in b),sum(x["cortisol"] for x in a))

    def test_brain_architecture_and_hormone_context(self):
        a=simulate(Config(architecture="brain",hour=2))
        b=simulate(Config(architecture="brain",hour=12))
        self.assertEqual(len(a["labels"]),9)
        self.assertNotEqual(a["neural"],b["neural"])
        self.assertIn("thalamus",a["labels"])

    def test_photon_budget_and_attenuation(self):
        a=simulate(Config(optical_depth=0))
        b=simulate(Config(optical_depth=5))
        o=a["optics"]
        self.assertGreater(o["emitted_expected"],o["detected_signal_expected"])
        self.assertAlmostEqual(o["total_expected"],o["detected_signal_expected"]+o["background_expected"])
        self.assertGreater(o["detected_signal_expected"],b["optics"]["detected_signal_expected"])
        # Changing optical observation does not change neural truth if feedback off.
        self.assertEqual(a["neural"],b["neural"])
        self.assertEqual(simulate(Config(source_rate=0))["optics"]["detected_signal_expected"],0)

    def test_numerical_bounds_and_toy_plasticity(self):
        r=simulate(Config(inhibition=.2,coupling=2,plasticity=.5,optical_gain=.5,source_rate=10000))
        for x in r["neural"]:
            self.assertTrue(all(0<=v<=1 and math.isfinite(v) for k in ("exc","inh","redox") for v in x[k]))
        self.assertTrue(all(v>=0 and math.isfinite(v) for row in r["final_weights"] for v in row))

    def test_step_sensitivity(self):
        a=simulate(Config(noise=0,dt=.01))["metrics"]["perturbation_remote"]
        b=simulate(Config(noise=0,dt=.005))["metrics"]["perturbation_remote"]
        self.assertLess(abs(a-b)/b,.05)  # specific default case, not general convergence proof

    def test_bell_no_signalling_and_normalization(self):
        a,b=bell_demo(0,0),bell_demo(math.pi/2,0)
        self.assertAlmostEqual(sum(a["joint"].values()),1)
        self.assertAlmostEqual(a["marginal_b_plus"],.5)
        self.assertAlmostEqual(b["marginal_b_plus"],.5)
        self.assertNotEqual(a["correlation"],b["correlation"])

    def test_invalid_and_claim_guards(self):
        for c in (Config(dt=0),Config(optical_gain=float("nan")),Config(organoids=True),Config(hour=24),Config(optical_block=1)):
            with self.assertRaises(ValueError):
                simulate(c)
        r=simulate(Config())
        self.assertIsNone(r["consciousness_measure"])
        self.assertFalse(r["operational_promotion"])

    def test_benchmark_known_nulls(self):
        result=benchmark()
        self.assertTrue(result["checks"]["latent_relabel_identical"])
        self.assertEqual(result["checks"]["bell_marginal_delta"],0)
        self.assertFalse(result["empirical_validation"])


if __name__=="__main__":
    unittest.main()
