import unittest

from atlas.worlds.guardian import (
    CordNetwork, FractalField, GuardianFilter, GuardianOrganism, Packet, SourceBus,
    benchmark, bell_control, exact_oracle_bound, lower_bound_error, replay,
)
from atlas.worlds.integration import IntegrationConfig, simulate


class TestGuardian(unittest.TestCase):
    def test_source_is_information_until_retrieved(self):
        bus=SourceBus(delay=2)
        packet=Packet("independent_peer","world",0,1,.78)
        self.assertTrue(bus.publish(packet,0))
        self.assertFalse(bus.publish(packet,0))
        self.assertEqual(len(bus.archive),1)
        self.assertEqual(bus.receive(0,"world"),[])
        self.assertEqual(bus.receive(1,"world"),[])
        self.assertEqual(bus.receive(2,"world"),[packet])
        self.assertEqual(bus.receive(3,"world"),[])
        self.assertEqual(bus.count["activated"],1)

    def test_source_domain_and_severed_control(self):
        bus=SourceBus(delay=2)
        bus.publish(Packet("independent_peer","other",0,1,.78),0)
        bus.publish(Packet("independent_peer","world",1,1,.78),1)
        self.assertEqual(bus.receive(2,"world"),[])
        self.assertEqual(bus.receive(3,"world",connected=False),[])
        with self.assertRaises(ValueError):
            bus.publish(Packet("independent_peer","world",7,1,.78),5)
        self.assertEqual(bus.count["rejected"],2)

    def test_fixed_lag_replay_no_double_count(self):
        a,b=GuardianFilter(),GuardianFilter()
        obs={"sensory":0,"electrical":None,"optical":None,"latent":None}
        rel={"sensory":.7}
        p=Packet("independent_peer","world",0,1,.85)
        for tick in range(3):
            a.update(obs,rel)
            b.update(obs,rel,[p,p] if tick==2 else [])
        self.assertEqual(b.accepted,1)
        self.assertEqual(b.rejected,1)
        self.assertGreater(sum(b.joint[1::2]),sum(a.joint[1::2]))
        self.assertAlmostEqual(sum(b.joint),1.)
        # Fresh or unknown-source data cannot be smuggled in as delayed evidence.
        b.update(obs,rel,[Packet("self","world",1,1,.9),
                          Packet("independent_peer","world",3,1,.9)])
        self.assertEqual(b.rejected,3)

    def test_artifact_dedup(self):
        a,b=GuardianFilter(shared=True),GuardianFilter(shared=True)
        rel={"sensory":.8,"electrical":.7,"optical":.7}
        for _ in range(5):
            p=a.update({"sensory":1,"electrical":0,"optical":0},rel)
            q=b.update({"sensory":1,"electrical":0},rel)
            self.assertEqual(p,q)

    def test_detector_learns_sign_without_labels(self):
        f=GuardianFilter()
        rel={"sensory":.95,"electrical":.85,"optical":.85}
        for t in range(100):
            x=t//6%2
            f.update({"sensory":x,"electrical":1-x,"optical":1-x},rel)
        self.assertGreater(f.polarity["electrical"],.9)
        self.assertGreater(f.polarity["optical"],.9)

    def test_cords_connect_every_node_and_delay_source(self):
        n=CordNetwork()
        self.assertEqual(n.n,343)
        self.assertEqual(sum(map(len,n.links)),2*342)
        visited={0}
        frontier=[0]
        while frontier:
            for cell in n.links[frontier.pop()]:
                if cell not in visited:
                    visited.add(cell)
                    frontier.append(cell)
        self.assertEqual(len(visited),343)
        impulse=[0.]*343
        impulse[0]=1.
        self.assertEqual(n.step(impulse),0.)
        self.assertGreater(n.step(impulse),0.)
        self.assertNotEqual(n.state[0],n.state[49])
        for _ in range(20):
            n.step([0.]*343,physical_connected=False,gold_connected=False)
        self.assertTrue(all(-1<=v<=1 for v in n.state))

    def test_shared_fractals_causal_propagation(self):
        enabled,disabled=FractalField(7),FractalField(7,gold=0.)
        impulse=[0.]*343
        impulse[0]=1.
        drives=[impulse]+[[0.]*343 for _ in range(6)]
        self.assertEqual(enabled.step(drives),0.)
        self.assertEqual(enabled.cells[1].state[0],0.)
        self.assertGreater(enabled.step(drives),0.)
        self.assertEqual(enabled.cells[1].state[0],0.)
        enabled.step(drives)
        self.assertGreater(enabled.cells[1].state[0],0.)
        for _ in range(3):
            disabled.step(drives)
        self.assertEqual(disabled.cells[1].state[0],0.)
        self.assertEqual(sum(cell.n for cell in enabled.cells),2401)

    def test_live_controller_and_cut(self):
        c=IntegrationConfig(steps=60,regime="low")
        m=GuardianOrganism(c,peer=True,cut_tick=30)
        r=m.run()
        self.assertEqual(len(r["trace"]),60)
        self.assertIn("guardian",r["trace"][0]["forecasts"])
        self.assertEqual(r["trace"][0]["accepted_packets"],0)
        self.assertEqual(r["trace"][2]["accepted_packets"],1)
        self.assertEqual(r["trace"][29]["accepted_packets"],r["trace"][-1]["accepted_packets"])
        self.assertFalse(r["trace"][-1]["physical_link_connected"])
        self.assertEqual(r["material_ledger"]["residual"],0)
        self.assertAlmostEqual(r["energy_ledger"]["residual"],0.,places=8)

    def test_unrelated_source_cannot_improve_prediction(self):
        c=IntegrationConfig(steps=60)
        b=simulate(c)
        a,_=replay(c,b)
        z,stats=replay(c,b,peer=True,same_domain=False)
        self.assertEqual(a,z)
        self.assertEqual(stats["accepted"],0)
        self.assertGreater(stats["source"]["rejected"],0)

    def test_multiple_delayed_origins(self):
        m=GuardianOrganism(IntegrationConfig(steps=60,regime="low"),peer=True,peers=6)
        m.run()
        self.assertEqual(len(m.fields.cells),7)
        self.assertEqual(m.trace[2]["accepted_packets"],6)
        self.assertEqual(m.guardian.accepted,58*6)

    def test_cellular_live_matches_offline_and_uses_explicit_local_information(self):
        c=IntegrationConfig(steps=60,regime="ramp")
        base=simulate(c)
        rows,_=replay(c,base,peer=True,peers=6,common_fault=True,local_cells=True)
        live=GuardianOrganism(c,peer=True,peers=6,local_cells=True)
        live.run()
        self.assertEqual([r["forecasts"]["guardian"] for r in rows],
                         [r["forecasts"]["guardian"] for r in live.trace])
        self.assertEqual([r["target"] for r in rows],[r["target"] for r in live.trace])

    def test_bell_no_signalling_reference(self):
        b=bell_control()
        self.assertAlmostEqual(b["chsh"],2*(2**.5))
        self.assertTrue(b["no_signalling"])
        self.assertFalse(b["experimental_measurement"])
        for row in b["settings"].values():
            self.assertAlmostEqual(row["mass"],1.)
        self.assertGreater(exact_oracle_bound("low",6),0.)
        self.assertGreater(exact_oracle_bound("ramp",6),exact_oracle_bound("low",6))

    def test_nonzero_information_bound(self):
        self.assertGreater(lower_bound_error({"sensory":.9,"electrical":.79,"optical":.66}),0.)

    def test_benchmark_preserves_history(self):
        b=benchmark(1,1)
        self.assertEqual(b["summary"]["historical"]["comparisons"],28)
        self.assertEqual(b["summary"]["unseen"]["comparisons"],28)
        self.assertFalse(b["external_validation"])


if __name__=="__main__":
    unittest.main()
