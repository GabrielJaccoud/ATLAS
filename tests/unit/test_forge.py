import json
import tempfile
import unittest
from dataclasses import asdict
from pathlib import Path

from atlas.worlds.ecosystem import NODES
from atlas.worlds.forge import (
    ACTORS, MAX_RECIPES, NAMES, PARENTS, PRINCIPLES, ROLES, SOURCE_DIGEST, ForgeLab, Recipe,
    external_discovery, run_persistent,
)
from atlas.worlds.mnemos import canonical, hash_obj
from atlas.worlds.research_autonomy import Charter, TRIAL_LABELS


class ForgeTests(unittest.TestCase):
    def test_identities_and_local_views(self):
        lab=ForgeLab()
        self.assertEqual(len(set(NAMES.values())),26)
        self.assertEqual(sum(map(len,lab.cells.values())),208)
        self.assertEqual(len(PRINCIPLES),6)
        self.assertEqual(hash_obj(PRINCIPLES),SOURCE_DIGEST)
        lab.world.teach(19,0,"low","stable")
        proposals=lab.propose(0)
        self.assertEqual(set(p.actor for p in proposals),set(ACTORS))
        for n in ACTORS:
            view=lab.source_view(n)
            self.assertEqual(len(view["world_map"]),12 if n in PARENTS else 3)
            self.assertIsNone(view["identity"]["subjective_consciousness"])
            self.assertTrue(all(q["domain"]<12 for q in view["published_requests"].values()))
            view["identity"]["home_domains"].clear()
            self.assertTrue(lab.identities[n]["home_domains"])
        self.assertIsNot(lab.cells["A"]["memory"],lab.cells["B"]["memory"])
        self.assertEqual(set(lab.cells[NODES[0]]),set(ROLES))
        self.assertTrue(all(p.domain<12 for p in proposals))

    def test_grammar_and_bounds(self):
        for args in (("shell","fresh",2,0),("fresh","fresh",2,0),("fresh","recent",9,0),
                     ("fresh","recent",True,0),("fresh","recent",1,-1)):
            with self.assertRaises(ValueError):
                Recipe(*args)
        r=Recipe("fresh","historical",2,0)
        self.assertAlmostEqual(r.run({"fresh":.8,"historical":.4,"recent":.5,"conservative":.3},.5),.6)
        with self.assertRaises(ValueError):
            r.run({"fresh":2,"historical":.4,"recent":.5,"conservative":.3},.5)

    def test_priority_and_evidence(self):
        lab=ForgeLab("forge_external")
        lab.world.teach(19,0,"high","shift")
        proposals=lab.propose(0)
        chosen=lab.grant(proposals,0)
        self.assertEqual(len(chosen),12)
        for kind in ("parent","curiosity","help","self"):
            self.assertGreaterEqual(sum(p.kind==kind for p in chosen),2)
        self.assertEqual(len({p.key() for p in chosen}),12)
        self.assertEqual(len({p.actor for p in chosen}),12)
        with self.assertRaises(ValueError):
            ForgeLab(charter=Charter(slots=24))
        data,metrics=external_discovery(11,chosen[0],3,"shift",True)
        self.assertEqual(len(data),31)
        self.assertEqual(metrics,{"external_attempts":8,"external_accepted":7,"conflicts":1,"duplicates":2})
        before=hash_obj(lab.world.history)
        for p in chosen:
            result=lab.evaluate(p,0,71,"shift")
            self.assertEqual(len(result["branches"]),5)
            self.assertIn(result["verdict"],("contribution","contradiction","possibility","error"))
            for parent in result["applied"]:
                self.assertTrue(result["checks"][parent]["passed"])
                self.assertEqual(lab.world.parent[parent][p.target][p.domain][p.feature],result["branches"][result["winner"]])
        self.assertEqual(before,hash_obj(lab.world.history))
        self.assertEqual(lab.audit["labels"],12*TRIAL_LABELS)
        self.assertTrue(all(lab.load[n]<=lab.limit(n) for n in ACTORS))

    def test_shadow_and_source_guard(self):
        lab=ForgeLab("shadow")
        lab.world.teach(81,0,"low","stable")
        chosen=lab.grant(lab.propose(0),0)
        before=hash_obj(lab.world.parent)
        for p in chosen:
            lab.evaluate(p,0,71,"stable")
        self.assertEqual(before,hash_obj(lab.world.parent))
        self.assertFalse(any(lab.recipes.values()))
        self.assertEqual(hash_obj(asdict(lab.base.charter)),lab.base.charter_digest)
        raw=json.loads(canonical(lab.snapshot()))
        raw["principles_digest"]="tampered"
        with self.assertRaises(ValueError):
            ForgeLab.restore(raw)
        raw=json.loads(canonical(lab.snapshot()))
        raw["identities"]["A"]["name"]="changed"
        with self.assertRaises(ValueError):
            ForgeLab.restore(raw)

    def test_creation_and_restart(self):
        lab=ForgeLab()
        for i in range(6):
            lab.step(152501,i,"ramp","shift")
        self.assertGreater(lab.audit["tool_designs"],0)
        self.assertGreater(lab.audit["tools_registered"],0)
        self.assertGreater(lab.audit["grant_help"],0)
        self.assertGreater(lab.audit["resilient_redesigns"],0)
        for catalog in (*lab.recipes.values(),*lab.offers.values()):
            self.assertLessEqual(len(catalog),MAX_RECIPES)
            for key,recipe in catalog.items():
                self.assertEqual(Recipe(**recipe).identifier,key)
        with tempfile.TemporaryDirectory() as directory:
            a,b=(Path(directory)/n for n in ("a.sqlite","b.sqlite"))
            run_persistent(a,seed=42,steps=1,detailed=True)
            resumed=run_persistent(a,seed=42,steps=1,detailed=True)
            direct=run_persistent(b,seed=42,steps=2,detailed=True)
            self.assertEqual(resumed["digest"],direct["digest"])


if __name__=="__main__":
    unittest.main()
