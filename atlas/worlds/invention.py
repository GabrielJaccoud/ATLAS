"""NEXUS v0.20 inventive intelligence: bounded symbolic design and controlled tests."""
from __future__ import annotations

import argparse
import json
from collections import defaultdict
from statistics import mean

from atlas.worlds.alexandria import initialize
from atlas.worlds.creative_synthesis import (
    BASE, CONDITIONS, GRAMMAR, SINGLE, SOURCES, TASKS, cases, clip, poisson, rng,
)
from atlas.worlds.forge import ACTORS, PRINCIPLES, SOURCE_DIGEST
from atlas.worlds.inventive_dsl import MAX_NODES, blend, compile_recipe, compile_tree, mutate, random_tree
from atlas.worlds.mnemos import Memory, canonical, hash_obj

VERSION="0.20.0"
MODES=("weighted","inventive","relational","adaptive")
CYCLES=6
BUDGET=6
TRAIN=8
VALID=8
TEST=12
OOD=12
SCHEMA="""
CREATE TABLE IF NOT EXISTS invention_campaign(id TEXT PRIMARY KEY, config TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS invention_trial(id TEXT PRIMARY KEY, campaign TEXT NOT NULL,
 actor TEXT NOT NULL, cycle INTEGER NOT NULL, body TEXT NOT NULL, UNIQUE(campaign,actor,cycle));
CREATE TABLE IF NOT EXISTS invention_receipt(id TEXT PRIMARY KEY, body TEXT NOT NULL);
"""
POLICY=hash_obj([VERSION,SOURCE_DIGEST,MODES,CYCLES,BUDGET,TRAIN,VALID,TEST,OOD,MAX_NODES,SOURCES])
QUESTIONS={
 "network":"Como escolher rotas confiáveis sob latência, falhas e congestionamento?",
 "memory":"Como recuperar um registro correto quando a recência ou similaridade engana?",
 "homeostasis":"Como estabilizar uma fila de trabalho sob demanda variável sem desperdício?",
 "photon":"Como distinguir um sinal óptico clássico modulado de ruído e deriva no fundo?",
 "pipeline":"Como integrar subsistemas diferentes sem sacrificar o pior deles?",
}
# Seed templates express general physical/engineering principles, not outcomes.
# Newly generated structures go beyond these templates by mutation/random trees.
TEMPLATES=(
 ("mul",("x",1),("x",2)),
 ("avg",("x",0),("min",("x",1),("x",2))),
 ("gate",("diff",("x",1),("x",3)),("avg",("x",1),("x",2)),("x",3)),
 ("max",("min",("x",0),("x",1)),("min",("x",2),("x",3))),
 ("avg",("x",2),("avg",("x",1),("x",3))),
 ("diff",("avg",("x",1),("x",2)),("c",.25)),
)


def ood_case(r,task):
    """Independent stress generator; never used to choose or share a recipe."""
    if task=="network":
        rows=[]
        true=[]
        bias=r.gauss(0,.18)
        for _ in range(4):
            rel=r.uniform(.15,.99)
            lat=r.uniform(.05,.95)
            load=r.uniform(.05,.98)
            obs=clip(rel+bias+r.gauss(0,.16))
            congest=clip(load+r.gauss(0,.15))
            rows.append((1-clip(lat+r.gauss(0,.15)),obs,1-congest,
                         min(obs,clip(rel+r.gauss(0,.25)))*(1-congest)))
            true.append(clip(rel*(1-load)-.18*lat+.18))
        return {"obs":rows,"truth":true}
    if task=="memory":
        target=r.randrange(8)
        distract=(target+1+r.randrange(7))%8
        rows=[]
        for i in range(8):
            good=i==target
            rows.append((clip(.45+.26*good+.32*(i==distract)+r.gauss(0,.22)),
                         clip(.42+.35*good+r.gauss(0,.25)),
                         clip(.5-.15*good+r.gauss(0,.27)),
                         clip(.35+.33*good+r.gauss(0,.25))))
        return {"obs":rows,"truth":target}
    if task=="homeostasis":
        arr=[]
        obs=[]
        base=r.uniform(.3,.8)
        last=base
        for i in range(18):
            actual=clip(base+(.55 if 5<=i<=9 else -.15 if i>13 else 0)+r.gauss(0,.13),.02,1.55)
            arr.append(actual)
            obs.append(clip(.6*actual+.4*last+r.gauss(0,.20),0.,1.55))
            last=actual
        return {"obs":obs,"truth":arr,"initial":r.uniform(.1,1.6)}
    if task=="photon":
        bit=r.randrange(2)
        strength=r.uniform(1.6,4.2)
        dark=r.uniform(3.,8.)
        pairs=[(poisson(r,dark+j*.18+strength*bit*(j%2==0)),poisson(r,dark+j*.18)) for j in range(8)]
        plus=[a for j,(a,b) in enumerate(pairs) if j%2==0]
        minus=[a for j,(a,b) in enumerate(pairs) if j%2]
        diff=[a-b for j,(a,b) in enumerate(pairs) if j%2==0]
        return {"obs":(mean(plus)-3.25-1.5,mean(diff)-1.5,mean(plus)-mean(minus)-1.5,
                       mean(sorted(diff)[1:3])-1.5),"truth":bit}
    if task=="pipeline":
        return {t:ood_case(r,t) for t in TASKS[:-1]}
    raise ValueError("Unknown task")


def action_score(task,fn,case):
    """Return normalized score and optical diagnostics; no access to truth in policy."""
    if task in ("network","memory"):
        pick=max(range(len(case["obs"])),key=lambda i:fn(case["obs"][i]))
        score=1-(max(case["truth"])-case["truth"][pick]) if task=="network" else float(pick==case["truth"])
        return score,0,0,0,0
    if task=="homeostasis":
        q=case["initial"]
        integral=0.
        previous=.55
        loss=[]
        for forecast,arrival in zip(case["obs"],case["truth"],strict=True):
            error=q-.6
            integral=clip(integral+error*.13,-.45,.45)
            service=clip(fn((.55+.45*error,.55+.55*error+integral,forecast+.5*error,previous+.3*error)),0.,1.65)
            q=clip(q+arrival-service,0.,8.)
            loss.append(clip(abs(q-.6)/3+.07*service+.08*abs(service-previous)))
            previous=service
        return 1-mean(loss),0,0,0,0
    if task=="photon":
        y=case["truth"]
        p=int(fn(case["obs"])>0)
        return float(p==y),int(p==1 and y==0),int(p==1 and y==1),int(y==0),int(y==1)
    if task=="pipeline":
        scores=[action_score(t,fn,case[t])[0] for t in TASKS[:-1]]
        return .75*mean(scores)+.25*min(scores),0,0,0,0
    raise ValueError("Unknown task")


def measure(task,p,rows):
    rs=[action_score(task,p.fn,c) for c in rows]
    return {"score":mean(x[0] for x in rs),"fp":sum(x[1] for x in rs),"tp":sum(x[2] for x in rs),
            "neg":sum(x[3] for x in rs),"pos":sum(x[4] for x in rs)}


def control_recipes(r):
    return [blend(BASE).tree,*[blend(w).tree for w in r.sample(list(SINGLE[1:]+GRAMMAR),BUDGET-1)]]


def history_candidates(history,actor,task,cycle,collective):
    # Only validation receipts from earlier cycles; all negatives remain available.
    individual=[]
    peers=defaultdict(dict)
    for e in history:
        if e["cycle"]>=cycle or e["task"]!=task:
            continue
        p=compile_recipe(e["selected"])
        if not p.nonlinear:
            continue
        if e["actor"]==actor:
            if e["accepted"]:
                individual.append((e["validation_gain"],p.tree))
        elif collective:
            peers[p.tree][e["actor"]]=(e["validation_gain"] if e["accepted"] else min(0,e["validation_gain"]))
    eligible=[(mean(d.values()),p) for p,d in peers.items() if len(d)>=2 and
              len({a[0] for a in d})>=2 and mean(d.values())>.005]
    return (max(individual,key=lambda q:(q[0],repr(q[1])))[1] if individual else None,
            max(eligible,key=lambda q:(q[0],repr(q[1])))[1] if eligible else None)


def propose(seed,actor,cycle,task,mode,history,external=None):
    r=rng(seed,actor,cycle,task,"proposal")
    common=control_recipes(r)
    if mode=="weighted":
        return common,None
    # Three same weighted controls in every arm, three remaining proposal slots.
    result=common[:3]
    personal,peer=history_candidates(history,actor,task,cycle,mode in ("relational","adaptive"))
    def add(tree):
        if tree is None or len(result)>=BUDGET:
            return
        try:
            p=compile_recipe(tree)
        except ValueError:
            return
        if p.tree not in result:
            result.append(p.tree)
    if mode=="adaptive":
        add(personal)
    add(peer)
    if external is not None:
        add(external)
    # A known seed, then novel symbolic structures. Adaptive arm mutates a
    # confirmed prior or seed; all arms keep identical proposal evaluation count.
    template=r.choice(TEMPLATES)
    add(template)
    for _ in range(64):
        if len(result)>=BUDGET:
            break
        add(mutate(r,personal or peer or template) if mode=="adaptive" and r.random()<.65 else random_tree(r))
    for w in common[3:]:
        add(w)
    if len(result)!=BUDGET:
        raise RuntimeError("Unmatched budget")
    return result,peer


def study(seed,actor,cycle,task,condition,mode,history,external=None):
    ds=cases(seed,actor,cycle,task,condition,"invent_train",TRAIN)
    vs=cases(seed,actor,cycle,task,condition,"invent_valid",VALID)
    ts=cases(seed,actor,cycle,task,condition,"invent_test",TEST)
    r=rng(seed,actor,cycle,task,"invent_ood")
    transfer=[ood_case(r,task) for _ in range(OOD)]
    candidates,peer=propose(seed,actor,cycle,task,mode,history,external)
    ps=[compile_recipe(c) for c in candidates]
    # Complexity penalty applies to selection, not reported scores.
    training=[measure(task,p,ds)["score"]-.0006*p.nodes for p in ps]
    winner=ps[max(range(BUDGET),key=training.__getitem__)]
    base=ps[0]
    # Strictly separate validation; neither same-regime test nor OOD influences decisions.
    validation=measure(task,winner,vs)["score"]
    gain=validation-measure(task,base,vs)["score"]
    accept=winner.tree!=base.tree and gain>.005 and training[ps.index(winner)]>training[0]
    used=winner if accept else base
    return {"actor":actor,"cycle":cycle,"task":task,"condition":condition,"mode":mode,
            "selected":winner.tree,"used":used.tree,"accepted":accept,"nonlinear":used.nonlinear,
            "validation_gain":gain,"peer_used":peer is not None and used.tree==peer,
            "external_selected":external is not None and used.tree==compile_tree(external).tree,
            "nodes":used.nodes,"candidate_nodes":sum(p.nodes for p in ps),
            "test":measure(task,used,ts),"test_base":measure(task,base,ts),
            "ood":measure(task,used,transfer),"ood_base":measure(task,base,transfer),
            "cases":TRAIN+VALID+TEST+OOD,"proposals":BUDGET}


def campaign(seed,condition,mode,*,cycles=CYCLES,start=0,history=None,external=None,on_cycle=None):
    if type(seed) is not int or seed<0 or condition not in CONDITIONS or mode not in MODES or not 0<=start<=cycles<=CYCLES:
        raise ValueError("Invalid campaign")
    if hash_obj(PRINCIPLES)!=SOURCE_DIGEST:
        raise RuntimeError("Source principles changed")
    history=list(history or [])
    for cycle in range(start,cycles):
        old=history[:]
        batch=[]
        for i,actor in enumerate(ACTORS):
            task=TASKS[(i+cycle//2)%len(TASKS)]
            batch.append(study(seed,actor,cycle,task,condition,mode,old,
                               (external or {}).get((actor,task))))
        if on_cycle:
            on_cycle(cycle,batch)
        history.extend(batch)
    return history


def summary(rows):
    def part(rs):
        if not rs:
            return {}
        result={k:mean(e[k]["score"] for e in rs) for k in ("test","test_base","ood","ood_base")}
        result.update(studies=len(rs),accepted=sum(e["accepted"] for e in rs),
                      nonlinear=sum(e["nonlinear"] for e in rs),peer_used=sum(e["peer_used"] for e in rs),
                      nodes=mean(e["nodes"] for e in rs),candidate_nodes=sum(e["candidate_nodes"] for e in rs),
                      cases=sum(e["cases"] for e in rs),proposals=sum(e["proposals"] for e in rs),
                      ood_regressions=sum(e["ood"]["score"]+1e-9<e["ood_base"]["score"] for e in rs))
        if rs[0]["task"]=="photon" and all(e["task"]=="photon" for e in rs):
            for k in ("test","test_base","ood","ood_base"):
                result[k+"_fpr"]=sum(e[k]["fp"] for e in rs)/max(1,sum(e[k]["neg"] for e in rs))
                result[k+"_tpr"]=sum(e[k]["tp"] for e in rs)/max(1,sum(e[k]["pos"] for e in rs))
        return result
    return {**part(rows),"tasks":{t:part([e for e in rows if e["task"]==t]) for t in TASKS}}


def catalog_refs(lib):
    active={r["origin"]:r for r in lib.records()}
    evidence={t:[{"id":active[o]["id"],"domain":active[o]["domain"],"origin":o}
                 for o in origins if o in active] for t,origins in SOURCES.items()}
    if any(len({x["domain"] for x in refs})<2 for refs in evidence.values()):
        raise ValueError("Insufficient interdisciplinary catalog references")
    return evidence


def install_schema(m):
    m.db.executescript(SCHEMA)
    for table in ("invention_campaign","invention_trial","invention_receipt"):
        for op in ("UPDATE","DELETE"):
            m.db.execute(f"CREATE TRIGGER IF NOT EXISTS {table}_no_{op.lower()} BEFORE {op} ON {table} BEGIN SELECT RAISE(ABORT,'immutable invention'); END")


def run_persistent(path,seed,condition,mode,cycles=CYCLES):
    with Memory(path) as m:
        lib=initialize(m)
        ev=catalog_refs(lib)
        install_schema(m)
        cfg={"version":VERSION,"policy":POLICY,"seed":seed,"condition":condition,"mode":mode,"references":ev}
        key=hash_obj(cfg)
        with m.db:
            m.db.execute("INSERT OR IGNORE INTO invention_campaign VALUES(?,?)",(key,canonical(cfg)))
        rows=[]
        for item in m.db.execute("SELECT * FROM invention_trial WHERE campaign=? ORDER BY cycle,rowid",(key,)):
            row=json.loads(item["body"])
            if item["id"]!=hash_obj([key,row]) or row["actor"]!=item["actor"] or row["cycle"]!=item["cycle"]:
                raise ValueError("Ledger integrity failure")
            rows.append(row)
        n=len(rows)//len(ACTORS)
        if len(rows)%len(ACTORS) or any({e["actor"] for e in rows if e["cycle"]==i}!=set(ACTORS) for i in range(n)):
            raise ValueError("Incomplete checkpoint")
        if cycles<n:
            raise ValueError("Cannot rewind immutable campaign")
        def save(cycle,batch):
            with m.db:
                m.db.execute("BEGIN IMMEDIATE")
                for row in batch:
                    rid=hash_obj([key,row])
                    m.db.execute("INSERT INTO invention_trial VALUES(?,?,?,?,?)",(rid,key,row["actor"],cycle,canonical(row)))
                    lib._private(row["actor"],cycle,{"kind":"invention","trial":rid,"campaign":key,
                        "references":[x["id"] for x in ev[row["task"]]],"accepted":row["accepted"]})
                    # Sharing validation feedback, including failures, never held-out results.
                    m._append(row["actor"][0],"shared",cycle,"invention_feedback",rid,
                              {k:row[k] for k in ("actor","task","selected","accepted","validation_gain")})
        result=campaign(seed,condition,mode,cycles=cycles,start=n,history=rows,on_cycle=save)
        return {"campaign":key,"cycles":cycles,"actors":len(ACTORS),"status":"experimental_only",**summary(result)}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--db",default="nexus-meta.sqlite3")
    p.add_argument("--seed",type=int,default=201219)
    p.add_argument("--mode",choices=MODES,default="adaptive")
    p.add_argument("--condition",choices=CONDITIONS,default="noise")
    p.add_argument("--cycles",type=int,choices=range(1,CYCLES+1),default=CYCLES)
    a=p.parse_args()
    print(json.dumps(run_persistent(a.db,a.seed,a.condition,a.mode,a.cycles),indent=2,ensure_ascii=False))


if __name__=="__main__":
    main()
