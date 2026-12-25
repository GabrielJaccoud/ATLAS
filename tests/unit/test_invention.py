import json
import sqlite3
import tempfile
import unittest
from pathlib import Path

from atlas.worlds.alexandria import initialize
from atlas.worlds.forge import ACTORS
from atlas.worlds.invention import (
    BUDGET, CYCLES, MODES, campaign, history_candidates, run_persistent, summary,
)
from atlas.worlds.invention_gate import nominate, qualify
from atlas.worlds.invention_local import suggest
from atlas.worlds.invention_portfolio import D, decide
from atlas.worlds.invention_registry import ingest_report, receipts
from atlas.worlds.inventive_dsl import compile_tree, blend
from atlas.worlds.mnemos import Memory


class InventiveTests(unittest.TestCase):
    def test_dsl_bounds_and_non_linear(self):
        p=compile_tree(["mul",["x",1],["x",2]])
        self.assertTrue(p.nonlinear)
        self.assertAlmostEqual(p([0,.2,.5,0]),.1)
        for bad in (["exec","anything"],["x",True],["x",4],["c",100],["avg",["x",1]],
                    ["gate",["x",1],["x",2]],["x",1.0],["c",True],{"op":"mul"},None):
            with self.assertRaises(ValueError):
                compile_tree(bad)
        tree=["x",0]
        for _ in range(6):
            tree=["avg",tree,["x",1]]
        with self.assertRaises(ValueError):
            compile_tree(tree)
        with self.assertRaises(ValueError):
            p([0,float("inf"),0,0])
        for ts in D.values():
            for t in ts:
                self.assertTrue(compile_tree(t).nonlinear)

    def test_comparison_and_holdout_isolation(self):
        allrows=[campaign(832,"noise",m,cycles=2) for m in MODES]
        self.assertEqual(allrows[0],campaign(832,"noise",MODES[0],cycles=2))
        self.assertTrue(all(len(r)==2*len(ACTORS) for r in allrows))
        self.assertTrue(all([e["ood_base"] for e in r]==[e["ood_base"] for e in allrows[0]] for r in allrows))
        self.assertTrue(all(summary(r)["proposals"]==2*len(ACTORS)*BUDGET for r in allrows))
        cand=("mul",("x",1),("x",2))
        history=[{"actor":a,"cycle":0,"task":"network","selected":cand,"accepted":True,
                  "validation_gain":.1,"ood":{"score":v}} for a,v in (("A",0),("B",1))]
        actor=ACTORS[2]
        self.assertEqual(history_candidates(history,actor,"network",1,True)[1],cand)
        self.assertEqual(history_candidates([{**e,"ood":{"score":.1}} for e in history],actor,"network",1,True)[1],cand)
        self.assertIsNone(history_candidates(history,actor,"network",0,True)[1])

    def test_persistent_resume_matches_fresh(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"run.db"
            first=run_persistent(p,321,"shift","adaptive",2)
            final=run_persistent(p,321,"shift","adaptive",CYCLES)
            self.assertEqual(first["campaign"],final["campaign"])
            self.assertEqual(final,run_persistent(p,321,"shift","adaptive",CYCLES))
            fresh=summary(campaign(321,"shift","adaptive"))
            for k,v in fresh.items():
                self.assertEqual(final[k],v)
            with Memory(p) as m:
                lib=initialize(m)
                self.assertEqual(len(lib.private_history("A")),CYCLES)
                self.assertEqual(m.db.execute("SELECT count(*) FROM invention_trial").fetchone()[0],len(ACTORS)*CYCLES)
                self.assertEqual(len(m.read("B","invention_feedback",shared=True)),len(ACTORS)*CYCLES)
                self.assertTrue(all("ood" not in r["body"] and "test" not in r["body"]
                                    for r in m.read("B","invention_feedback",shared=True)))
                with self.assertRaises(sqlite3.IntegrityError):
                    m.db.execute("DELETE FROM invention_trial")

    def test_nomination_and_replay_registry(self):
        cand=("mul",("x",1),("x",2))
        rows=[{"actor":a,"cluster":i,"condition":"noise","task":"network","selected":cand,
               "accepted":True,"validation_gain":.02,"test":{"score":0}} for a,i in zip(ACTORS[:4],[0,1,0,1],strict=True)]
        n=nominate(rows)["network"]
        self.assertEqual(n,nominate([{**r,"test":{"score":1}} for r in rows])["network"])
        seed=18
        gate=qualify("network",n,seed+991_000_013)
        report={"version":"0.20.0","synthetic":True,"seed":seed,"qualification":[gate]}
        with Memory(":memory:") as m:
            result=ingest_report(m,report)
            self.assertEqual(result,ingest_report(m,report))
            self.assertEqual(len(receipts(m)),1)
            self.assertEqual(result[0]["deployment"],"not_authorized")
            self.assertIn(result[0]["status"],("rejected","candidate_for_human_review"))
            bad={**report,"qualification":[{**gate,"status":"tampered"}]}
            with self.assertRaises(ValueError):
                ingest_report(m,bad)

    def test_guard_falls_back(self):
        rows=[{"obs":[(1.,0.,0.,0.),(0.,1.,1.,1.)],"truth":0}]
        a=blend([1,0,0,0])
        b=compile_tree(["mul",["x",1],["x",2]])
        chosen,r=decide("memory",a,[a,b],rows,rows,rows)
        self.assertEqual(chosen.tree,a.tree)
        self.assertFalse(r["accepted"])


class MockClient:
    remote=False
    invalid=False
    calls=[]
    def __init__(self,model,**kw):
        self.model=model
    def call(self,service,method,path,body=None):
        self.calls.append((service,method,path,body))
        if path=="/api/tags":
            return {"models":[{"name":self.model,"size":100,"digest":"a"*64,
                               "remote_host":"remote" if self.remote else None}]}
        if path=="/api/generate":
            return {"done":True,"response":json.dumps({"tree":["exec","no"] if self.invalid else ["mul",["x",1],["x",2]]})}
        raise AssertionError(path)


class MockBridge:
    def __init__(self,lib,model):
        self.lib=lib
    def health(self):
        return {"ready":True}
    def query(self,actor,question,limit):
        return self.lib.records()[:limit]


class LocalTests(unittest.TestCase):
    def setUp(self):
        MockClient.calls=[]
        MockClient.remote=False
        MockClient.invalid=False

    def test_local_model_proposal_whitelist_and_refuse_remote(self):
        with Memory(":memory:") as m:
            lib=initialize(m)
            m.append("A","private",0,"secret","x",{"secret":"SECRET-MEMORY"})
            def run():
                return suggest(lib,"A","network","my-model",client_factory=MockClient,bridge_factory=MockBridge)
            out=run()
            self.assertTrue(compile_tree(out["tree"]).nonlinear)
            self.assertTrue(set(out["records"])<=set(r["id"] for r in lib.records()))
            payload=[r[3] for r in MockClient.calls if r[2]=="/api/generate"][0]
            self.assertNotIn("SECRET-MEMORY",json.dumps(payload))
            self.assertFalse(payload["stream"])
            MockClient.invalid=True
            with self.assertRaises(ValueError):
                run()
            MockClient.remote=True
            with self.assertRaises(RuntimeError):
                run()
