"""Independent task-only holdout of the v0.10 two-step allocation policy.

Policy is frozen before this new seed family: lookahead versus equal-budget
parallel and validation-selected static plans. No simulated body is run here.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from statistics import mean

from atlas.worlds.dyad import IDS
from atlas.worlds.evolution import (
    BASE_RATES, GOALS, PLAN_VERIFY, SELF_VERIFY, STATIC, TEST, TRAIN, ProbeMind,
    cases, contract, evaluate, intervals, metrics, tension_at,
)

REGIMES=("low","medium","high","ramp")
POLICIES=("solo_A","solo_B","average","parallel","best_static","lookahead")


def run(repeats=12,seed=35100341,rounds=3):
    if type(repeats) is not int or not 2<=repeats<=32 or type(rounds) is not int or not 2<=rounds<=16:
        raise ValueError("Invalid holdout dimensions")
    if type(seed) is not int or not 0<=seed<2**31-10_000_000:
        raise ValueError("Invalid seed")
    samples=[]
    for j in range(repeats):
        for regime in REGIMES:
            minds={w:ProbeMind(w) for w in IDS}
            cycles=[]
            for c in range(rounds):
                t=tension_at(regime,c,rounds)
                actual=tuple(tuple(contract(r,t) for r in a) for a in BASE_RATES)
                base=seed+j*1021+c*31_009
                train=cases(base+101,TRAIN,actual)
                own=cases(base+307,SELF_VERIFY,actual)
                for m in minds.values():
                    m.learn(c,train,own)
                rates=tuple(minds[w].rates for w in IDS)
                verify=cases(base+601,PLAN_VERIFY,actual)
                fixed={}
                for goal in GOALS:
                    subset=[a for a in verify if a.goal==goal]
                    value={p:metrics(subset,evaluate(subset,rates,p))["brier"] for p in STATIC}
                    fixed[goal]=min(value,key=value.get)
                test=cases(base+907,TEST,actual)
                policies=dict(solo_A="solo_A",solo_B="solo_B",average="average",parallel="static_2",
                              best_static=fixed,lookahead="lookahead")
                scores={p:metrics(test,evaluate(test,rates,method))["brier"] for p,method in policies.items()}
                cycles.append(dict(cycle=c+1,tension=t,brier=scores,calibration={w:minds[w].rates for w in IDS},fixed=fixed))
            samples.append(dict(seed=seed+j*1021,regime=regime,cycles=cycles))
    summary={}
    for regime in REGIMES:
        group=[s for s in samples if s["regime"]==regime]
        rows=[r for s in group for r in s["cycles"]]
        gains={p:[mean(r["brier"][p]-r["brier"]["lookahead"] for r in s["cycles"]) for s in group]
               for p in ("average","parallel","best_static")}
        summary[regime]=dict(brier={p:mean(r["brier"][p] for r in rows) for p in POLICIES},
                              gain={p:mean(g) for p,g in gains.items()},interval={p:intervals(g) for p,g in gains.items()},
                              wins=sum(r["brier"]["lookahead"]<r["brier"]["parallel"] for r in rows),
                              losses=sum(r["brier"]["lookahead"]>r["brier"]["parallel"] for r in rows))
    return dict(version="0.10.0",seed=seed,repeats=repeats,rounds=rounds,sessions=len(samples),
                heldout_tasks=len(samples)*rounds*TEST,summary=summary,samples=samples,
                design="independent task-only confirmatory allocation benchmark; four probes per policy; no physiology",
                external_validation=False)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--repeats",type=int,default=12)
    p.add_argument("--seed",type=int,default=35100341)
    p.add_argument("--rounds",type=int,default=3)
    p.add_argument("--output",type=Path)
    a=p.parse_args()
    result=run(a.repeats,a.seed,a.rounds)
    raw=json.dumps(result,ensure_ascii=False,allow_nan=False,separators=(",",":"))
    if a.output:
        a.output.write_text(raw+"\n",encoding="utf-8")
    else:
        print(raw)


if __name__=="__main__":
    main()
