import math
import unittest
from dataclasses import replace

from atlas.worlds.aggregate import (
    AggregateConfig,
    AggregateOrganism,
    Lattice,
    affine_fit,
    benchmark,
    crystal_budget,
    photon_channel,
    photon_statistics,
    published_optical_reference,
    published_psi_reference,
    simulate,
    structure_comparison,
)


class TestAggregate(unittest.TestCase):
    def test_default_shape_and_unique_indices(self):
        lattice = Lattice()
        self.assertEqual(lattice.n,343)
        self.assertEqual(len(lattice.labelled_groups()),7)
        for ix in range(lattice.n):
            self.assertEqual(lattice.index(*lattice.coordinate(ix)),ix)
        self.assertEqual(lattice.labelled_groups()[0]["principle"],"Corpo físico")
        self.assertEqual(Lattice(AggregateConfig(taxonomy="blavatsky")).labelled_groups()[0]["principle"],"Rupa / Sthula Sharira")

    def test_alternative_shape_and_degree(self):
        for mode in ("layered","flat","relabelled"):
            lattice=Lattice(AggregateConfig(bodies=5,levels=4,sublevels=3,topology=mode))
            self.assertEqual(lattice.n,60)
            for j,row in enumerate(lattice.rows):
                self.assertEqual(len(set(row)),6)
                self.assertNotIn(j,row)
                self.assertTrue(all(j in lattice.rows[k] for k in row))

    def test_blocking_and_propagation(self):
        a,b=Lattice(),Lattice(AggregateConfig(coupling=0))
        for k in range(120):
            a.step(.8 if k<10 else 0)
            b.step(.8 if k<10 else 0)
        self.assertGreater(a.readout(),0)
        self.assertEqual(b.readout(),0)
        self.assertGreater(b.state[0],0)
        self.assertTrue(all(-1<=v<=1 for v in a.state))

    def test_default_no_feedback_reproducible(self):
        a=simulate()
        b=simulate(AggregateConfig(coupling=0))
        self.assertEqual(a["physiology"],b["physiology"])
        self.assertEqual(a,simulate())
        self.assertEqual(a["node_states"],simulate(AggregateConfig(taxonomy="blavatsky"))["node_states"])
        self.assertEqual(a["state_count"],343)
        self.assertFalse(a["latent_states_are_physical_dimensions"])
        self.assertIsNone(a["subjective_experience_measure"])

    def test_optional_separate_bridges(self):
        c=AggregateConfig()
        a=simulate(c)
        for changes in ({"pineal_bridge":.7},{"optical_bridge":.7}):
            b=simulate(replace(c,**changes))
            self.assertNotEqual(a["node_states"],b["node_states"])
            self.assertEqual(a["physiology"],b["physiology"])
        self.assertNotEqual(a["physiology"],simulate(replace(c,feedback=.8))["physiology"])

    def test_stateful_snapshot(self):
        o=AggregateOrganism()
        o.step(.5)
        a=o.summary()
        o.step(.3)
        self.assertEqual(len(a["traces"]),1)
        self.assertEqual(len(o.summary()["traces"]),2)

    def test_known_structure_and_null(self):
        self.assertEqual(structure_comparison(70419,"7")["selected"],"7")
        self.assertEqual(structure_comparison(70419,"5")["selected"],"5")
        self.assertLessEqual(structure_comparison(70419,"null")["test_relative_improvement"],.05)
        self.assertEqual(affine_fit([1,2,3],[3,5,7]),(1,2))

    def test_detector_and_confound(self):
        a=photon_channel(70419)
        self.assertGreater(a["accuracy"],.75)
        self.assertGreater(photon_channel(70419,"leak")["accuracy"],.75)
        self.assertTrue(photon_channel(70419,"leak")["target_correlated_leak"])
        self.assertLess(abs(photon_channel(70419,"blocked")["accuracy"]-.5),.1)
        self.assertGreater(a["accuracy"]-photon_channel(70419,depth=5)["accuracy"],.1)

    def test_photon_count_statistics_not_phase(self):
        r=photon_statistics(70419)
        self.assertGreater(r["thermal_g2"]-r["poisson_g2"],.5)
        self.assertFalse(r["phase_measured"])

    def test_energy_ledger_no_pump(self):
        r=crystal_budget(1000,800,.3)
        self.assertEqual(r["harmonic_nm"],400)
        self.assertEqual(r["harmonic_photons"],150)
        self.assertLess(abs(r["residual_j"])/r["incoming_j"],1e-12)
        self.assertEqual(crystal_budget(0,conversion=1)["harmonic_photons"],0)

    def test_real_references_not_calibration(self):
        r=published_psi_reference()
        self.assertTrue(r["study3_interval_contains_chance"])
        self.assertEqual(r["data_type"],"published_aggregates_not_raw")
        b=published_optical_reference()
        self.assertFalse(b["anatomical_match"])
        self.assertFalse(b["unit_match"])
        self.assertTrue(math.isfinite(b["simulated_generic_emission_ratio"]))

    def test_benchmark_bookkeeping(self):
        r=benchmark(1)
        self.assertEqual(r["families"],23)
        self.assertEqual(r["evaluations"],r["met"]+r["not_met"])
        self.assertEqual(len(r["results"]),r["families"])

    def test_invalid_inputs(self):
        for c in (AggregateConfig(bodies=2),AggregateConfig(dt=0),AggregateConfig(feedback=float("nan")),
                  AggregateConfig(topology="unknown"),AggregateConfig(seed=True)):
            with self.assertRaises(ValueError):
                Lattice(c)
        with self.assertRaises(ValueError):
            Lattice().step(float("nan"))
        with self.assertRaises(ValueError):
            crystal_budget(-1)


if __name__=="__main__":
    unittest.main()
