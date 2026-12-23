import unittest
from dataclasses import replace

from atlas.worlds.integration import (
    FusionMemory, IntegratedOrganism, IntegrationConfig, World, benchmark,
    calibrate, decision, simulate,
)


class TestIntegration(unittest.TestCase):
    def test_config_and_default_isolation(self):
        c = IntegrationConfig()
        c.validate()
        for invalid in (replace(c, steps=0), replace(c, dt=.5),
                        replace(c, regime="unknown"), replace(c, latent_channel=True)):
            with self.assertRaises(ValueError):
                invalid.validate()
        a = simulate(c)
        self.assertEqual(a["state_count"], 343)
        self.assertEqual(len(a["trace"]), 120)
        self.assertTrue(all(r["observations"]["latent"] is None for r in a["trace"]))
        self.assertTrue(all(r["latent_feedback"] == r["pineal_input"] == r["optical_input"] == 0
                            for r in a["trace"]))
        self.assertFalse(a["external_validation"])

    def test_seed_reproduction(self):
        c = IntegrationConfig(seed=42)
        self.assertEqual(simulate(c), simulate(c))
        self.assertNotEqual(simulate(c)["trace"], simulate(replace(c, seed=43))["trace"])

    def test_conservation_and_clocks(self):
        run = simulate()
        self.assertAlmostEqual(run["energy_ledger"]["residual"], 0, places=8)
        self.assertEqual(run["material_ledger"]["residual"], 0)
        self.assertAlmostEqual(run["trace"][-1]["t"], 6)
        self.assertEqual(len(run["physiology"]["trace"]), len(run["trace"]))
        for row in run["trace"]:
            self.assertEqual(row["material_reserve"]+row["material_visible"], 100)
            self.assertTrue(all(0 <= p <= 1 for p in row["forecasts"].values()))
            self.assertTrue(all(-1 <= x <= 1 for x in row["groups"]))

    def test_material_actuation_is_bounded(self):
        w = World(53)
        for _ in range(200):
            w.act(1)
        self.assertEqual((w.reserve, w.visible), (0, 100))
        for _ in range(200):
            w.act(0)
        self.assertEqual((w.reserve, w.visible), (100, 0))
        self.assertEqual(simulate(IntegrationConfig(actuation=False))["material_ledger"]["work"], 0)

    def test_observation_only_inference_and_memory(self):
        rates = {"sensory": .8, "electrical": .8, "optical": .8}
        a = FusionMemory("adaptive", rates, "medium")
        b = FusionMemory("memory", rates, "medium")
        sensor = {"sensory": 1, "electrical": None, "optical": None}
        self.assertAlmostEqual(a.update(sensor), b.update(sensor))
        self.assertGreater(b.update(sensor), a.update(sensor))
        for _ in range(60):
            b.update(sensor)
        self.assertEqual(len(b.episodes), 32)
        self.assertEqual(decision(.5), None)
        self.assertEqual(decision(.8), 1)

    def test_known_duplicate_is_not_independent_evidence(self):
        rates = {"sensory": .7, "electrical": .7, "optical": .7}
        single = {"sensory": 1, "electrical": 1, "optical": None}
        duplicate = single | {"optical": 1}
        a = FusionMemory("adaptive", rates, "shared_artifact")
        b = FusionMemory("adaptive", rates, "shared_artifact")
        self.assertEqual(a.update(single), b.update(duplicate))
        naive = FusionMemory("naive", rates, "shared_artifact")
        self.assertGreater(naive.update(duplicate), naive.update(single))

    def test_shift_and_injected_control_calibration(self):
        high = IntegrationConfig(regime="high")
        self.assertEqual(calibrate(high), calibrate(replace(high, regime="blind_shift")))
        active = simulate(IntegrationConfig(regime="injected_control", latent_channel=True))
        self.assertIn("latent", active["calibrated_reliability"])
        self.assertTrue(all(r["observations"]["latent"] in (0, 1) for r in active["trace"]))

    def test_bridge_ablation_and_tension_ramp(self):
        base = simulate()
        altered = simulate(IntegrationConfig(latent_feedback=.8,pineal_bridge=.7,optical_bridge=.7))
        self.assertEqual([r["target"] for r in base["trace"]], [r["target"] for r in altered["trace"]])
        self.assertNotEqual(base["trace"][-1]["latent_readout"], altered["trace"][-1]["latent_readout"])
        self.assertNotEqual(base["trace"][-1]["neural"], altered["trace"][-1]["neural"])
        ramp = simulate(IntegrationConfig(regime="ramp"))
        self.assertEqual([r["phase"] for r in ramp["trace"]][::40], ["low", "medium", "high"])
        self.assertEqual(len(ramp["phase_calibrations"]), 3)
        self.assertEqual(ramp["trace"][-1]["tension"], .85)

    def test_step_limit_and_benchmark(self):
        model = IntegratedOrganism(IntegrationConfig(steps=60))
        self.assertEqual(model.summary()["metrics"], {})
        model.run()
        with self.assertRaises(RuntimeError):
            model.step()
        b = benchmark(1)
        self.assertEqual(b["simulated_runs"], 7)
        self.assertEqual(b["total_model_runs"], 8)
        self.assertEqual(b["criteria"], b["met"]+b["not_met"])
        self.assertEqual(len(b["criteria_results"]), b["criteria"])
        self.assertFalse(b["external_validation"])


if __name__ == "__main__":
    unittest.main()
