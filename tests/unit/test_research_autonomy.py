import json
import tempfile
import unittest
from dataclasses import asdict
from pathlib import Path

from atlas.worlds.ecosystem import NODES
from atlas.worlds.mnemos import canonical, hash_obj
from atlas.worlds.research_autonomy import (
    ACTOR_COST, Charter, ResearchLab, TRIAL_LABELS, experiment, run_persistent,
)


class SourceResearchTests(unittest.TestCase):
    def test_charter_validation_and_invariance(self):
        with self.assertRaises(ValueError):
            Charter(progress=1.)
        with self.assertRaises(ValueError):
            Charter(slots=24)
        lab=ResearchLab()
        lab.step(22,0,"low","stable")
        self.assertEqual(hash_obj(asdict(lab.charter)),lab.charter_digest)
        raw=json.loads(canonical(lab.snapshot()))
        raw["charter"]["slots"]=1
        with self.assertRaises(ValueError):
            ResearchLab.restore(raw)

    def test_distinct_local_proposals_and_bounded_grants(self):
        lab=ResearchLab()
        lab.world.teach(22,0,"high","shift")
        proposals=lab.proposals(0)
        self.assertEqual({p.actor for p in proposals},set(NODES))
        self.assertGreater(len({(p.domain,p.feature) for p in proposals if p.kind=="self"}),6)
        self.assertTrue(all(p.domain<12 for p in proposals))
        self.assertTrue(all(p.target[0]!=p.actor[0] for p in proposals if p.kind=="help"))
        chosen=lab.grant(proposals,0)
        self.assertEqual(len(chosen),lab.charter.slots)
        self.assertEqual(len({p.actor for p in chosen}),len(chosen))
        self.assertEqual(len({p.key() for p in chosen}),len(chosen))
        self.assertTrue(all(lab.load[n]<=lab.limit(n) for n in NODES))

    def test_capacity_declines_without_sacrifice(self):
        lab=ResearchLab()
        lab.world.teach(17,0,"high","shift")
        proposals=lab.proposals(0)
        for n in NODES:
            lab.load[n]=lab.limit(n)-ACTOR_COST/2
        self.assertEqual(lab.grant(proposals,0),[])
        self.assertGreater(lab.audit["capacity_declines"],0)

    def test_projection_is_pure_and_confirmations_disjoint(self):
        lab=ResearchLab()
        lab.world.teach(24,0,"low","stable")
        proposal=next(p for p in lab.proposals(0) if p.kind=="self")
        n,d,f=proposal.key()
        history=lab.world.history[n]
        baselines={p:lab.world.parent[p][n][d][f] for p in "AB"}
        before=hash_obj(lab.world.snapshot())
        record=experiment(23,proposal,0,"stable",history,baselines,lab.charter.validation_margin)
        self.assertEqual(before,hash_obj(lab.world.snapshot()))
        self.assertEqual(record["labels"],TRIAL_LABELS)
        self.assertEqual(len(record["branches"]),5)
        self.assertEqual(record["applied"],[])
        self.assertNotEqual(record["confirmation"]["A"]["gains"],record["confirmation"]["B"]["gains"])
        for check in record["confirmation"].values():
            if check["passed"]:
                self.assertTrue(all(g>lab.charter.validation_margin for g in check["gains"]))

    def test_accepted_updates_are_real_and_logged(self):
        lab=ResearchLab()
        lab.world.teach(24,0,"low","stable")
        before=hash_obj(lab.world.history)
        lab.research(51,0,"stable")
        self.assertEqual(before,hash_obj(lab.world.history))
        self.assertGreater(lab.audit["applied"],0)
        self.assertGreater(lab.audit["negative_trials"],0)
        self.assertEqual(lab.audit["labels"],lab.charter.slots*TRIAL_LABELS)
        for result in lab.ledger:
            p=result["proposal"]
            for who in result["applied"]:
                self.assertTrue(result["confirmation"][who]["passed"])
                self.assertEqual(lab.world.parent[who][p["target"]][p["domain"]][p["feature"]],result["candidate"])
        with self.assertRaises(ValueError):
            lab.research(51,0,"stable")

    def test_shadow_cannot_apply(self):
        lab=ResearchLab("shadow")
        lab.world.teach(24,0,"low","stable")
        before=hash_obj(lab.world.parent)
        lab.research(51,0,"stable")
        self.assertEqual(before,hash_obj(lab.world.parent))
        self.assertGreater(lab.audit["confirmed"],0)
        self.assertEqual(lab.audit["applied"],0)

    def test_no_help_ablation(self):
        lab=ResearchLab(charter=Charter(cross_family_help=False))
        lab.world.teach(24,0,"low","stable")
        self.assertTrue(all(p.kind=="self" for p in lab.proposals(0)))

    def test_restart_detailed_state(self):
        with tempfile.TemporaryDirectory() as directory:
            a,b=(Path(directory)/n for n in ("a.sqlite","b.sqlite"))
            run_persistent(a,seed=42,steps=1,detailed=True)
            resumed=run_persistent(a,seed=42,steps=1,detailed=True)
            direct=run_persistent(b,seed=42,steps=2,detailed=True)
            self.assertEqual(resumed["digest"],direct["digest"])


if __name__=="__main__":
    unittest.main()
