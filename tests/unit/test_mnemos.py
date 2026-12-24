import json
import sqlite3
import tempfile
import unittest
from pathlib import Path
from atlas.worlds.mnemos import Memory, SemanticIndex
from atlas.worlds.mnemos_benchmark import (
    actual, build_memory, calibration, forecast, rate, rows, run, summarize,
)
from atlas.worlds.mnemos_bridge import PersistentPair
from atlas.worlds.evolution import EvolutionPair, state_digest

class MemoryTests(unittest.TestCase):
    def test_restart_scope_integrity_and_temporal(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"memory.sqlite"
            with Memory(p) as m:
                x=m.append("A","private",0,"note","a",{"text":"segredo pessoal"})
                self.assertEqual(x,m.append("A","private",0,"note","a",{"text":"segredo pessoal"}))
                m.append("B","private",1,"note","b",{"text":"privado"})
                m.append("A","shared",2,"offer","shared",{"text":"observação comum"})
                fp=m.fingerprint("A")
                self.assertEqual(len(m.read("A")),1)
                with self.assertRaises(sqlite3.IntegrityError):
                    m.db.execute("DELETE FROM memory")
                m.db.rollback()
            with Memory(p) as m:
                self.assertEqual(m.fingerprint("A"),fp)
                self.assertEqual(m.search("B","segredo"),[])
                self.assertEqual(m.search("B","comum",shared=True,through=1),[])
                self.assertEqual(len(m.search("B","comum",shared=True,through=2)),1)
                self.assertEqual(len(m.read("B")),1)

    def test_dedup_and_conflict(self):
        with Memory(":memory:") as m:
            for i in range(3):
                m.append("A","shared",0,"offer","same",{"n":10,"wins":[10,0],"echo":i})
            rec=m.read("B",shared=True)
            self.assertEqual(rate(rec,0,dedup=True),rate(rec[:1],0))
            self.assertNotEqual(rate(rec,0),rate(rec,0,dedup=True))
            m.append("A","shared",0,"offer","same",{"n":10,"wins":[0,10]})
            self.assertEqual(rate(m.read("B",shared=True),0,dedup=True),(.65,.65))
            m.append("A","shared",2,"offer","fresh",{"n":10,"wins":[0,10]})
            self.assertEqual(len(m.read("B",shared=True,through=0)),4)
            self.assertRaises(ValueError,rate,m.read("B",shared=True),0)

    def test_semantic_adapter_never_indexes_private_or_trusts_payload(self):
        class Stub(SemanticIndex):
            def __init__(self):
                super().__init__()
                self.calls=[]
            def call(self,service,method,path,body=None):
                self.calls.append((service,method,path,body))
                if service=="ollama":
                    return {"embeddings":[[1.,0.]]}
                if method=="GET":
                    return {"result":{"config":{"params":{"vectors":{"size":2,"distance":"Cosine"}}}}}
                if path.endswith("query"):
                    return {"result":{"points":[{"payload":{"memory_id":shared}},
                                                {"payload":{"memory_id":private,"scope":"shared","text":"spoof"}}]}}
                return {"result":{}}
        with Memory(":memory:") as m:
            private=m.append("A","private",0,"note","p",{"text":"private_secret"})
            shared=m.append("A","shared",0,"note","q",{"text":"public_candidate"})
            s=Stub()
            self.assertEqual(s.index(m),1)
            self.assertNotIn("private_secret",json.dumps(s.calls))
            self.assertEqual([r["id"] for r in s.query(m,"B","test")],[shared])
        with self.assertRaises(ValueError):
            SemanticIndex("model:cloud")

    def test_forecast_uses_fixed_probes_and_no_truth(self):
        row=rows(99,1,actual("low","stable",0))[0]
        for g in "ABCDEF":
            a=forecast(row[1],"implies",((.8,.6),(.6,.8)),g,0)
            self.assertEqual(sum(a[1].values()),4)
            self.assertTrue(0<=a[0]<=1)
        self.assertEqual(summarize([(.2,0),(.8,1)])["accuracy"],1.)

    def test_validation_cannot_overwrite_private_evidence(self):
        with Memory(":memory:") as m:
            train=rows(42,8,actual("low","poison",1))
            verify=rows(123,32,actual("low","poison",1))
            build_memory(m,"F",train,1,"poison")
            local=[m.read(w,"calibration") for w in "AB"]
            _,audit=calibration(m,"F",1,verify)
            self.assertEqual(local,[m.read(w,"calibration") for w in "AB"])
            self.assertEqual(sum(x["conflicts"] for x in audit),2)
            for a in audit:
                self.assertLessEqual(a["verification"][a["selected"]],a["verification"]["previous"])
            self.assertEqual(len(m.read("A","feedback",shared=True)),2)

    def test_full_pair_sqlite_checkpoint_restart(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"pair.sqlite"
            options=dict(seed=33120117,regime="ramp",rounds=2,full=False)
            uninterrupted=EvolutionPair(**options)
            uninterrupted.step_round()
            with PersistentPair(p,**options) as a:
                a.step()
                first=a.status()
                self.assertEqual(first["state_hash"],state_digest(uninterrupted))
                self.assertGreater(first["shared_count"],0)
            with PersistentPair(p,**options) as b:
                self.assertEqual(first,b.status())
                b.step()
                uninterrupted.step_round()
                self.assertEqual(b.status()["state_hash"],state_digest(uninterrupted))
                self.assertEqual({r["owner"] for r in b.memory.read("B")},{"B"})
                all_count=len(b.memory.read("A",shared=True))
                b.persist()
                self.assertEqual(len(b.memory.read("B",shared=True)),all_count)

    def test_benchmark_structure(self):
        d=run(seed=713,repeats=2)
        self.assertEqual(d["sessions"],24)
        self.assertEqual(len(d["groups"]),6)
        for v in d["groups"].values():
            self.assertEqual(v["probes"],v["predictions"]*4)
            self.assertEqual(v["predictions"],24*6*96)
        self.assertEqual(d["groups"]["A"]["restart_checks"],0)
        self.assertEqual(d["groups"]["F"]["restart_checks"],120)
        self.assertGreater(d["groups"]["F"]["planning_evaluations"],0)

if __name__=="__main__":
    unittest.main()
