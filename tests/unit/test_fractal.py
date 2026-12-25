import json
import tempfile
import unittest
from pathlib import Path
from atlas.worlds.fractal import (
    BODIES, CHAKRAS, RAYS, ARCHETYPES, Config, Network, PersistentNetwork,
    calibration_data, test_cases as make_cases, TRAIN, VERIFY, tension,
)
from atlas.worlds.mnemos import Memory, canonical, hash_obj

def advance(net,cycle,scenario="poison"):
    t=tension("ramp",cycle)
    priority=net.focus_routes()
    c=net.config
    net.teach(calibration_data(11+cycle,c,TRAIN[cycle],t,scenario,cycle,priority),
              calibration_data(301+cycle,c,VERIFY,t,scenario,cycle,priority),cycle,t,scenario)
    for j,case in enumerate(make_cases(601+cycle,8,t,scenario,cycle)):
        p=net.decide(case.goal,case.tape,"AB"[j%2])
        assert 0<=p<=1

class FractalTests(unittest.TestCase):
    def test_full_aggregate(self):
        c=Config(detailed=True)
        n=Network(c)
        self.assertEqual(len(n.nodes),24)
        self.assertEqual(len(BODIES),13)
        self.assertEqual(len(RAYS),12)
        self.assertEqual(len(ARCHETYPES),19)
        self.assertEqual(sum(len(s) for node in n.nodes.values() for s in node.substate),15288)
        advance(n,0)
        for node in n.nodes.values():
            self.assertEqual(set(node.centers()),set(CHAKRAS))
            self.assertEqual(len(node.state),13)
            self.assertTrue(all(0<=v<=1 for s in node.substate for v in s))
        self.assertEqual(n.audit["test_probes"],32)
        self.assertGreater(n.audit["peer_messages"],0)
        self.assertGreater(n.audit["cross_fractal_messages"],0)

    def test_no_cross_route(self):
        n=Network(Config(7,cross=False))
        advance(n,0)
        self.assertEqual(n.audit["cross_messages"],0)
        self.assertEqual(n.audit["cross_fractal_messages"],0)
        self.assertTrue(all(key[0]==key.split("->")[1][0] for key in n.links))

    def test_full_restart_private_and_shared(self):
        cfg=Config(12,detailed=True,focus=True)
        expected=Network(cfg)
        for c in range(2):
            advance(expected,c)
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"fractal.sqlite"
            with PersistentNetwork(p,cfg) as r:
                advance(r.net,0)
                initial=r.persist()
                self.assertTrue(r.memory.read("A",shared=True))
                self.assertTrue(r.memory.read("A"))
            with PersistentNetwork(p,cfg) as r:
                self.assertEqual(hash_obj(r.net.snapshot()),initial)
                advance(r.net,1)
                final=r.persist()
                self.assertEqual(final,hash_obj(expected.snapshot()))
                self.assertEqual({x["owner"] for x in r.memory.read("B")},{"B"})
                self.assertTrue(all("history" not in x["body"] for x in r.memory.read("B",shared=True)))
                self.assertEqual(r.persist(),final)
            with self.assertRaises(ValueError):
                PersistentNetwork(p,Config(7))

    def test_inherited_context_not_evidence(self):
        with tempfile.TemporaryDirectory() as tmp:
            with Memory(Path(tmp)/"parents.db") as parent, PersistentNetwork(Path(tmp)/"children.db") as child:
                public=parent.append("A","shared",0,"offer","offer-1",{"text":"shared"})
                parent.append("A","private",0,"offer","secret",{"text":"secret"})
                self.assertEqual(child.inherit(parent),1)
                self.assertEqual(child.net.ancestral,[public])
                self.assertTrue(all(not o.history for o in child.net.nodes.values()))

    def test_focus_equal_budget_and_conflicts(self):
        for q in (Config(1),Config(7),Config(12,focus=True),Config(14)):
            n=Network(q)
            advance(n,0)
            advance(n,1)
            self.assertEqual(n.audit["training_probes"],sum(TRAIN[:2]))
            self.assertEqual(n.audit["verification_probes"],VERIFY*2)
            self.assertEqual(n.audit["test_probes"],64)
            if q.fractals>1:
                self.assertGreater(n.audit["conflicting_lineages"],0)
            self.assertEqual(hash_obj(n.snapshot()),hash_obj(Network.restore(json.loads(canonical(n.snapshot()))).snapshot()))

    def test_echo_detection(self):
        n=Network(Config(12))
        # Force all channels identical; optimize among them, same lineage.
        advance(n,0,"echo")
        self.assertTrue(n.audit.get("rejected_duplicate_observations",0)>=0)
        # Direct construction: two test reads with identical lineage and bit
        # have no second independent likelihood in the gated path.
        tape={(key,f,j):(1,f"same-{f}") for key in n.nodes for f in range(2) for j in range(4)}
        n.decide("and",tape,"A")
        self.assertGreaterEqual(n.audit["rejected_duplicate_observations"],2)

if __name__=="__main__":
    unittest.main()
