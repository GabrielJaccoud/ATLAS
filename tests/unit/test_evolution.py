import json
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path

from atlas.worlds.evolution import (
    BASE_RATES, BUDGET, DYNAMIC, GOALS, PLANS, TEST, TRAIN, EvolutionPair,
    ProbeMind, ProbeSession, average, cases, checkpoint, evaluate, goal_probability,
    plan_selection, planned, restore, state_digest, tension_at,
)


class TestEvolution(unittest.TestCase):
    def test_composition_and_budget(self):
        for goal in GOALS:
            for x in (0,1):
                for y in (0,1):
                    expected={"xor":x^y,"and":x&y,"or":x|y}[goal]
                    self.assertEqual(goal_probability(goal,x,y),expected)
        tape=cases(19,1,BASE_RATES)[0].tape
        for strategy in PLANS:
            p,log=planned(tape,"xor",BASE_RATES,strategy,audit=True)
            self.assertTrue(0<=p<=1)
            self.assertEqual(len(log),BUDGET)
            self.assertEqual({a for a,*_ in log},{"A","B"})
            self.assertEqual(len({(a,f,j) for a,f,j,*_ in log}),BUDGET)
            self.assertTrue(all(send<receive for *_,send,receive in log))
            self.assertTrue(all(log[i][5]<log[i+1][4] for i in range(BUDGET-1)))
        s=ProbeSession(tape,BASE_RATES)
        for _ in range(BUDGET):
            s.measure(0,0)
        with self.assertRaises(RuntimeError):
            s.measure(0,0)

    def test_label_blind_and_future_blind(self):
        rows=cases(37,20,BASE_RATES)
        fake=[replace(c,target=1-c.target,truth=(1-c.truth[0],1-c.truth[1])) for c in rows]
        for policy in ("solo_A","solo_B","average",*PLANS):
            self.assertEqual(evaluate(rows,BASE_RATES,policy),evaluate(fake,BASE_RATES,policy))
        c=rows[0]
        _,reports=planned(c.tape,c.goal,BASE_RATES,"lookahead",audit=True)
        # Change every unmeasured tape cell; selected reports and forecast
        # cannot change because planner only uses already received evidence.
        used={(0 if who=="A" else 1,f,j) for who,f,j,*_ in reports}
        altered=tuple(tuple(tuple(v if (a,f,j) in used else 1-v for j,v in enumerate(col))
                            for f,col in enumerate(agent)) for a,agent in enumerate(c.tape))
        self.assertEqual(planned(altered,c.goal,BASE_RATES,"lookahead",audit=True),
                         planned(c.tape,c.goal,BASE_RATES,"lookahead",audit=True))

    def test_private_minds_version_and_validation(self):
        a,b=ProbeMind("A"),ProbeMind("B")
        for c in range(3):
            train=cases(11+c*97,TRAIN,BASE_RATES)
            verify=cases(56+c*97,32,BASE_RATES)
            a.learn(c,train,verify)
            b.learn(c,train,verify)
        self.assertIsNot(a.records,b.records)
        self.assertNotEqual(a.fingerprint(),b.fingerprint())
        self.assertEqual(len(a.records),3*TRAIN)
        for m in (a,b):
            for i,v in enumerate(m.versions):
                self.assertEqual(v["owner"],m.who)
                self.assertEqual(v["parent"],m.versions[i-1]["hash"] if i else None)
                self.assertLessEqual(v["verification"][v["chosen"]],v["verification"]["retained"])
        self.assertGreater(a.rates[0],a.rates[1])
        self.assertGreater(b.rates[1],b.rates[0])

    def test_complementary_roles_not_additional_measurements(self):
        # Perfect expertise in primary channel, chance in secondary.
        rates=((.99,.5),(.5,.99))
        rows=cases(97,180,rates)
        pooled=evaluate(rows,rates,"static_2")
        simple=[average(c.tape,c.goal,rates) for c in rows]
        def err(p):
            return sum((v-c.target)**2 for v,c in zip(p,rows,strict=True))
        self.assertLess(err(pooled),err(simple))
        fixed,choice,details=plan_selection(rows,rates)
        for goal in GOALS:
            self.assertIn(choice[goal],PLANS)
            if choice[goal] in DYNAMIC:
                self.assertLess(details[goal]["validation"][choice[goal]],details[goal]["validation"][fixed[goal]])

    def test_checkpoint_resume_and_tamper(self):
        pair=EvolutionPair(seed=31102107,regime="ramp",rounds=2)
        pair.step_round()
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/"checkpoint.json"
            saved=checkpoint(pair,path)
            restored=restore(path)
            self.assertEqual(state_digest(pair),state_digest(restored))
            self.assertEqual(saved["body"]["completed"],1)
            self.assertEqual(pair.step_round(),restored.step_round())
            self.assertEqual(state_digest(pair),state_digest(restored))
            payload=json.loads(path.read_text())
            payload["body"]["completed"]=0
            path.write_text(json.dumps(payload))
            with self.assertRaises(ValueError):
                restore(path)

    def test_independent_allocation_holdout(self):
        from atlas.worlds.evolution_holdout import run
        result=run(repeats=2,seed=39600041,rounds=2)
        self.assertEqual(result["sessions"],8)
        self.assertEqual(result["heldout_tasks"],8*2*TEST)
        self.assertEqual(set(result["summary"]),{"low","medium","high","ramp"})
        for data in result["summary"].values():
            self.assertEqual(data["wins"]+data["losses"],4)
            self.assertTrue(all(0<=v<=1 for v in data["brier"].values()))

    def test_tensions_and_trial_accounting(self):
        self.assertEqual(tension_at("ramp",0,3),.15)
        self.assertAlmostEqual(tension_at("ramp",2,3),.85)
        pair=EvolutionPair(rounds=2,regime="high")
        r=pair.step_round()["task"]
        self.assertEqual(r["states"]["A"]["tension"],.85)
        self.assertEqual(r["states"]["B"]["tension"],.85)
        self.assertEqual(sum(r["probes"].values()),TEST*BUDGET)
        self.assertEqual(len(set(r["split_fingerprints"].values())),4)
        self.assertTrue(r["independent_check"])
        self.assertEqual(pair.organisms["A"].aggregate.organism.c.stress,.85)
        self.assertEqual(pair.organisms["B"].aggregate.organism.c.stress,.85)


if __name__=="__main__":
    unittest.main()
