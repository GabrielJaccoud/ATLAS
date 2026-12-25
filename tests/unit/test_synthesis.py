import sqlite3
import tempfile
import unittest
from pathlib import Path

from atlas.worlds.forge import ACTORS
from atlas.worlds.mnemos import Memory
from atlas.worlds.alexandria import initialize
from atlas.worlds.creative_synthesis import (
    BASE, BUDGET, CYCLES, FINAL, MODES, campaign, checked_weights,
    peer_candidate, run_persistent, summarize,
)


class SynthesisTests(unittest.TestCase):
    def test_paired_budgets_and_reproducibility(self):
        results=[campaign(901,"shift",mode) for mode in MODES]
        self.assertEqual(results[0],campaign(901,"shift",MODES[0]))
        self.assertTrue(all(len(r)==len(ACTORS)*CYCLES for r in results))
        self.assertTrue(all([e["baseline"] for e in rows]==
                            [e["baseline"] for e in results[0]] for rows in results))
        for rows in results:
            for r in rows:
                self.assertEqual(len({tuple(w) for w in r["candidates"]}),BUDGET)
                self.assertTrue(0<=r["final"]<=1)
                self.assertTrue(r["accepted"] or tuple(r["used"])==BASE)
            self.assertEqual(summarize(rows)["audit"]["tests"],len(rows)*FINAL)
        self.assertGreater(summarize(results[-1])["audit"]["peer_used"],0)

    def test_peer_uses_prior_confirmation_not_final(self):
        rows=[{"actor":a,"cycle":0,"task":"memory","selected":[1,1,0,0],
               "accepted":True,"confirm_gain":.1,"final":.01} for a in ("A","B")]
        actor=ACTORS[2]
        self.assertEqual(peer_candidate(rows,actor,"memory",1),(1,1,0,0))
        self.assertEqual(peer_candidate([{**e,"final":.99} for e in rows],actor,"memory",1),(1,1,0,0))
        self.assertIsNone(peer_candidate(rows,actor,"memory",0))
        self.assertIsNone(peer_candidate(rows[:1],actor,"memory",1))
        self.assertIsNone(peer_candidate([rows[0],{**rows[1],"accepted":False,"confirm_gain":-.5}],actor,"memory",1))

    def test_finite_grammar(self):
        for bad in (None,{},[True,0,0,0],[1.,0,0,0],[0]*4,[3,0,0,0],[1]*4):
            with self.assertRaises(ValueError):
                checked_weights(bad)
        self.assertEqual(checked_weights([1,1,0,0]),(1,1,0,0))

    def test_persistence_and_provenance(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"test.db"
            first=run_persistent(p,901,"noise","collective")
            self.assertEqual(first,run_persistent(p,901,"noise","collective"))
            with Memory(p) as m:
                lib=initialize(m)
                active={r["id"] for r in lib.records()}
                self.assertEqual(m.db.execute("SELECT COUNT(*) FROM synthesis_trial").fetchone()[0],130)
                self.assertEqual(m.db.execute("SELECT COUNT(*) FROM synthesis_campaign").fetchone()[0],1)
                self.assertTrue(all(len({r["domain"] for r in refs})>=2 and
                                    all(r["id"] in active for r in refs)
                                    for refs in first["references"].values()))
                self.assertEqual(len(lib.private_history("A")),CYCLES)
                shared=m.read("B","synthesis_candidate",shared=True)
                self.assertEqual(len(shared),first["audit"]["accepted"])
                self.assertTrue(all("final" not in r["body"] and
                                    r["body"]["status"]=="synthetic_candidate_only" for r in shared))
                with self.assertRaises(sqlite3.IntegrityError):
                    m.db.execute("DELETE FROM synthesis_trial")
