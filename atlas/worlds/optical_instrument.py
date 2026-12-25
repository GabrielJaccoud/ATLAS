"""NEXUS v0.22: calibrated two-channel optical instrument, experimental only.

Classical count data; no assertion that biological systems transmit information
through this channel. Supports labeled, disjoint instrument datasets supplied
by the user. No hardware control, clinical claims or network access.
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from statistics import mean, median

from atlas.worlds.creative_synthesis import poisson, rng
from atlas.worlds.mnemos import hash_obj

VERSION="0.22.0"
REGIMES=("quiet","drift","spikes","weak")
METHODS=("matched","reference","robust","adaptive")
PAIRS=8
MAX_RECORD=50_000
TARGET_FPR=.05


def validate(row):
    if not isinstance(row,dict) or not isinstance(row.get("id"),str) or not 1<=len(row["id"])<=128:
        raise ValueError("Invalid instrument record id")
    if type(row.get("truth")) is not int or row["truth"] not in (0,1):
        raise ValueError("Known binary reference label required")
    pairs=row.get("pairs")
    if not isinstance(pairs,list) or len(pairs)!=PAIRS or any(
        not isinstance(p,list) or len(p)!=4 or any(type(v) is not int or not 0<=v<=1_000_000 for v in p) for p in pairs
    ):
        raise ValueError("Eight pairs of four nonnegative photon counts required")
    return row


def simulate(seed,regime,split,n_per_class):
    if regime not in REGIMES or not 1<=n_per_class<=2000:
        raise ValueError("Invalid instrument simulation")
    r=rng(seed,regime,split)
    out=[]
    for label in (0,1):
        for j in range(n_per_class):
            dark=r.uniform(2,6)
            strength=r.uniform(2.3,4.4) if regime!="weak" else r.uniform(.9,2.1)
            gain=r.uniform(.75,1.25)
            pairs=[]
            phase_bias=r.gauss(0,2.1 if regime in ("drift","weak") else .5)
            for k in range(PAIRS):
                base=dark+r.uniform(0,2)+k*.16
                off=max(.2,base+r.gauss(0,.2))
                on=max(.2,base+phase_bias+r.gauss(0,.35))
                s1=poisson(r,on+label*strength)
                s0=poisson(r,off)
                r1=poisson(r,on*gain)
                r0=poisson(r,off*gain)
                if regime=="spikes" and r.random()<.085:
                    if r.random()<.5:
                        s1+=r.randrange(8,25)
                    else:
                        r1+=r.randrange(8,25)
                pairs.append([s1,s0,r1,r0])
            out.append({"id":hash_obj([seed,regime,split,label,j]),"truth":label,"pairs":pairs})
    return out


def differences(row):
    return [(a-b,c-d) for a,b,c,d in row["pairs"]]


def trimmed(xs):
    return mean(sorted(xs)[1:-1])


def fit_alpha(rows):
    # Fit common-mode coupling ONLY from known zero-signal examples.
    pairs=[(trimmed([a for a,b in differences(r)]),trimmed([b for a,b in differences(r)]))
           for r in rows if r["truth"]==0]
    if len(pairs)<20:
        raise ValueError("Too few dark/reference controls")
    a=mean(x for x,y in pairs)
    b=mean(y for x,y in pairs)
    cov=mean((x-a)*(y-b) for x,y in pairs)
    var=mean((y-b)**2 for x,y in pairs)
    return min(1.5,max(0.,cov/max(.01,var)))


def score(method,row,alpha):
    pairs=differences(row)
    if method=="matched":
        return mean(a for a,b in pairs)
    if method=="reference":
        return mean(a-b for a,b in pairs)
    if method=="robust":
        return median(a-b for a,b in pairs)
    if method=="adaptive":
        return trimmed([a for a,b in pairs])-alpha*trimmed([b for a,b in pairs])
    raise ValueError("Unknown detector")


def calibrate(method,rows,alpha):
    negatives=sorted(score(method,r,alpha) for r in rows if r["truth"]==0)
    if len(negatives)<40:
        raise ValueError("Too few independent calibration controls")
    # Strict greater-than; tied thresholds are conservative.
    return negatives[min(len(negatives)-1,math.ceil((1-TARGET_FPR)*len(negatives))-1)]


def evaluate(method,threshold,rows,alpha):
    tests=[(r["truth"],score(method,r,alpha)>threshold) for r in rows]
    neg=sum(y==0 for y,p in tests)
    pos=len(tests)-neg
    if not neg or not pos:
        raise ValueError("Both positive and negative controls required")
    fp=sum(y==0 and p for y,p in tests)
    tp=sum(y==1 and p for y,p in tests)
    return {"n":len(tests),"neg":neg,"pos":pos,"fp":fp,"tp":tp,"fpr":fp/neg,"tpr":tp/pos,
            "balanced_accuracy":.5*(1-fp/neg+tp/pos)}


def compare(fit,calibration,evaluation):
    groups=[fit,calibration,evaluation]
    if any(not 1<=len(g)<=MAX_RECORD for g in groups):
        raise ValueError("Invalid record count")
    ids=set()
    seen=set()
    for g in groups:
        for row in g:
            validate(row)
            if row["id"] in ids:
                raise ValueError("Repeated record across partitions")
            ids.add(row["id"])
            key=hash_obj(row["pairs"])
            if key in seen:
                raise ValueError("Repeated measurements across partitions")
            seen.add(key)
    alpha=fit_alpha(fit)
    return {"alpha":alpha,"target_fpr":TARGET_FPR,
            "methods":{m:{"threshold":(th:=calibrate(m,calibration,alpha)),
                          "calibration":evaluate(m,th,calibration,alpha),
                          "heldout":evaluate(m,th,evaluation,alpha)} for m in METHODS}}


def run(seed):
    fit=[r for regime in REGIMES for r in simulate(seed,regime,"fit",96)]
    cal=[r for regime in REGIMES for r in simulate(seed,regime,"cal",128)]
    tests=[r for regime in REGIMES for r in simulate(seed+109_003,regime,"unseen",256)]
    report=compare(fit,cal,tests)
    by_regime={}
    for i,regime in enumerate(REGIMES):
        part=tests[i*512:(i+1)*512]
        by_regime[regime]={m:evaluate(m,v["threshold"],part,report["alpha"]) for m,v in report["methods"].items()}
    return {"version":VERSION,"synthetic":True,"seed":seed,"fit_records":len(fit),"calibration_records":len(cal),
            "heldout_records":len(tests),"regimes":by_regime,**report,
            "status":"virtual_instrument_no_biological_or_physical_claim"}


def load(path):
    if path.stat().st_size>25_000_000:
        raise ValueError("Input file too large")
    rows=[]
    with path.open(encoding="utf-8") as f:
        for line in f:
            if line.strip():
                rows.append(validate(json.loads(line)))
                if len(rows)>MAX_RECORD:
                    raise ValueError("Too many instrument records")
    return rows


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed",type=int,default=220603)
    p.add_argument("--output",type=Path,required=True)
    p.add_argument("--fit",type=Path)
    p.add_argument("--calibration",type=Path)
    p.add_argument("--evaluation",type=Path)
    a=p.parse_args()
    if any((a.fit,a.calibration,a.evaluation)):
        if not all((a.fit,a.calibration,a.evaluation)):
            p.error("All three independent files are required")
        report={"version":VERSION,"synthetic":False,"status":"user_supplied_data_not_independently_verified",
                **compare(load(a.fit),load(a.calibration),load(a.evaluation))}
    else:
        report=run(a.seed)
    a.output.write_text(json.dumps(report,indent=2,allow_nan=False)+"\n",encoding="utf-8")
    print(json.dumps({m:v["heldout"] for m,v in report["methods"].items()},indent=2))


if __name__=="__main__":
    main()
