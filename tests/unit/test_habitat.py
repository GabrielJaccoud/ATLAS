import json
import tempfile
import unittest
from pathlib import Path

from atlas.worlds.forge import run_persistent as run_forge
from atlas.worlds.habitat import (
    ACTORS, DOMAINS, GRAMMAR, MODES, POLICY, ExternalRelations, Habitat, Tool, fit,
    measurements, mse, run_persistent, truth,
)
from atlas.worlds.mnemos import Memory, canonical, hash_obj
from atlas.worlds.research_portal import AGENDA, ingest, ingest_atlas_batch, paired_test, holm, queue


class HabitatTests(unittest.TestCase):
    def test_tool_and_world(self):
        self.assertEqual(len(ACTORS),26)
        self.assertEqual(len(DOMAINS),8)
        self.assertEqual(len(GRAMMAR),45)
        self.assertAlmostEqual(truth("electricity",.5,1.,0,"stable"),.3)
        self.assertAlmostEqual(truth("gravity",.5,1.,0,"stable"),.175)
        self.assertAlmostEqual(truth("gravity",.5,1.,6,"shift"),.126)
        with self.assertRaises(ValueError):
            Tool(("shell",),(.5,.5))
        with self.assertRaises(ValueError):
            Tool(("x",),(.5,float("nan")))
        data=measurements(16,"A","gravity",0,"stable","train",12,noise=0.)
        final=measurements(16,"A","gravity",0,"stable","final",12,noise=0.)
        self.assertNotEqual(data,final)
        self.assertLess(mse(fit(("inverse2",),data),final),.001)

    def test_resource_budget_coverage_and_evaluation_purity(self):
        budgets=set()
        for mode in MODES:
            h=Habitat(mode)
            for _ in range(3):
                h.step(16,"high","shift")
            budgets.add((h.audit["energy_spent"],h.audit["candidate_tools"],h.audit["attempted_labels"]))
            self.assertEqual(len(h.grants),26)
            self.assertEqual(h.audit["energy_supply"],60)
            self.assertEqual(h.audit["energy_spent"],60)
            self.assertEqual(h.stock,0)
            self.assertTrue(all(0<=x<=1 for x in h.drive.values()))
            self.assertTrue(all(0<=x<=1 for x in h.load.values()))
            before=hash_obj(h.snapshot())
            self.assertEqual(h.evaluate(16,"shift")["n"],len(ACTORS)*len(DOMAINS)*12)
            self.assertEqual(before,hash_obj(h.snapshot()))
        self.assertEqual(budgets,{(60,60*POLICY.candidates,60*POLICY.observations)})

    def test_external_reliability_and_provenance(self):
        e=ExternalRelations()
        rows=measurements(16,"A","gravity",6,"shift","train",8)
        external=e.request(16,"A","gravity",6,"shift",rows)
        self.assertIsNotNone(external)
        self.assertEqual(e.audit["external_attempts"],4)
        self.assertEqual(e.audit["conflicting_lineages"],1)
        self.assertEqual(e.audit["duplicates"],1)
        self.assertLessEqual(len(external),1)
        for p in e.reliability["A"]:
            e.reliability["A"][p]=[.2,4]
        self.assertIsNone(e.request(16,"A","gravity",7,"shift",rows))
        self.assertEqual(e.audit["fallback_local"],1)

    def test_adaptation_and_peer_evidence(self):
        h=Habitat("cooperative")
        for _ in range(10):
            h.step(16,"low","stable")
        self.assertGreater(h.audit["promotions"],0)
        self.assertGreater(h.audit["gap_closed"],0)
        self.assertGreater(h.audit["mutations"],0)
        self.assertGreater(h.audit["peer_validations"],0)
        self.assertTrue(all(h.skills[a] for a in ACTORS))
        for value in h.atlas_candidates.values():
            self.assertEqual(value["status"],"synthetic_candidate_only")
            self.assertNotEqual(value["validated_by"][0][0],value["validated_by"][1][0])
        raw=json.loads(canonical(h.snapshot()))
        raw["policy"]="tampered"
        with self.assertRaises(ValueError):
            Habitat.restore(raw)

    def test_restore_and_legacy(self):
        with tempfile.TemporaryDirectory() as tmp:
            a,b,old=(Path(tmp)/name for name in ("a.db","b.db","old.db"))
            run_persistent(a,16,1,"ecosystem","ramp","shift")
            resumed=run_persistent(a,16,1,"ecosystem","ramp","shift")
            direct=run_persistent(b,16,2,"ecosystem","ramp","shift")
            self.assertEqual(resumed["digest"],direct["digest"])
            with self.assertRaises(ValueError):
                run_persistent(a,17,1,"ecosystem","ramp","shift")
            previous=run_forge(old,seed=16,steps=1)
            result=run_persistent(old,16,1,"ecosystem","ramp","shift")
            self.assertEqual(result["legacy"]["digest"],previous["digest"])
            with Memory(old) as m:
                self.assertEqual(m.db.execute("SELECT digest FROM forge_state").fetchone()[0],previous["digest"])

    def test_atlas_batch_receipt(self):
        packet={"batch_id":"first","producer":"atlas-fronteira","generated_at":"2026-12-25T00:00:00Z","findings":[]}
        with tempfile.TemporaryDirectory() as tmp:
            with Memory(Path(tmp)/"inbox.sqlite") as memory:
                self.assertEqual(ingest_atlas_batch(memory,packet)["queue"],[])
                self.assertEqual(ingest_atlas_batch(memory,packet)["findings"],0)
                finding={"source_id":"https://doi.org/10.1234/EXAMPLE","source_url":"https://doi.org/10.1234/example",
                         "summary":"Candidate only","source_type":"scientific_paper","evidence_class":"primary_source"}
                new={**packet,"batch_id":"second","findings":[finding]}
                result=ingest_atlas_batch(memory,new,"biophotons")
                self.assertEqual(result["queue"][0]["reported_kind"],"proposal")
                self.assertEqual(result["queue"][0]["lineage"],"doi:10.1234/example|biophotons")
                replay={**new,"batch_id":"third","producer":"atlas-vigilancia",
                        "findings":[{**finding,"source_id":"doi:10.1234/example"}]}
                self.assertEqual(len(ingest_atlas_batch(memory,replay,"biophotons")["queue"]),1)
                self.assertEqual(memory.db.execute("SELECT COUNT(*) FROM research_batches").fetchone()[0],3)
                with self.assertRaises(ValueError):
                    ingest_atlas_batch(memory,{**packet,"findings":[finding]})

    def test_intake_and_measurement_controls(self):
        item={"routine":"RIA","lineage":"test-study","source":"test://original","kind":"proposal",
              "topic":"biophotons","claim":"Test record","method":"randomized controls"}
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"m.db"
            with Memory(path) as m:
                self.assertEqual(len(queue(m)),0)
                result=ingest(m,[item,{**item,"routine":"Engenharia Reversa"}])
                self.assertEqual(len(result),1)
                self.assertEqual(result[0]["status"],"pending_review")
                self.assertEqual(len(result[0]["routines"]),2)
                result=ingest(m,[{**item,"claim":"different"}])
                self.assertEqual(result[0]["status"],"quarantine_conflict")
                with self.assertRaises(ValueError):
                    ingest(m,[{**item,"kind":"execute"}])
            h=run_persistent(path,16,1,"baseline","low","stable")
            self.assertEqual(h["pending_research"],1)
        self.assertEqual(len(AGENDA),9)
        self.assertEqual(paired_test([(0.,0.)]*32,17,99)["p"],1.)
        self.assertLess(paired_test([(1.,0.)]*32,17,999)["p"],.01)
        self.assertEqual(holm({"a":{"p":.001},"b":{"p":.2}})["a"]["reject_null"],True)


if __name__=="__main__":
    unittest.main()
