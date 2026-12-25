import json
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path

from atlas.worlds.ecosystem import (
    Ecosystem, Policy, NODES, PROBES, TRAIN, VERIFY, SensorPlant, cases,
    learn_rows, profile, step, run_persistent, goal_probability,
)
from atlas.worlds.mnemos import canonical, hash_obj


class EcosystemTests(unittest.TestCase):
    def test_diverse_trajectories_equal_cost(self):
        for n in NODES:
            diverse=learn_rows(42,n,0,"stable",True)
            uniform=learn_rows(42,n,0,"stable",False)
            self.assertEqual(len(diverse),len(uniform))
            self.assertEqual(len(diverse),TRAIN[0])
            self.assertGreater(sum(r[0]==profile(n)[0] for r in diverse),
                               sum(r[0]==profile(n)[0] for r in uniform))
            self.assertEqual(len({r[0] for r in diverse}),12)
        self.assertNotEqual(learn_rows(42,NODES[0],0,"stable",True),
                            learn_rows(42,NODES[-1],0,"stable",True))

    def test_ascending_changes_real_parent_model(self):
        a,b=Ecosystem(),Ecosystem(replace(Policy(),ascent=False))
        a.teach(52,0,"low","stable")
        b.teach(52,0,"low","stable")
        self.assertGreater(a.audit["ascending_updates"],0)
        self.assertEqual(b.audit["ascending_updates"],0)
        self.assertNotEqual(a.parent,b.parent)
        self.assertNotEqual(a.parent["A"],a.parent["B"])
        self.assertEqual(a.history,b.history)
        self.assertEqual(a.audit["verify"],len(NODES)*12*3*VERIFY)
        self.assertTrue(all(r[6]>.002 for r in a.revisions))
        self.assertTrue(all(r[0]<12 for rows in a.history.values() for r in rows))

    def test_coalitions_and_cocreative_routing(self):
        a=Ecosystem()
        step(a,61,0,"low","stable")
        self.assertGreater(a.audit["multi_agent_decisions"],0)
        self.assertGreater(a.audit["cross_delivered"],0)
        self.assertGreater(len(a.edge),0)
        self.assertGreater(a.audit["counterfactuals"],0)
        self.assertNotIn("target",a.projections[0])
        solo=Ecosystem(replace(Policy(),cocreate=False))
        step(solo,61,0,"low","stable")
        self.assertEqual(solo.audit["multi_agent_decisions"],0)
        self.assertEqual(solo.audit["probe"],a.audit["probe"])
        off=Ecosystem(replace(Policy(),coalition=False))
        step(off,61,0,"low","stable")
        self.assertFalse(off.edge)

    def test_homeostasis_bounded_cost(self):
        a,b=Ecosystem(),Ecosystem(replace(Policy(),homeostasis=False))
        a.teach(23,0,"high","shift")
        b.teach(23,0,"high","shift")
        self.assertEqual(a.audit["stress_before_milli"],b.audit["stress_before_milli"])
        self.assertGreater(a.audit["support_events"],0)
        self.assertLessEqual(a.audit["support_events"],6)
        self.assertLess(sum(a.stress.values()),sum(b.stress.values()))
        self.assertTrue(all(0<=x<=1 for x in a.stress.values()))

    def test_null_channel_and_fixed_probe_budget(self):
        a=Ecosystem(replace(Policy(),channel="null"))
        a.teach(30,0,"low","stable")
        case=cases(54,0,"stable","low",1)[0]
        plant=SensorPlant(case,0,"stable")
        result=a.decide(case.domain,case.goal,plant,"A")
        self.assertEqual(result,goal_probability(case.goal,[.5]*3))
        self.assertEqual(plant.reads,PROBES)
        self.assertEqual(a.audit["packet_delivered"],0)

    def test_conflicting_projection_not_accepted(self):
        a=Ecosystem()
        a.teach(42,0,"low","shift")
        a.teach(43,1,"low","shift")
        self.assertGreater(a.audit["quarantined_lineages"],0)
        self.assertFalse(any(int(r[1][2:])-1 in range(0,12,4) and r[1][0]=="A" for r in a.revisions))
        self.assertEqual(a.audit["duplicate_reports"],2*a.audit["quarantined_lineages"])

    def test_multiscale_transfer_and_no_test_training(self):
        a=Ecosystem()
        a.teach(44,0,"low","stable")
        before=hash_obj(a.history)
        held=cases(47,0,"stable","low",13)[12]
        self.assertEqual(held.domain,12)
        a.decide(held.domain,held.goal,SensorPlant(held,0,"stable"),"B")
        self.assertEqual(before,hash_obj(a.history))
        self.assertAlmostEqual(a.parent["A"]["A:01"][12][0],
                               sum(a.parent["A"]["A:01"][d][0] for d in range(3))/3)
        raw=json.loads(canonical(a.snapshot()))
        self.assertEqual(hash_obj(Ecosystem.restore(raw).snapshot()),hash_obj(raw))

    def test_adaptive_curriculum_respects_identity_and_budget(self):
        a=Ecosystem(replace(Policy(),adaptive_curriculum=True))
        for c in range(3):
            a.teach(90+c,c,"low","shift")
        self.assertGreater(a.audit["curriculum_changes"],0)
        for n in NODES:
            self.assertEqual(len(a.history[n]),sum(TRAIN[:3]))
            self.assertEqual(len(a.curriculum[n]),3)
            self.assertTrue(all(d//3==profile(n)[0]//3 for d,_ in a.curriculum[n]))

    def test_persistent_restart(self):
        with tempfile.TemporaryDirectory() as tmp:
            a,b=Path(tmp)/"a.sqlite",Path(tmp)/"b.sqlite"
            policy=Policy(detailed=True)
            run_persistent(a,seed=42,steps=1,policy=policy)
            resumed=run_persistent(a,seed=42,steps=1,policy=policy)
            continuous=run_persistent(b,seed=42,steps=2,policy=policy)
            self.assertEqual(resumed["ecosystem"]["state_hash"],continuous["ecosystem"]["state_hash"])


if __name__=="__main__":
    unittest.main()
