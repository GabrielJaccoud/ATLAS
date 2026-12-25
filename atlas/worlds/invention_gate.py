"""Independent qualification gate for computational inventions.

Nomination uses only validation fields. A fixed strong weighted competitor is
chosen on separate calibration data. Qualification never deploys a tool.
"""
from __future__ import annotations

from collections import defaultdict
from statistics import mean

from atlas.worlds.creative_synthesis import CONDITIONS, GRAMMAR, SINGLE, TASKS, create_case, rng
from atlas.worlds.invention import VERSION, measure, ood_case
from atlas.worlds.inventive_dsl import blend, compile_recipe
from atlas.worlds.mnemos import hash_obj
from atlas.worlds.mnemos_benchmark import paired_ci

GATE_VERSION="1"
CLUSTERS=8
N_PER=48
MIN_GAIN=.015
MAX_REGRESSION=.01
MAX_FPR_INCREASE=.02
MAX_TPR_LOSS=.02


def nominate(rows):
    per=defaultdict(dict)
    for row in rows:
        p=compile_recipe(row["selected"])
        if not p.nonlinear:
            continue
        # Collapse repeated observations from an actor in a seed/regime to one
        # mean, with negative validation results retained.
        key=(row["task"],p.tree)
        k=(row["actor"],row.get("cluster",0),row["condition"])
        per[key].setdefault(k,[]).append(row["validation_gain"] if row["accepted"] else min(0.,row["validation_gain"]))
    best={}
    for (task,tree),items in per.items():
        actors={a for a,_,_ in items}
        clusters={i for _,i,_ in items}
        score=mean(mean(v) for v in items.values())
        if len(actors)<3 or len({a[0] for a in actors})<2 or len(clusters)<2 or score<=.005:
            continue
        candidate={"task":task,"tree":tree,"validation_gain":score,"actors":len(actors),"clusters":len(clusters)}
        prev=best.get(task)
        if prev is None or (score,repr(tree))>(prev["validation_gain"],repr(prev["tree"])):
            best[task]=candidate
    return best


def dataset(seed,task,condition,split,n):
    r=rng(seed,task,condition,split)
    return [ood_case(r,task) if condition=="ood" else create_case(r,task,condition) for _ in range(n)]


def qualify(task,nomination,seed,*,clusters=CLUSTERS,n=N_PER):
    if task not in TASKS or clusters<2 or n<8 or nomination["task"]!=task:
        raise ValueError("Invalid qualification")
    p=compile_recipe(nomination["tree"])
    if not p.nonlinear:
        raise ValueError("Not nonlinear")
    # Prior comparator calibration is independent of qualification seeds.
    cal=[c for cond in CONDITIONS for c in dataset(seed,task,cond,"gate_calibration",32)]
    baseline=max((blend(w) for w in SINGLE+GRAMMAR),key=lambda b:measure(task,b,cal)["score"])
    conditions={}
    cluster_gains=defaultdict(list)
    for cond in (*CONDITIONS,"ood"):
        a=[]
        b=[]
        for i in range(clusters):
            rows=dataset(seed+i*1_000_003,task,cond,"gate_final",n)
            a.append(measure(task,p,rows))
            b.append(measure(task,baseline,rows))
            cluster_gains[i].append(a[-1]["score"]-b[-1]["score"])
        result={"prototype":mean(x["score"] for x in a),"weighted":mean(x["score"] for x in b)}
        result["delta"]=result["prototype"]-result["weighted"]
        if task=="photon":
            for label,group in (("prototype",a),("weighted",b)):
                result[label+"_fpr"]=sum(x["fp"] for x in group)/max(1,sum(x["neg"] for x in group))
                result[label+"_tpr"]=sum(x["tp"] for x in group)/max(1,sum(x["pos"] for x in group))
        conditions[cond]=result
    diffs=[mean(v) for v in cluster_gains.values()]
    ci=paired_ci(diffs)
    gain=mean(diffs)
    negatives=[]
    if gain<MIN_GAIN or ci[0]<=0:
        negatives.append("insufficient_gain_or_cluster_interval")
    if any(v["delta"]<-MAX_REGRESSION for v in conditions.values()):
        negatives.append("regime_regression")
    if conditions["ood"]["delta"]<MIN_GAIN:
        negatives.append("insufficient_transfer")
    if p.nodes>12:
        negatives.append("complexity")
    if task=="photon" and any(v["prototype_fpr"]-v["weighted_fpr"]>MAX_FPR_INCREASE or
                              v["weighted_tpr"]-v["prototype_tpr"]>MAX_TPR_LOSS for v in conditions.values()):
        negatives.append("optical_tradeoff")
    body={"version":VERSION,"gate_version":GATE_VERSION,"nomination":nomination,"seed":seed,
          "clusters":clusters,"cases":clusters*n*len(conditions),"prototype_nodes":p.nodes,
          "weighted_recipe":baseline.tree,"conditions":conditions,"mean_gain":gain,"ci95":ci,
          "reasons":negatives,"status":"candidate_for_human_review" if not negatives else "rejected",
          "scope":"synthetic_only_no_deployment"}
    return {"id":hash_obj(body),**body}
