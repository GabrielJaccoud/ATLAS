import math
import unittest
from dataclasses import replace

from atlas.worlds.organism import (
    N,
    Organism,
    Scenario,
    communication,
    isolated,
    latent_equivalence,
    material_ledger,
    paired,
    published_reference,
    scale_test,
    score_battery,
    simulate,
    teleportation,
)


class TestOrganism(unittest.TestCase):
    def test_stateful_and_reproducible(self):
        organism = Organism()
        organism.step()
        before = organism.summary()
        organism.step(.8)
        after = organism.summary()
        self.assertGreater(after["time_s"], before["time_s"])
        self.assertNotEqual(after["state"], before["state"])
        self.assertEqual(len(before["trace"]), 1)
        self.assertEqual(simulate(), simulate())
        self.assertEqual(len(after["state"]["activity"]), N)
        self.assertEqual(len(after["state"]["region_activity"]), 9)

    def test_energy_ledger_and_bounds(self):
        for config in (Scenario(), Scenario(resource_input=0), Scenario(dt=.1, stress=1)):
            r = simulate(config)
            self.assertLess(abs(r["energy_ledger"]["residual"]), 1e-10)
            self.assertGreaterEqual(r["energy_ledger"]["reserve"], 0)
            for sample in r["trace"]:
                self.assertTrue(all(0 <= x <= 1 and math.isfinite(x) for x in sample["activity"]))

    def test_isolation_and_indirect_body_route(self):
        c = isolated(Scenario())
        self.assertEqual(max(paired(c)[1:]), 0)
        self.assertGreater(max(paired(replace(c, body_feedback=1))[1:]), 0)

    def test_separate_channels(self):
        iso = isolated(Scenario())
        for channel in ("chemical", "electric", "magnetic", "optical"):
            self.assertGreater(paired(replace(iso, **{channel: .7}))[1], 0)
        self.assertGreater(paired(replace(iso, latent=.6))[-1], 0)
        self.assertEqual(Scenario().optical, 0)
        self.assertEqual(Scenario().latent, 0)
        self.assertEqual(Scenario().magnetic, 0)

    def test_optical_attenuation(self):
        c = replace(isolated(Scenario()), optical=.7)
        self.assertGreater(paired(replace(c, optical_depth=0))[1], paired(replace(c, optical_depth=5))[1])

    def test_glial_uptake_and_pineal(self):
        a = simulate()
        self.assertGreater(simulate(Scenario(glia=0))["state"]["glutamate"], a["state"]["glutamate"])
        self.assertGreater(a["hormones"]["melatonin"], simulate(Scenario(night_light=1))["hormones"]["melatonin"])

    def test_blind_communication_positive_null_and_leak(self):
        n = communication(43017, "null")
        p = communication(43017, "optical_mock")
        blocked = communication(43017, "blocked")
        self.assertEqual(n["hits"], blocked["hits"])
        self.assertGreater(p["accuracy"], .72)
        self.assertFalse(n["injected"])
        self.assertEqual(p["hits"], communication(43017, "leak")["hits"])

    def test_quantum_control(self):
        for theta in (0, .3, 1.7, math.pi):
            q = teleportation(theta, .8)
            self.assertAlmostEqual(q["with_classical_bits"], 1)
            self.assertAlmostEqual(q["without_classical_bits"], .5)
            self.assertAlmostEqual(sum(q["branch_probabilities"]), 1)
            self.assertEqual(q["matter_transported"], 0)

    def test_identifiability_and_mass_control(self):
        self.assertEqual(latent_equivalence(123), 0)
        self.assertAlmostEqual(material_ledger(123, True) - material_ledger(123), .04)
        a, b = scale_test(123)
        self.assertGreater(a, b)

    def test_battery_tracks_failures_and_all_replications(self):
        r = score_battery(1)
        self.assertGreaterEqual(r["test_families"], 30)
        self.assertEqual(r["family_replications"], r["met"] + r["not_met"])
        self.assertGreater(r["not_met"], 0)
        self.assertEqual(len({x["id"] for x in r["results"]}), r["test_families"])
        self.assertFalse(r["external_validation"])
        self.assertIsNone(r["subjective_experience_measure"])

    def test_published_aggregate_is_distinct_and_failure_retained(self):
        r = published_reference()
        self.assertEqual(r["data_type"], "published_aggregate_not_raw")
        self.assertEqual(r["hour3_test"]["observed_lux"], 38.89)
        self.assertFalse(r["hour3_test"]["exploratory_20pct_criterion_met"])

    def test_invalid_configs(self):
        for c in (Scenario(dt=0), Scenario(seed=True), Scenario(hour=24), Scenario(optical=float("nan"))):
            with self.assertRaises(ValueError):
                simulate(c)
        with self.assertRaises(ValueError):
            score_battery(0)


if __name__ == "__main__":
    unittest.main()
