import json
import sqlite3
import tempfile
import unittest
from pathlib import Path

from atlas.worlds.habitat import ACTORS, DOMAINS, POLICY, Habitat, measurements, run_persistent as habitat_run
from atlas.worlds.metanexus import (
    CONFIG, MODES, MetaHabitat, calibrated, load_meta, method_evidence, probe_rows,
    receipt_origin, run_persistent, state_of,
)
from atlas.worlds.mnemos import Memory, canonical, hash_obj


class MetaTests(unittest.TestCase):
    def test_assessment_states(self):
        self.assertEqual(state_of(.99,0,False),"verify")
        self.assertEqual(state_of(.90,0,True),"learn")
        self.assertEqual(state_of(.1,0,True),"stable")
        self.assertEqual(state_of(.1,5,True),"verify")
        self.assertEqual(state_of(.5,0,True),"verify")
        self.assertLess(calibrated(.95,{"4":[12,0]}),.95)
        self.assertGreater(calibrated(.05,{"0":[12,12]}),.05)

    def test_splits_and_pure_evaluation(self):
        args=(1,"A","gravity",1,"stable")
        rows=[probe_rows(*args,"diagnose",8),measurements(*args,"train",8),
              measurements(*args,"select",8),probe_rows(*args,"meta_confirm",12),
              measurements(*args,"final",12,noise=0.)]
        self.assertEqual(len({r[:2] for group in rows for r in group}),48)
        h=MetaHabitat()
        h.step(1,"high","stable")
        before=hash_obj(h.snapshot())
        self.assertEqual(h.evaluate(1,"stable")["n"],26*8*12)
        self.assertEqual(hash_obj(h.snapshot()),before)
        self.assertEqual(len(h.report()["individuals"]),26)
        self.assertEqual(len(h.assessments),len(ACTORS))

    def test_budget_and_calibration(self):
        for mode in MODES:
            h=MetaHabitat(mode)
            for _ in range(4):
                h.step(19,"high","shift")
            self.assertEqual(h.audit["energy_spent"],80)
            self.assertEqual(h.audit["attempted_labels"],80*POLICY.observations)
            self.assertEqual(h.audit["candidate_tools"],80*POLICY.candidates)
            self.assertEqual(sum(n for b in h.calibration.values() for n,_ in b.values()),80)
            self.assertEqual(len(h.method_receipts),80)
            self.assertTrue(all(set(m)<=set(DOMAINS) for m in h.assessments.values()))
            self.assertEqual(len(h.method_trials),80)
            self.assertTrue(all(0<=r["reward"]<=1 for r in h.method_receipts))
            if mode!="collective":
                self.assertFalse(h.method_registry)
                self.assertEqual(h.meta_audit["peer_changed_choice"],0)

    def test_independence_and_negative_results(self):
        def receipt(actor,cycle=1,reward=.7):
            r={"session":"S","actor":actor,"domain":"gravity","cycle":cycle,
               "state":"learn","action":"refine","reward":reward,"accepted":reward>0}
            return {**r,"origin":receipt_origin(r)}
        actors=[a for a in ACTORS if a.startswith("A")][:3]+[a for a in ACTORS if a.startswith("B")][:3]
        rs=[receipt(a) for a in actors]
        failed=receipt(actors[0],cycle=2,reward=0.)
        records=rs+[rs[0],failed]
        evidence,conflicts=method_evidence(records,"S",3)
        item=evidence["learn|refine"]
        self.assertFalse(conflicts)
        self.assertEqual(item["attempts"],7)
        self.assertAlmostEqual(item["mean_reward"],(.35+5*.7)/6)
        other,_=method_evidence(records,"S",3,actors[0])
        self.assertNotIn(actors[0],other["learn|refine"]["actors"])
        conflict={**rs[0],"reward":.1}
        changed,conflicts=method_evidence(records+[conflict],"S",3)
        self.assertIn(rs[0]["origin"],conflicts)
        self.assertNotIn(rs[0]["origin"],changed["learn|refine"]["sources"])
        self.assertFalse(method_evidence(rs[:3],"S",3)[0])
        self.assertFalse(method_evidence(rs,"S",1)[0])
        self.assertFalse(method_evidence(rs,"S",11)[0])

    def test_restart_and_inheritance(self):
        with tempfile.TemporaryDirectory() as d:
            a,b,c=(Path(d)/x for x in ("a.db","b.db","c.db"))
            run_persistent(a,21,2)
            resumed=run_persistent(a,21,2)
            direct=run_persistent(b,21,4)
            self.assertEqual(resumed["digest"],direct["digest"])
            previous=habitat_run(c,21,2,"cooperative","ramp","shift")
            with Memory(c) as mem:
                row=mem.db.execute("SELECT payload FROM habitat_state ORDER BY cycle DESC LIMIT 1").fetchone()
                old=Habitat.restore(json.loads(row[0]))
                h=load_meta(mem,"collective",True)
                self.assertEqual(old.models,h.models)
                self.assertEqual(h.ancestor["digest"],previous["digest"])
                self.assertEqual(h.cycle,1)
                self.assertFalse(any(h.assessments.values()))
            report=run_persistent(c,21,1,inherit=True)
            self.assertEqual(report["cycle"],2)
            with Memory(c) as mem:
                self.assertEqual(mem.db.execute("SELECT digest FROM habitat_state ORDER BY cycle DESC LIMIT 1").fetchone()[0],previous["digest"])
                with self.assertRaises(sqlite3.IntegrityError):
                    mem.db.execute("DELETE FROM meta_state")
            with self.assertRaises(ValueError):
                run_persistent(a,22,1)
            with self.assertRaises(ValueError):
                run_persistent(a,21,1,mode="local")

    def test_policy_integrity(self):
        h=MetaHabitat()
        raw=json.loads(canonical(h.snapshot()))
        raw["policy"]="altered"
        with self.assertRaises(ValueError):
            MetaHabitat.restore(raw)
        previous=CONFIG["low"]
        try:
            CONFIG["low"]=.4
            with self.assertRaises(RuntimeError):
                h.step(1,"low","stable")
        finally:
            CONFIG["low"]=previous


if __name__=="__main__":
    unittest.main()
