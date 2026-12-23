import unittest
from dataclasses import replace

from atlas.worlds.dyad import AgreementMonitor, Dyad, DyadConfig, ExchangeBus, Experience
from atlas.worlds.guardian import Packet


def experience(tick=0):
    return Experience("A","B","shared",tick,(Packet("A:sensory","shared",tick,1,.9),),.7,.1)


class TestDyad(unittest.TestCase):
    def test_two_full_instances_and_conserved_ledgers(self):
        model=Dyad(DyadConfig(steps=60,internal_peers=6))
        self.assertIsNot(model.a,model.b)
        self.assertIsNot(model.a.guardian,model.b.guardian)
        self.assertIsNot(model.a.aggregate.organism,model.b.aggregate.organism)
        self.assertIsNot(model.a.world,model.b.world)
        self.assertIsNot(model.a.sensors.rng[0],model.b.sensors.rng[0])
        result=model.run()
        self.assertEqual(result["organism_states"]["A"]["neural_populations"],18)
        self.assertEqual(result["organism_states"]["B"]["neural_populations"],18)
        self.assertEqual(result["organism_states"]["A"]["cord_states"],2401)
        self.assertEqual(result["organism_states"]["B"]["cord_states"],2401)
        self.assertNotEqual(model.a.aggregate.organism.activity,model.b.aggregate.organism.activity)
        for state in result["organism_states"].values():
            self.assertEqual(state["material_residual"],0)
            self.assertAlmostEqual(state["energy_residual"],0.,places=8)

    def test_shared_environment_is_not_shared_agent_state(self):
        model=Dyad(DyadConfig(steps=60,mode="isolated"))
        run=model.run()
        self.assertEqual([r["a"]["target"] for r in run["trace"]],[r["b"]["target"] for r in run["trace"]])
        self.assertNotEqual([r["a"]["observations"] for r in run["trace"]],
                            [r["b"]["observations"] for r in run["trace"]])

    def test_source_delay_and_direct_dedup(self):
        bus=ExchangeBus(DyadConfig(mode="dual"))
        message=experience()
        bus.send(message,0)
        bus.send(message,0)
        self.assertEqual(bus.count["duplicate_publication"],1)
        self.assertEqual(bus.receive("B",0),[])
        self.assertEqual(bus.receive("A",1),[])
        self.assertEqual(bus.receive("B",1),[message])
        self.assertEqual(bus.receive("B",2),[])
        self.assertEqual(bus.count["duplicate_delivery"],1)
        self.assertEqual(len(bus.archive),1)

    def test_source_cut_and_domain_validation(self):
        bus=ExchangeBus(DyadConfig(mode="source",source_cut=1))
        bus.send(experience(),0)
        self.assertEqual(bus.receive("B",2),[])
        self.assertEqual(bus.count["source_disconnected_receive"],1)
        with self.assertRaises(ValueError):
            bad=replace(experience(),measurements=(Packet("B:sensory","shared",0,1,.9),))
            bus.send(bad,0)
        with self.assertRaises(ValueError):
            bus.send(experience(4),0)

    def test_tick_order_invariance(self):
        c=DyadConfig(steps=60,mode="source")
        a,b=Dyad(c),Dyad(c)
        for _ in range(60):
            row1=a.step(("A","B"))
            row2=b.step(("B","A"))
            for name in ("a","b"):
                self.assertEqual(row1[name]["forecasts"],row2[name]["forecasts"])
                self.assertEqual(row1[name]["target"],row2[name]["target"])
            self.assertEqual(row1["source"],row2["source"])

    def test_dual_route_never_recounts_evidence(self):
        c=DyadConfig(steps=60,mode="direct",guard=False)
        a,b=Dyad(c),Dyad(replace(c,mode="dual"))
        a.run()
        b.run()
        for n in ("a","b"):
            self.assertEqual([r[n]["forecasts"]["guardian"] for r in a.trace],
                             [r[n]["forecasts"]["guardian"] for r in b.trace])
        self.assertGreater(b.bus.count["duplicate_delivery"],0)

    def test_unrelated_domains_reject_measurements_but_record_experience(self):
        c=DyadConfig(steps=60,mode="isolated",same_world=False)
        a,b=Dyad(c),Dyad(replace(c,mode="source"))
        a.run()
        b.run()
        for name in ("a","b"):
            self.assertEqual([r[name]["forecasts"]["guardian"] for r in a.trace],
                             [r[name]["forecasts"]["guardian"] for r in b.trace])
        self.assertGreater(b.a.domain_rejections,0)
        self.assertGreater(len(b.a.experiences),0)
        self.assertEqual(b.a.imported,0)

    def test_bidirectional_influence_and_source_cut(self):
        c=DyadConfig(steps=60,mode="source",source_cut=30)
        d=Dyad(c)
        d.run()
        self.assertGreater(d.a.imported,0)
        self.assertGreater(d.b.imported,0)
        self.assertEqual(d.trace[0]["a"]["social_imports"],0)
        self.assertEqual(d.trace[1]["b"]["social_imports"],0)
        self.assertGreater(d.trace[2]["a"]["social_imports"],0)
        self.assertEqual(d.trace[29]["a"]["social_imports"],d.trace[-1]["a"]["social_imports"])
        self.assertFalse(d.trace[30]["source_active"])

    def test_adaptive_requests_and_responses(self):
        d=Dyad(DyadConfig(steps=60,regime_a="high",regime_b="high",exchange="adaptive"))
        d.run()
        self.assertGreater(d.bus.count["requests_delivered"],0)
        self.assertGreater(d.bus.count["responses_delivered"],0)
        self.assertLess(d.bus.count["measurement_transmissions"],60*2*7)

    def test_monitor_detects_persistent_inversion_without_labels(self):
        monitor=AgreementMonitor()
        remote=Packet("B:sensory","shared",0,0,.9)
        for _ in range(20):
            monitor.observe(1,.9,remote)
        self.assertLessEqual(monitor.trust,.05)
        monitor=AgreementMonitor(False)
        for _ in range(20):
            monitor.observe(1,.9,remote)
        self.assertEqual(monitor.trust,1.)


if __name__=="__main__":
    unittest.main()
