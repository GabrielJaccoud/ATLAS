"""NEXUS 0.19: bounded interdisciplinary mechanism synthesis.

Four synthetic engineering experiments plus a composed pipeline. A design is
a finite set of weights over registered mechanisms, not arbitrary executable
code or a physiological/physical hypothesis validated in the real world.
"""
from __future__ import annotations

import argparse
import json
import math
import random
from collections import Counter, defaultdict
from itertools import product
from statistics import mean

from atlas.worlds.alexandria import initialize
from atlas.worlds.forge import ACTORS, SOURCE_DIGEST, PRINCIPLES
from atlas.worlds.mnemos import Memory, canonical, hash_obj

VERSION="0.19.0"
TASKS=("network","memory","homeostasis","photon","pipeline")
CONDITIONS=("stable","noise","shift")
MODES=("single","fixed_cross","creative","collective")
CYCLES=5
SELECT=8
CONFIRM=8
FINAL=16
BUDGET=4
BASE=(1,0,0,0)
SINGLE=tuple(tuple(int(i==j) for i in range(4)) for j in range(4))
FIXED=(BASE,(1,1,0,0),(1,0,1,0),(1,0,0,1))
GRAMMAR=tuple(w for w in product(range(3),repeat=4) if 2<=sum(x>0 for x in w)<=3 and 2<=sum(w)<=4)
MECHANISMS={
 "network":("latency routing","plasticity/recent reliability","homeostatic congestion","conservative redundancy"),
 "memory":("lexical similarity","spatial topic adjacency","temporal retrieval","source quality"),
 "homeostasis":("proportional correction","integral feedback","demand forecasting","damped correction"),
 "photon":("intensity estimate","reference subtraction","matched modulation","robust consensus"),
 "pipeline":("direct local","adaptive/reference","topological/forecast","conservative feedback"),
}
SOURCES={
 "network":("card:life","card:robotics","card:computing","tool:networkx"),
 "memory":("card:architecture","card:computing","card:humanities","tool:sqlite"),
 "homeostasis":("card:physio","card:engineering","card:robotics","tool:openmodelica"),
 "photon":("card:frontiers","card:advanced","card:math","card:physio","tool:scipy"),
 "pipeline":("card:creative","card:engineering","card:computing","card:robotics","card:frontiers","tool:scipy"),
}
SCHEMA="""
CREATE TABLE IF NOT EXISTS synthesis_trial(
 id TEXT PRIMARY KEY, campaign TEXT NOT NULL, actor TEXT NOT NULL, cycle INTEGER NOT NULL,
 body TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS synthesis_campaign(
 id TEXT PRIMARY KEY, body TEXT NOT NULL, digest TEXT NOT NULL);
"""
POLICY=hash_obj([VERSION,SOURCE_DIGEST,BUDGET,SELECT,CONFIRM,FINAL,CYCLES,MECHANISMS,SOURCES,GRAMMAR])


def rng(*parts):
    return random.Random(int(hash_obj(parts)[:16],16))


def clip(x,low=0.,high=1.):
    return min(high,max(low,x))


def poisson(r,rate):
    # Exact Knuth sampler for the small synthetic rates in this model.
    limit=math.exp(-rate)
    k=0
    p=1.
    while p>limit:
        k+=1
        p*=r.random()
    return k-1


def create_case(r,task,condition):
    noise={"stable":.07,"noise":.22,"shift":.16}[condition]
    if task=="network":
        rows=[]
        actual=[]
        for _ in range(4):
            reliability=r.uniform(.2,.98)
            latency=r.uniform(.05,.9)
            load=r.uniform(.05,.95)
            previous=clip(reliability+r.gauss(0,.08)+(r.choice((-.35,.35)) if condition=="shift" else 0))
            current=clip(reliability+r.gauss(0,noise))
            observed_load=clip(load+r.gauss(0,noise/2))
            observed_latency=clip(latency+r.gauss(0,noise/2))
            rows.append((1-observed_latency,current,1-observed_load,
                         min(previous,current)*(1-observed_load)))
            actual.append(clip(reliability*(1-load)-.18*latency+.18))
        return {"obs":rows,"truth":actual}
    if task=="memory":
        target=r.randrange(8)
        rows=[]
        for i in range(8):
            good=i==target
            lexical=clip(.52+.25*good+r.gauss(0,.20+noise/2))
            position=clip(.42+.38*good+r.gauss(0,.19+noise/2))
            recency=clip(.36+(.4 if condition!="shift" else -.08)*good+r.gauss(0,.24))
            quality=clip(.48+.3*good+r.gauss(0,.20+noise/2))
            rows.append((lexical,position,recency,quality))
        return {"obs":rows,"truth":target}
    if task=="homeostasis":
        # The controller receives only the current noisy demand estimate and its
        # own queue state; actual incoming work is applied after an action.
        arrivals=[]
        signals=[]
        base=r.uniform(.26,.85)
        for i in range(18):
            surge=.40 if condition=="shift" and i>=9 else 0.
            actual=clip(base+surge+r.gauss(0,.08+noise),.02,1.55)
            arrivals.append(actual)
            forecasts=clip(actual+r.gauss(0,noise*1.3),0.,1.55)
            signals.append(forecasts)
        return {"obs":signals,"truth":arrivals,"initial":r.uniform(.1,1.4)}
    if task=="photon":
        bit=r.randrange(2)
        # An intentionally classical modulated source; background varies and
        # paired reference has independent photon shot noise.
        signal=3.0 if condition!="noise" else 2.3
        dark=3.0
        offsets=[r.uniform(0,3.0 if condition!="stable" else .5) for _ in range(8)]
        if condition=="shift":
            dark+=2.0
        pattern=[i%2==0 for i in range(8)]
        counts=[poisson(r,dark+bg+signal*bit*on) for bg,on in zip(offsets,pattern,strict=True)]
        control=[poisson(r,dark+bg) for bg in offsets]
        # Four estimators with the same observable counts/reference; threshold
        # is fixed by the synthetic emitter spec, not calibrated on test labels.
        diff=[a-b for a,b in zip(counts,control,strict=True)]
        plus=[a for a,on in zip(counts,pattern,strict=True) if on]
        minus=[a for a,on in zip(counts,pattern,strict=True) if not on]
        plus_ref=[a for a,on in zip(diff,pattern,strict=True) if on]
        direct=mean(plus)-3.25-signal/2
        reference=mean(plus_ref)-signal/2
        matched=mean(plus)-mean(minus)-signal/2
        robust=(sorted(plus_ref)[1]+sorted(plus_ref)[2])/2-signal/2
        return {"obs":(direct,reference,matched,robust),"truth":bit}
    if task=="pipeline":
        return {t:create_case(r,t,condition) for t in TASKS[:-1]}
    raise ValueError("Unknown laboratory task")


def checked_weights(w):
    if not isinstance(w,(tuple,list)) or len(w)!=4 or any(type(x) is not int for x in w):
        raise ValueError("Recipe must contain four integer weights")
    w=tuple(w)
    if w not in SINGLE and w not in GRAMMAR:
        raise ValueError("Recipe outside finite grammar")
    return w


def mix(w,values):
    return sum(a*b for a,b in zip(w,values,strict=True))/sum(w)


def reward(task,w,case):
    """One minus bounded loss. Environment truth is used only for evaluation."""
    if task=="network":
        choice=max(range(4),key=lambda i:mix(w,case["obs"][i]))
        return 1.-(max(case["truth"])-case["truth"][choice])
    if task=="memory":
        choice=max(range(8),key=lambda i:mix(w,case["obs"][i]))
        return float(choice==case["truth"])
    if task=="homeostasis":
        queue=case["initial"]
        integral=0.
        previous=.55
        losses=[]
        for forecast,arrival in zip(case["obs"],case["truth"],strict=True):
            error=queue-.6
            integral=clip(integral+error*.13,-.45,.45)
            actions=(.55+.45*error,.55+.55*error+integral,forecast+.5*error,
                     previous+.3*error)
            service=clip(mix(w,actions),0.,1.65)
            queue=clip(queue+arrival-service,0.,8.)
            losses.append(clip(abs(queue-.6)/3+.07*service+.08*abs(service-previous)))
            previous=service
        return 1.-mean(losses)
    if task=="photon":
        predicted=int(mix(w,case["obs"])>0)
        return float(predicted==case["truth"])
    if task=="pipeline":
        values=[reward(t,w,case[t]) for t in TASKS[:-1]]
        # Multiobjective integrated pipeline: poor subsystem performance matters.
        return .75*mean(values)+.25*min(values)
    raise ValueError("Unknown task")


def cases(seed,actor,cycle,task,condition,split,n):
    r=rng(seed,actor,cycle,task,condition,split)
    return [create_case(r,task,condition) for _ in range(n)]


def evaluate(task,recipe,rows):
    w=checked_weights(recipe)
    return mean(reward(task,w,c) for c in rows)


def proposals(seed,actor,cycle,task,mode,personal,peer):
    r=rng(seed,actor,cycle,task,"proposal")
    if mode=="single":
        return list(SINGLE)
    if mode=="fixed_cross":
        return list(FIXED)
    result=[BASE]
    if mode=="collective" and peer:
        result.append(peer)
    if personal and personal in GRAMMAR and personal not in result:
        result.append(personal)
    # Protected novelty: generate bounded new arrangements, never executable
    # source code, and always leave room for independent exploration.
    pool=[w for w in GRAMMAR if w not in result]
    result.extend(r.sample(pool,BUDGET-len(result)))
    return result


def peer_candidate(history,actor,task,cycle):
    grouped=defaultdict(dict)
    for e in history:
        if e["cycle"]>=cycle or e["actor"]==actor or e["task"]!=task:
            continue
        w=tuple(e["selected"])
        if w not in GRAMMAR:
            continue
        # One receipt per actor, negative confirmations included.
        grouped[w][e["actor"]]=e["confirm_gain"] if e["accepted"] else min(0.,e["confirm_gain"])
    eligible=[]
    for w,rs in grouped.items():
        if len(rs)>=2 and len({a[0] for a in rs})>=2 and mean(rs.values())>.004:
            eligible.append((mean(rs.values()),w))
    return max(eligible)[1] if eligible else None


def study(seed,actor,cycle,task,condition,mode,personal=None,peer=None):
    ds=cases(seed,actor,cycle,task,condition,"selection",SELECT)
    cs=cases(seed,actor,cycle,task,condition,"confirmation",CONFIRM)
    fs=cases(seed,actor,cycle,task,condition,"unseen",FINAL)
    candidates=proposals(seed,actor,cycle,task,mode,personal,peer)
    if len(set(candidates))!=BUDGET:
        raise RuntimeError("Candidate budget mismatch")
    selection=[evaluate(task,w,ds) for w in candidates]
    selected=candidates[max(range(BUDGET),key=lambda i:selection[i])]
    gain=evaluate(task,selected,cs)-evaluate(task,BASE,cs)
    accepted=selected!=BASE and selection[candidates.index(selected)]>selection[0]+.004 and gain>.004
    used=selected if accepted else BASE
    result={"actor":actor,"cycle":cycle,"task":task,"condition":condition,"mode":mode,
            "candidates":[list(w) for w in candidates],"selected":list(selected),"used":list(used),
            "accepted":accepted,"confirm_gain":gain,"peer_used":peer is not None and used==peer,
            "final":evaluate(task,used,fs),"baseline":evaluate(task,BASE,fs),
            "observations":SELECT+CONFIRM+FINAL,"candidate_evaluations":BUDGET}
    if task=="photon":
        for key,w in (("candidate",used),("baseline",BASE)):
            predictions=[(int(mix(w,c["obs"])>0),c["truth"]) for c in fs]
            result[key+"_fp"]=sum(p==1 and y==0 for p,y in predictions)
            result[key+"_tp"]=sum(p==1 and y==1 for p,y in predictions)
        result["negatives"]=sum(c["truth"]==0 for c in fs)
        result["positives"]=FINAL-result["negatives"]
    return result


def campaign(seed,condition,mode):
    if condition not in CONDITIONS or mode not in MODES or type(seed) is not int or seed<0:
        raise ValueError("Invalid campaign")
    if hash_obj(PRINCIPLES)!=SOURCE_DIGEST:
        raise RuntimeError("Source principles changed")
    if hash_obj([VERSION,SOURCE_DIGEST,BUDGET,SELECT,CONFIRM,FINAL,CYCLES,MECHANISMS,SOURCES,GRAMMAR])!=POLICY:
        raise RuntimeError("Synthesis policy changed")
    history=[]
    personal={}
    for cycle in range(CYCLES):
        previous=history[:]
        for i,actor in enumerate(ACTORS):
            task=TASKS[(i+cycle)%len(TASKS)]
            peer=peer_candidate(previous,actor,task,cycle) if mode=="collective" else None
            row=study(seed,actor,cycle,task,condition,mode,personal.get(actor),peer)
            # Only independent confirmation, never final holdout, informs later designs.
            if row["accepted"] and mode in ("creative","collective"):
                personal[actor]=tuple(row["used"])
            history.append(row)
    return history


def summarize(rows):
    nums=Counter()
    for e in rows:
        nums.update({"studies":1,"accepted":int(e["accepted"]),"peer_used":int(e["peer_used"]),
                     "tests":FINAL,"observations":e["observations"],"candidates":e["candidate_evaluations"]})
    tasks={}
    for t in TASKS:
        rs=[e for e in rows if e["task"]==t]
        tasks[t]={"score":mean(e["final"] for e in rs),"baseline":mean(e["baseline"] for e in rs),
                  "studies":len(rs),"accepted":sum(e["accepted"] for e in rs)}
        if t=="photon":
            for metric,total in (("fp","negatives"),("tp","positives")):
                tasks[t][metric+"_rate"]=sum(e["candidate_"+metric] for e in rs)/max(1,sum(e[total] for e in rs))
                tasks[t]["baseline_"+metric+"_rate"]=sum(e["baseline_"+metric] for e in rs)/max(1,sum(e[total] for e in rs))
    return {"score":mean(e["final"] for e in rows),"baseline":mean(e["baseline"] for e in rows),
            "negative_final":sum(e["final"]<e["baseline"]-1e-9 for e in rows),
            "tasks":tasks,"audit":dict(nums)}


def run_persistent(path,seed,condition,mode):
    rows=campaign(seed,condition,mode)
    with Memory(path) as m:
        library=initialize(m)
        active={r["origin"]:r for r in library.records()}
        evidence={t:[{"id":active[o]["id"],"origin":o,"domain":active[o]["domain"]} for o in origins if o in active]
                  for t,origins in SOURCES.items()}
        # A missing or superseded source does not self-validate a design.
        for t,refs in evidence.items():
            if len({r["domain"] for r in refs})<2:
                raise ValueError("Insufficient interdisciplinary catalog references: "+t)
        m.db.executescript(SCHEMA)
        for table in ("synthesis_trial","synthesis_campaign"):
            for action in ("UPDATE","DELETE"):
                m.db.execute(f"CREATE TRIGGER IF NOT EXISTS {table}_no_{action.lower()} BEFORE {action} ON {table} BEGIN SELECT RAISE(ABORT,'immutable synthesis'); END")
        identifier=hash_obj([VERSION,POLICY,seed,condition,mode,evidence])
        summary={"version":VERSION,"policy":POLICY,"seed":seed,"condition":condition,"mode":mode,
                 "identities":len(ACTORS),"campaign":identifier,"references":evidence,**summarize(rows),
                 "status":"synthetic_candidate_only"}
        with m.db:
            m.db.execute("BEGIN IMMEDIATE")
            for e in rows:
                record={**e,"campaign":identifier,"references":evidence[e["task"]],
                        "mechanisms":[v for v,w in zip(MECHANISMS[e["task"]],e["used"],strict=True) if w],
                        "status":"synthetic_trial_not_physical_evidence"}
                key=hash_obj(record)
                m.db.execute("INSERT OR IGNORE INTO synthesis_trial VALUES(?,?,?,?,?)",
                             (key,identifier,e["actor"],e["cycle"],canonical(record)))
                library._private(e["actor"],e["cycle"],{"kind":"synthesis","trial":key,"campaign":identifier,
                    "sources":[r["id"] for r in evidence[e["task"]]],"accepted":e["accepted"]})
                if e["accepted"]:
                    # Only validation outcome and proposed recipe, no raw inputs
                    # or held-out evaluation labels; candidate, not ATLAS promotion.
                    m._append(e["actor"][0],"shared",e["cycle"],"synthesis_candidate",key,
                              {"actor":e["actor"],"task":e["task"],"recipe":e["used"],
                               "confirmation_gain":e["confirm_gain"],"references":evidence[e["task"]],
                               "status":"synthetic_candidate_only"})
            m.db.execute("INSERT OR IGNORE INTO synthesis_campaign VALUES(?,?,?)",
                         (identifier,canonical(summary),hash_obj(summary)))
        return summary


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--db",default="nexus-meta.sqlite3")
    p.add_argument("--seed",type=int,default=192501)
    p.add_argument("--condition",choices=CONDITIONS,default="noise")
    p.add_argument("--mode",choices=MODES,default="creative")
    a=p.parse_args()
    print(json.dumps(run_persistent(a.db,a.seed,a.condition,a.mode),indent=2,ensure_ascii=False))


if __name__=="__main__":
    main()
