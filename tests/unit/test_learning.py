import unittest
from dataclasses import replace

from atlas.worlds.learning import (
    COMMON_SCHEMA, TOTAL, CollectiveSource, Dialogue, ExperienceMemory, LearningPair, Skill, combine, digest,
)


class TestLearning(unittest.TestCase):
    def test_skill_statistics_and_private_memory(self):
        a,b=ExperienceMemory("A"),ExperienceMemory("B")
        obs={"sensory":1,"electrical":0,"optical":1}
        a.learn("A",obs,1,0)
        b.learn("A",obs,0,0)
        self.assertEqual(a.skill("A").correct,(1,0,1))
        self.assertEqual(b.skill("A").correct,(0,1,0))
        self.assertNotEqual(a.fingerprint(),b.fingerprint())
        self.assertEqual(combine(a.skill("A"),b.skill("A")),(.5,.5,.5))
        with self.assertRaises(ValueError):
            a.learn("A",obs,1,0)
        with self.assertRaises(ValueError):
            combine(a.skill("A"),a.skill("A"))

    def test_source_lineage_dedup_and_delayed_dialogue(self):
        source=CollectiveSource()
        skill=Skill("A","A",(9,5,2),10,digest("a"))
        m=Dialogue("A","B",0,"offer","A","Proposta",skill)
        self.assertTrue(source.send(m,0))
        self.assertEqual(source.receive("B",0),())
        self.assertEqual(source.receive("B",1),())
        self.assertEqual(source.receive("B",2),(m,))
        self.assertTrue(source.send(replace(m,tick=3,kind="response"),3))
        self.assertEqual(source.count["new_skills"],1)
        self.assertEqual(source.count["duplicate_skill"],1)
        conflicting=replace(skill,correct=(0,0,0))
        self.assertFalse(source.send(replace(m,tick=4,skill=conflicting),4))
        self.assertEqual(source.count["conflicting_lineage"],1)
        with self.assertRaises(ValueError):
            source.send(m,8)
        source.connected=False
        self.assertFalse(source.send(replace(m,tick=9),9))
        self.assertEqual(source.receive("B",9),())

    def test_two_organisms_retention_individuality_and_live_prediction(self):
        model=LearningPair()
        result=model.run()
        self.assertEqual(len(result["timeline"]),TOTAL)
        self.assertEqual([r["tick"] for r in result["timeline"]],list(range(TOTAL)))
        self.assertEqual(result["source_cut_tick"],TOTAL-60)
        self.assertFalse(result["source_connected"])
        self.assertTrue(all(not r["source_connected"] for r in result["timeline"][-60:]))
        self.assertEqual(model.organisms["A"].schema,COMMON_SCHEMA)
        self.assertIsNot(model.organisms["A"].knowledge,model.organisms["B"].knowledge)
        self.assertNotEqual(result["agents"]["A"]["private_after"],result["agents"]["B"]["private_after"])
        for who,o in model.organisms.items():
            state=result["agents"][who]
            self.assertEqual(state["training_counts"][who],120)
            self.assertEqual(state["training_counts"][o.partner],16)
            self.assertEqual(state["private_before"],state["private_after"])
            self.assertEqual(state["neural_populations"],18)
            self.assertEqual(state["principal_states"],343)
            self.assertAlmostEqual(state["energy_residual"],0.,places=8)
            self.assertEqual(state["material_residual"],0)
            self.assertGreaterEqual(state["peer_reviews"],1)
            self.assertEqual(result["retention"][who]["live"],result["retention"][who]["other"]["validated"])
            with self.assertRaises(RuntimeError):
                o.observe_outcome(o.trace[-1])
        self.assertGreaterEqual(result["source_counts"]["duplicate_skill"],2)
        self.assertEqual(result["source_counts"]["new_skills"],2)
        self.assertTrue(all(state["received_proposals"]==1 for state in result["agents"].values()))

    def test_bad_knowledge_is_not_assimilated(self):
        for scenario in ("shifted","corrupted"):
            result=LearningPair(scenario=scenario).run()
            for who in ("A","B"):
                state=result["agents"][who]
                self.assertEqual(state["acquired"],{})
                scores=result["retention"][who]["other"]
                self.assertEqual(scores["local"],scores["validated"])
                self.assertGreater(scores["blind"]["brier"],scores["local"]["brier"])

    def test_connection_not_required_for_owned_learning(self):
        result=LearningPair(connected=False).run()
        for who,state in result["agents"].items():
            self.assertEqual(state["received_proposals"],0)
            self.assertEqual(state["acquired"],{})
            self.assertEqual(result["retention"][who]["other"]["local"],result["retention"][who]["other"]["validated"])
        self.assertEqual(len(result["dialogue"]),0)

    def test_full_existing_aggregate_and_causal_skill_retention(self):
        result=LearningPair(full=True).run()
        for state in result["agents"].values():
            self.assertEqual(state["cord_states"],2401)
            self.assertEqual(state["principal_states"],343)
            self.assertEqual(state["neural_populations"],18)
            self.assertEqual(state["private_before"],state["private_after"])
        self.assertFalse(result["external_validation"])


if __name__=="__main__":
    unittest.main()
