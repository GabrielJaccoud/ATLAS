import unittest
from dataclasses import replace

from atlas.worlds.learning import Skill, digest
from atlas.worlds.relational import (
    OWN_TEST, PRACTICE, ROUND_TICKS, SPECIALIZE, TEST, InternalObservation,
    Message, RelationalPair, RelationalSource,
)


class TestRelational(unittest.TestCase):
    def test_transport_delay_duplicate_and_disconnection(self):
        source=RelationalSource()
        skill=Skill("A","A",(8,5,2),10,digest("first"))
        state=InternalObservation(.4,.2,.8)
        m=Message("A","B",0,0,"offer","A",state,"Experimente",skill,.6)
        self.assertTrue(source.send(m,0))
        self.assertFalse(source.send(m,0))
        self.assertEqual(source.receive("B",1),())
        self.assertEqual(source.receive("B",2),(m,))
        self.assertEqual(source.receive("B",3),())
        conflict=replace(m,tick=3,skill=replace(skill,correct=(2,5,8)))
        self.assertFalse(source.send(conflict,3))
        with self.assertRaises(ValueError):
            source.send(replace(m,tick=4),5)
        with self.assertRaises(ValueError):
            source.send(replace(m,skill=replace(skill,author="B")),0)
        source.connected=False
        self.assertFalse(source.send(replace(m,tick=5),5))

    def test_longitudinal_identity_retention_and_feedback(self):
        pair=RelationalPair(rounds=3)
        initial=pair.step_round()
        self.assertEqual(pair.tick,ROUND_TICKS)
        self.assertEqual(initial["source_cut"],ROUND_TICKS-TEST-OWN_TEST)
        self.assertFalse(pair.source.connected)
        result=pair.run()
        self.assertEqual(result["ticks"],3*ROUND_TICKS)
        self.assertEqual(len(result["results"]),3)
        self.assertEqual(result["source_counts"]["feedback"],6)
        self.assertEqual(result["source_counts"]["offer"],6)
        a,b=(pair.organisms[who] for who in ("A","B"))
        self.assertIsNot(a.knowledge,b.knowledge)
        self.assertIsNot(a.versions,b.versions)
        self.assertNotEqual(a.knowledge.fingerprint(),b.knowledge.fingerprint())
        for who,o in pair.organisms.items():
            self.assertEqual(o.knowledge.totals[who],3*SPECIALIZE)
            self.assertEqual(o.knowledge.totals[o.partner],3*PRACTICE)
            self.assertEqual(len(o.feedback),3)
            self.assertEqual(len(o.trace),3*ROUND_TICKS)
            for task,versions in o.versions.items():
                self.assertEqual(len(versions),3)
                self.assertIsNone(versions[0]["parent"])
                for i,version in enumerate(versions):
                    self.assertEqual(version["owner"],who)
                    self.assertEqual(version["task"],task)
                    self.assertEqual(version["cycle"],i)
                    self.assertEqual(version["version"],digest({k:v for k,v in version.items() if k!="version"}))
                    if i:
                        self.assertEqual(version["parent"],versions[i-1]["version"])
            for i,review in enumerate(o.feedback):
                self.assertEqual(review["message"]["sender"],o.partner)
                if i:
                    self.assertAlmostEqual(review["before"],o.feedback[i-1]["after"])
                if review["message"]["accepted"]:
                    self.assertGreater(review["after"],review["before"])
                else:
                    self.assertLess(review["after"],review["before"])
        for r in result["results"]:
            for agent in r["agents"].values():
                self.assertTrue(agent["private_unchanged"])
                self.assertEqual(agent["metrics"]["relational"],agent["live_metrics"])
                self.assertEqual(agent["own_metrics"]["relational"],agent["live_own_metrics"])
                self.assertEqual(agent["own_metrics"]["relational"],agent["own_metrics"]["local"])
        for agent in result["agents"].values():
            self.assertAlmostEqual(agent["energy_residual"],0.,places=8)
            self.assertEqual(agent["material_residual"],0)
        with self.assertRaises(RuntimeError):
            pair.step_round()

    def test_feedback_is_not_evidence_and_not_replayed(self):
        pair=RelationalPair(rounds=2)
        pair.step_round()
        a=pair.organisms["A"]
        review=next(m for m in pair.source.archive.values() if m.kind=="feedback" and m.receiver=="A")
        before=(a.knowledge.fingerprint(),a.teaching.copy(),len(a.feedback))
        a.process_messages((review,),0)
        forged=replace(review,tick=review.tick+1,accepted=not review.accepted)
        a.process_messages((forged,),0)
        self.assertEqual(before,(a.knowledge.fingerprint(),a.teaching.copy(),len(a.feedback)))

    def test_corruption_control(self):
        x=RelationalPair(scenario="corrupted",rounds=2).run()
        for r in x["results"]:
            for a in r["agents"].values():
                self.assertFalse(a["choices"]["relational"]["accepted"])
                self.assertEqual(a["metrics"]["relational"],a["metrics"]["local"])
                self.assertTrue(a["private_unchanged"])

    def test_full_structure_continues_across_cycles(self):
        x=RelationalPair(rounds=2,full=True).run()
        for agent in x["agents"].values():
            self.assertEqual(agent["neural_populations"],18)
            self.assertEqual(agent["principal_states"],343)
            self.assertEqual(agent["cord_states"],2401)
            self.assertEqual(len(agent["feedback"]),2)
        self.assertFalse(x["external_validation"])


if __name__=="__main__":
    unittest.main()
