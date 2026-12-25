"""Controlled symbolic benchmark for retrieval, graph composition and peer feedback.

Synthetic affine signal adapters between disciplines: no real-world physical,
medical or paranormal conclusion. Gold uses latent coordinates, not retrieved
recipes. Test tasks use novel endpoint pairs and never return feedback.
"""
from __future__ import annotations

import argparse
import json
import math
import random
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean
from time import perf_counter

from atlas.worlds.alexandria import VERSION, bounded_paths, latest_records, rank_text
from atlas.worlds.forge import ACTORS
from atlas.worlds.mnemos import hash_obj
from atlas.worlds.mnemos_benchmark import paired_ci

MODES=("A_isolated","B_lexical","C_grounded","D_graph","E_collective")
CONDITIONS=("clean","noise","drift")
NODES=("light","electrical","thermal","mechanical","biological","chemical",
       "network","spatial","material","mathematical","unknown")
WORDS={"light":"optics photon", "electrical":"electricity sensor", "thermal":"heat temperature",
       "mechanical":"motion force", "biological":"physiology cell", "chemical":"molecule reaction",
       "network":"communication signal", "spatial":"architecture geometry", "material":"material structure",
       "mathematical":"statistics model","unknown":"unmapped"}
# The numerical mapping is intentionally synthetic, not a unit conversion.
SCALE=(1.1,.7,1.9,1.35,.9,2.2,.65,1.7,1.25,.85,1.0)
OFFSET=(.1,.2,.05,.3,.4,.15,.7,.33,.23,.45,0.)
EDGES=tuple((NODES[i],NODES[(i+1)%10]) for i in range(10))+tuple(
    (NODES[i],NODES[(i+3)%10]) for i in range(0,10,2)
)+tuple((NODES[i],NODES[(i+2)%10]) for i in range(1,10,3))
CAP=6
PATH_CAP=4
DEPTH=3
TRAIN_CYCLES=4
TOTAL_CYCLES=8


def rng(*parts):
    return random.Random(int(hash_obj(parts)[:16],16))


def coord(node,cycle,condition):
    i=NODES.index(node)
    scale=SCALE[i]
    offset=OFFSET[i]
    if condition=="drift" and cycle>=TRAIN_CYCLES and i in (2,5,8):
        scale*=1.22
        offset+=.13
    return scale,offset


def recipe(src,dst,cycle,condition):
    a,b=coord(src,cycle,condition)
    c,d=coord(dst,cycle,condition)
    return c/a,d-c*b/a


def record(src,dst,origin,revision,quality,coeff,noise_word=""):
    body={"origin":origin,"revision":revision,"src":src,"dst":dst,"quality":quality,"coeff":list(coeff),
          "title":f"{WORDS[src]} {WORDS[dst]} {src} {dst} {noise_word}","summary":"synthetic adapter"}
    return {"id":hash_obj(body),**body}


def catalogue(seed,cycle,condition):
    rows=[]
    for src,dst in EDGES:
        key=src+":"+dst
        a,b=recipe(src,dst,0,condition)
        # Correct base plus second independent observation; drift updates do
        # not cover every edge and some independently published records lag.
        rows.append(record(src,dst,"lab1:"+key,1,2,(a,b)))
        rows.append(record(src,dst,"lab2:"+key,1,2,(a,b)))
        if condition=="drift" and cycle>=TRAIN_CYCLES:
            if rng(seed,key,"update").random()<.75:
                rows.append(record(src,dst,"lab1:"+key,2,2,recipe(src,dst,cycle,condition)))
                if rng(seed,key,"update2").random()<.6:
                    rows.append(record(src,dst,"lab2:"+key,2,2,recipe(src,dst,cycle,condition)))
        if condition!="clean":
            # Search bait and misinformation, including occasional ambiguous
            # high-confidence sources. Same-origin conflict gets quarantined.
            rr=rng(seed,key,"decoy")
            quality=2 if rr.random()<.18 else 0
            bad=record(src,dst,"decoy:"+key,1,quality,(a*(1.25+rr.random()*.4),b+.2),
                       WORDS[NODES[(NODES.index(src)+4)%10]])
            rows.extend([bad,bad])
            if rr.random()<.25:
                rows.append(record(src,dst,"decoy:"+key,1,quality,(a*.6,b-.3)))
    return rows


NOVEL=tuple((s,t) for s in NODES[:-1] for t in NODES[:-1] if s!=t and (s,t) not in EDGES
            and bounded_paths(EDGES,s,t,max_depth=DEPTH,max_paths=1)[0])


def task(seed,cycle,actor,condition):
    r=rng(seed,cycle,actor,condition,"task")
    train=cycle<TRAIN_CYCLES
    src,dst=r.choice(EDGES if train else NOVEL)
    unsupported=not train and r.random()<.10
    if unsupported:
        dst="unknown"
    latent=r.uniform(.15,1.5)
    a,b=coord(src,cycle,condition)
    c,d=coord(dst,cycle,condition)
    # Gold is not returned to any retrieval or planning component.
    gold=None if unsupported else latent*c+d
    query=f"{WORDS[src]} {WORDS[dst]}"
    if condition!="clean":
        query+=" "+WORDS[r.choice(NODES[:-1])]
    return {"src":src,"dst":dst,"value":latent*a+b,"question":query},gold,train


def rating(r,local,peer):
    def score(stat):
        n,s=stat.get(r["id"],(0,0))
        return (s+.5)/(n+1)
    return 2*r["quality"]+.35*min(2,r["revision"])+score(local)+.55*score(peer)


def shortlist(mode,rows,t,local,peer,actor):
    # A: limited pre-existing personal recipes, no library access.
    idx=ACTORS.index(actor)
    if mode=="A_isolated":
        personal={EDGES[(idx+j*7)%len(EDGES)] for j in range(4)}
        selected=[r for r in rows if (r["src"],r["dst"]) in personal and r["origin"].startswith("lab1:") and r["revision"]==1]
        return selected[:CAP],0,0
    eligible=rows
    if mode!="B_lexical":
        active,_=latest_records(rows)
        eligible=[r for r in active if r["quality"]>=2]
    if mode in ("B_lexical","C_grounded"):
        ranked=rank_text(eligible,t["question"],fields=lambda r:(r["title"],r["summary"]))
        if mode=="B_lexical":
            # Naive retrieval, not counting repeated identical ID twice.
            ranked=list({r["id"]:r for r in ranked}.values())
        return ranked[:CAP],len(eligible),0
    # Graph path uses only endpoints and quality/revision metadata, not coefficients.
    by_edge=defaultdict(list)
    for r in eligible:
        by_edge[(r["src"],r["dst"])].append(r)
    paths,visits=bounded_paths(by_edge,t["src"],t["dst"],max_depth=DEPTH,max_paths=PATH_CAP)
    options=[]
    for path in paths:
        edge_pairs=list(zip(path,path[1:],strict=False))
        # Rank each possible composition by its weakest provenance rating.
        chosen=[max(by_edge[e],key=lambda r:(rating(r,local,peer),r["id"])) for e in edge_pairs]
        score=mean(rating(r,local,peer) for r in chosen)-.22*len(chosen)
        options.append((score,chosen))
    options.sort(key=lambda x:-x[0])
    selected=[]
    for _,rs in options:
        for r in rs:
            if r not in selected and len(selected)<CAP:
                selected.append(r)
    return selected,len(eligible),visits


def plan(t,records,local,peer):
    by_edge=defaultdict(list)
    for r in records:
        by_edge[(r["src"],r["dst"])].append(r)
    paths,visits=bounded_paths(by_edge,t["src"],t["dst"],max_depth=DEPTH,max_paths=PATH_CAP)
    candidates=[]
    for path in paths:
        chosen=[max(by_edge[e],key=lambda r:(rating(r,local,peer),r["id"])) for e in zip(path,path[1:],strict=False)]
        score=mean(rating(r,local,peer) for r in chosen)-.22*len(chosen)
        candidates.append((score,chosen))
    if not candidates:
        return None,[],len(candidates),visits
    _,rs=max(candidates,key=lambda v:v[0])
    value=t["value"]
    for r in rs:
        a,b=r["coeff"]
        if not all(math.isfinite(x) for x in (a,b)) or abs(a)>20 or abs(b)>20:
            raise ValueError("Invalid bounded synthetic operation")
        value=a*value+b
    return value,[r["id"] for r in rs],len(candidates),visits


def peer_stats(local,actor):
    """Only prior-cycle, other-identity outcomes; distinct actors, both families."""
    grouped=defaultdict(list)
    for other,history in local.items():
        if other!=actor:
            for rid,(n,s) in history.items():
                grouped[rid].append((other,n,s))
    out={}
    for rid,rs in grouped.items():
        if len(rs)>=2 and len({a[0] for a,_,_ in rs})>=2:
            # Actor-balanced, capped as two pseudo-observations.
            out[rid]=(2,2*mean(s/n for _,n,s in rs))
    return out


def evaluate(seed,condition,mode):
    local={a:{} for a in ACTORS}
    train_counts=Counter()
    counts=Counter()
    audit=Counter()
    error=[]
    start=perf_counter()
    for cycle in range(TOTAL_CYCLES):
        rows=catalogue(seed,cycle,condition)
        frozen={a:dict(v) for a,v in local.items()}
        for actor in ACTORS:
            t,gold,train=task(seed,cycle,actor,condition)
            other=peer_stats(frozen,actor) if mode=="E_collective" else {}
            selected,scans,graph_visits=shortlist(mode,rows,t,frozen[actor],other,actor)
            value,ids,nplans,plan_visits=plan(t,selected,frozen[actor],other)
            if len(selected)>CAP or nplans>PATH_CAP or len(ids)>DEPTH:
                raise RuntimeError("Experiment budget exceeded")
            # All policies can use their own training feedback, but never test labels.
            correct=(value is None) if gold is None else value is not None and abs(value-gold)<=.015*max(1.,abs(gold))
            c=train_counts if train else counts
            c.update({"tasks":1,"correct":int(correct),"unsupported":int(gold is None),
                      "answerable":int(gold is not None),"answered":int(value is not None),
                      "wrong_answers":int(value is not None and not correct),
                      "correct_answerable":int(correct and gold is not None),
                      "correct_abstentions":int(correct and gold is None),
                      "missed_answerable":int(value is None and gold is not None)})
            if not train and gold is not None and value is not None:
                error.append(abs(value-gold)/max(1.,abs(gold)))
            audit.update({"card_reads":len(selected),"metadata_scans":scans,"route_visits":graph_visits+plan_visits,
                          "plans":nplans,"operations":len(ids),"peer_supported_steps":sum(i in other for i in ids)})
            if train:
                for rid in ids:
                    n,s=local[actor].get(rid,(0,0))
                    local[actor][rid]=(n+1,s+int(correct))
    return {"test":dict(counts),"train":dict(train_counts),"audit":dict(audit),"seconds":perf_counter()-start,
            "relative_error_answered":sum(error),"error_samples":len(error)}


def group_metrics(rows):
    test=Counter()
    train=Counter()
    audit=Counter()
    for r in rows:
        test.update(r["test"])
        train.update(r["train"])
        audit.update(r["audit"])
    return {"test":dict(test),"train":dict(train),"audit":dict(audit),
            "accuracy":test["correct"]/test["tasks"],"answerable_success":test["correct_answerable"]/max(1,test["answerable"]),
            "coverage":test["answered"]/test["tasks"],"wrong_answer_rate":test["wrong_answers"]/max(1,test["answered"]),
            "unsupported_abstention":test["correct_abstentions"]/max(1,test["unsupported"]),
            "mean_relative_error_answered":sum(r["relative_error_answered"] for r in rows)/max(1,sum(r["error_samples"] for r in rows)),
            "seconds":sum(r["seconds"] for r in rows)}


def run(seed=182501,clusters=6):
    if not 2<=clusters<=30:
        raise ValueError("Invalid cluster budget")
    sessions=defaultdict(list)
    for i in range(clusters):
        s=seed+i*10_000_019
        for condition in CONDITIONS:
            budgets=set()
            for mode in MODES:
                row=evaluate(s,condition,mode)
                row.update(cluster=i,condition=condition)
                sessions[mode].append(row)
                budgets.add((row["train"]["tasks"],row["test"]["tasks"],row["test"]["unsupported"]))
            if len(budgets)!=1:
                raise RuntimeError("Unpaired task budget")
        print("completed cluster",i+1,flush=True)
    groups={m:group_metrics(rs) for m,rs in sessions.items()}
    comparisons={}
    for a,b in zip(MODES,MODES[1:],strict=False):
        delta=[group_metrics([r for r in sessions[b] if r["cluster"]==i])["accuracy"]-
               group_metrics([r for r in sessions[a] if r["cluster"]==i])["accuracy"] for i in range(clusters)]
        comparisons[a+"->"+b]={"accuracy_delta":mean(delta),"cluster_ci95":paired_ci(delta),"clusters":delta}
    return {"version":VERSION,"synthetic":True,"seed":seed,"clusters":clusters,"cycles":TOTAL_CYCLES,
            "training_cycles":TRAIN_CYCLES,"identities":len(ACTORS),"max_cards":CAP,"max_plans":PATH_CAP,"max_operations":DEPTH,
            "novel_endpoint_pairs":len(NOVEL),"groups":groups,"comparisons":comparisons,
            "conditions":{c:{m:group_metrics([r for r in rs if r["condition"]==c]) for m,rs in sessions.items()} for c in CONDITIONS},
            "sessions":dict(sessions)}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed",type=int,default=182501)
    p.add_argument("--clusters",type=int,default=6)
    p.add_argument("--output",required=True)
    a=p.parse_args()
    result=run(a.seed,a.clusters)
    Path(a.output).write_text(json.dumps(result,indent=2,allow_nan=False)+"\n",encoding="utf-8")
    for mode,data in result["groups"].items():
        print(mode,data["accuracy"],data["answerable_success"],data["wrong_answer_rate"],flush=True)


if __name__=="__main__":
    main()
