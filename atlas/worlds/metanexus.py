"""NEXUS v0.17 META: calibrated self-assessment and learning-method exchange.

All experiments use the same synthetic HABITAT population and resource budget.
No access to evaluation truth by learners, no arbitrary tools or external calls.
"""
from __future__ import annotations

import argparse
import json
import math
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean, stdev

from atlas.worlds.evidence_gate import independent_origins
from atlas.worlds.habitat import (
    ACTORS, DOMAINS, FINAL, GRAMMAR, MAX_CYCLES, POLICY, REGIMES, SCENARIOS, TARGET,
    Habitat, fit, measurements, mse, rng_for, truth, clip,
)
from atlas.worlds.mnemos import Memory, canonical, hash_obj
from atlas.worlds.research_portal import queue

VERSION="0.17.0"
MODES=("diagnostic","local","collective")
ACTIONS=("refine","explore","memory","peer")
STATES=("stable","verify","learn")
NOISE=.025
DIAG,TRAIN,SELECT,CONFIRM=8,8,8,12
CONFIG={"version":VERSION,"counts":[DIAG,TRAIN,SELECT,CONFIRM],"margin":.0005,
        "low":.2,"high":.8,"stale":5,"min_actors":4,"window":8,"prior_cap":2.,
        "exploration":.18,"minimum_gain":.08,"target":TARGET,"stable_guard":True}
CONFIG_HASH=hash_obj(CONFIG)
SCHEMA="""
CREATE TABLE IF NOT EXISTS meta_state(cycle INTEGER PRIMARY KEY,payload TEXT NOT NULL,digest TEXT NOT NULL);
CREATE TRIGGER IF NOT EXISTS meta_no_update BEFORE UPDATE ON meta_state
BEGIN SELECT RAISE(ABORT,'immutable META checkpoint'); END;
CREATE TRIGGER IF NOT EXISTS meta_no_delete BEFORE DELETE ON meta_state
BEGIN SELECT RAISE(ABORT,'immutable META checkpoint'); END;
"""


def probe_rows(seed,actor,domain,cycle,scenario,split,n):
    if split not in ("diagnose","meta_confirm"):
        raise ValueError("Unknown probe split")
    rng=rng_for(seed,actor,domain,cycle,split)
    result=[]
    for _ in range(n):
        x=rng.uniform(.02,.98)
        y=rng.uniform(.72,1.92)
        result.append((x,y,clip(truth(domain,x,y,cycle,scenario)+rng.gauss(0,NOISE))))
    return result


def assess(tool, rows):
    errors=[(tool.predict(x,y)-v)**2 for x,y,v in rows]
    # Noise variance subtraction is approximate because measurements are clipped.
    return {"error":max(0.,mean(errors)-NOISE**2),
            "se":max(.0007,stdev(errors)/math.sqrt(len(errors))),"n":len(errors)}


def probability(evidence, age):
    """Heuristic probability: uncertainty grows with age, not mean error."""
    if evidence is None:
        return .5
    scale=math.sqrt(evidence["se"]**2+(.0015*math.sqrt(max(0,age)))**2+.0008**2)
    z=(evidence["error"]-TARGET)/scale
    return min(.99,max(.01,.5*(1+math.erf(z/math.sqrt(2)))))


def state_of(p, age, known):
    if not known:
        return "verify"
    if p>=CONFIG["high"]:
        return "learn"
    if p<=CONFIG["low"] and age<CONFIG["stale"]:
        return "stable"
    return "verify"


def bin_key(p):
    return str(min(4,int(p*5)))


def calibrated(p,bins):
    n,hits=bins.get(bin_key(p),[0,0])
    # Bounded use of independent, past diagnostic outcomes only.
    return (4*p+hits)/(4+n)


def summarize_gaps(rows):
    if not rows:
        raise ValueError("Empty evaluation")
    tp=sum(state=="learn" and label for _,state,label in rows)
    fp=sum(state=="learn" and not label for _,state,label in rows)
    positives=sum(label for _,_,label in rows)
    triage_tp=sum(state!="stable" and label for _,state,label in rows)
    triage_fp=sum(state!="stable" and not label for _,state,label in rows)
    stable=sum(state=="stable" for _,state,_ in rows)
    return {"gap_precision":tp/max(1,tp+fp),"gap_recall":tp/max(1,positives),
            "triage_precision":triage_tp/max(1,triage_tp+triage_fp),
            "triage_recall":triage_tp/max(1,positives),
            "gap_brier":mean((p-float(y))**2 for p,_,y in rows),
            "gap_base_rate":positives/len(rows),"alerts":tp+fp,"false_alerts":fp,
            "true_alerts":tp,"actual_gaps":positives,"triage_true":triage_tp,"triage_false":triage_fp,
            "verification":sum(state=="verify" for _,state,_ in rows)/len(rows),
            "stable":stable/len(rows),
            "false_reassurance":(positives-triage_tp)/max(1,positives),
            "reassurance_error":(positives-triage_tp)/max(1,stable)}


def receipt_origin(r):
    return hash_obj([VERSION,r["session"],r["actor"],r["domain"],r["cycle"]])


def check_receipt(r):
    if r["actor"] not in ACTORS or r["domain"] not in DOMAINS or r["state"] not in STATES or r["action"] not in ACTIONS:
        raise ValueError("Invalid method receipt")
    if type(r["cycle"]) is not int or r["cycle"]<0 or type(r["accepted"]) is not bool:
        raise ValueError("Invalid receipt cycle or status")
    if type(r["reward"]) not in (int,float) or not (0<=r["reward"]<=1 and (r["accepted"] or r["reward"]==0)):
        raise ValueError("Invalid receipt reward")
    if r["origin"]!=receipt_origin(r):
        raise ValueError("Invalid receipt origin")
    return r


def method_evidence(receipts,session,cycle,recipient=None):
    """Independent distinct origin and actor-level aggregation; prior-cycle only.

    Receipts of rejected research count as zero. Conflicting origin is excluded.
    Distinct agents have distinct synthetic inputs, not distinct physical studies.
    """
    records=[check_receipt(r) for r in receipts if r["session"]==session and
             max(0,cycle-CONFIG["window"])<=r["cycle"]<cycle]
    clean, conflicts=independent_origins(records,origin=lambda r:r["origin"],content=canonical)
    grouped=defaultdict(lambda:defaultdict(list))
    for r in clean:
        if recipient is not None and r["actor"]==recipient:
            continue
        grouped[(r["state"],r["action"])][r["actor"]].append(r)
    result={}
    for (state,action),actor_rows in grouped.items():
        values=[mean(r["reward"] for r in rs) for rs in actor_rows.values()]
        families={a[0] for a in actor_rows}
        successes={a[0] for a,rs in actor_rows.items() if any(r["accepted"] and r["reward"]>0 for r in rs)}
        if len(values)<CONFIG["min_actors"] or len(families)<2 or len(successes)<2:
            continue
        avg=mean(values)
        if avg<CONFIG["minimum_gain"]:
            continue
        sources=sorted(r["origin"] for rs in actor_rows.values() for r in rs)
        result[state+"|"+action]={"state":state,"action":action,"actors":sorted(actor_rows),
            "mean_reward":avg,"attempts":len(sources),"successes":sum(r["accepted"] for rs in actor_rows.values() for r in rs),
            "sources_digest":hash_obj(sources),"sources":sources,
            "status":"validated_synthetic_method_candidate"}
    return result,conflicts


class MetaHabitat(Habitat):
    def __init__(self, mode="collective"):
        if mode not in MODES:
            raise ValueError("Unknown META mode")
        super().__init__("cooperative")
        self.meta_mode=mode
        self.assessments={a:{} for a in ACTORS}
        self.calibration={a:{} for a in ACTORS}
        self.strategies={a:{} for a in ACTORS}
        self.method_receipts=[]
        self.method_trials=[]
        self.method_registry={}
        self.meta_audit=Counter()
        self.ancestor=None

    def forecast(self,actor,domain):
        ev=self.assessments[actor].get(domain)
        age=self.cycle-ev["cycle"] if ev else self.cycle+1
        raw=probability(ev,age)
        p=calibrated(raw,self.calibration[actor])
        state=state_of(p,age,ev is not None)
        # Cheap conservative safeguard: abstain when the legacy risk heuristic disagrees.
        if state=="stable" and self.risk_bound(actor,domain)>TARGET:
            state="verify"
        return p,state,raw

    def gap(self,actor,domain):
        p,state,_=self.forecast(actor,domain)
        ev=self.assessments[actor].get(domain)
        if ev is None:
            return 2.
        age=self.cycle-ev["cycle"]
        return p+.05*min(8,age)+.10*(state=="verify")

    def choose_domain(self,actor,cycle):
        home=DOMAINS[ACTORS.index(actor)%len(DOMAINS)]
        # Unassessed skills always get protected attention before refinements.
        if self.grants[actor]%4==1:
            return min(DOMAINS,key=lambda d:(self.skills[actor].get(d,{}).get("visits",0),-self.gap(actor,d),d))
        return max(DOMAINS,key=lambda d:(self.gap(actor,d)+.06*(d==home),d))

    def _method(self,actor,domain,cycle,seed,state,public):
        offered=[(a,tuple(m["basis"])) for a,ms in public.items()
                 if a[0]!=actor[0] for d,m in ms.items() if d==domain and m["basis"]]
        allowed=ACTIONS if offered else ACTIONS[:-1]
        stats=self.strategies[actor]
        n_total=sum(stats.get(state+"|"+a,[0,0.])[0] for a in allowed)
        if self.meta_mode=="diagnostic":
            method=allowed[(ACTORS.index(actor)+cycle)%len(allowed)]
            return method,method,None,offered
        # Protected exploration uses only local trial history.
        if self.grants[actor]%4==1:
            method=min(allowed,key=lambda a:(stats.get(state+"|"+a,[0,0.])[0],a))
            return method,method,None,offered

        def score(action,peer=None):
            n,total=stats.get(state+"|"+action,[0,0.])
            strength=CONFIG["prior_cap"] if peer else 0.
            value=(total+strength*(peer["mean_reward"] if peer else 0.))/(n+strength+1)
            return value+CONFIG["exploration"]*math.sqrt(math.log(2+n_total)/(1+n))

        local=max(allowed,key=lambda a:(score(a),a))
        if self.meta_mode!="collective":
            return local,local,None,offered
        evidence,_=method_evidence(self.method_receipts,self.session_id,cycle,actor)
        chosen=max(allowed,key=lambda a:(score(a,evidence.get(state+"|"+a)),a))
        return chosen,local,evidence.get(state+"|"+chosen),offered

    @property
    def session_id(self):
        return hash_obj([VERSION,self.context])

    def designs(self,actor,domain,cycle,seed,method,offered):
        rng=rng_for(seed,actor,domain,cycle,"meta_design",method)
        old=self.model(actor,domain).basis
        result=[]
        def add(b):
            if b in GRAMMAR and b not in result and len(result)<4:
                result.append(b)
        if method=="peer" and offered:
            # Only structure is shared; coefficients/data stay local.
            ranked=offered[:]
            rng.shuffle(ranked)
            for _,b in ranked[:3]:
                add(b)
            add(old)
        elif method=="refine":
            add(old)
            near=[b for b in GRAMMAR if set(b)&set(old) and b not in result]
            rng.shuffle(near)
            for b in near[:2]:
                add(b)
        elif method=="memory":
            add(old)
            meta=self.meta[actor]
            ranked=sorted(GRAMMAR,key=lambda b:(-(meta.get("|".join(b),[0,0.])[1]/
                (1+meta.get("|".join(b),[0,0.])[0])),hash_obj([seed,actor,cycle,b])))
            for b in ranked[:3]:
                add(b)
        elif method=="explore":
            add(old)
            unknown=[b for b in GRAMMAR if "|".join(b) not in self.meta[actor]]
            rng.shuffle(unknown)
            for b in unknown[:3]:
                add(b)
        rest=[b for b in GRAMMAR if b not in result]
        result+=rng.sample(rest,4-len(result))
        return result

    def learn(self,seed,actor,domain,cycle,scenario,public):
        p,forecast,raw=self.forecast(actor,domain)
        prior=self.model(actor,domain)
        diagnosis=assess(prior,probe_rows(seed,actor,domain,cycle,scenario,"diagnose",DIAG))
        observed=diagnosis["error"]>TARGET
        key=bin_key(raw)
        n,hits=self.calibration[actor].get(key,[0,0])
        self.calibration[actor][key]=[n+1,hits+int(observed)]
        state=state_of(probability(diagnosis,0),0,True)
        method,local,peer,offered=self._method(actor,domain,cycle,seed,state,public)
        train=measurements(seed,actor,domain,cycle,scenario,"train",TRAIN)
        select=measurements(seed,actor,domain,cycle,scenario,"select",SELECT)
        confirm=probe_rows(seed,actor,domain,cycle,scenario,"meta_confirm",CONFIRM)
        designs=self.designs(actor,domain,cycle,seed,method,offered)
        candidates=[fit(b,train) for b in designs]
        winner=min(candidates,key=lambda t:mse(t,select))
        before=mse(prior,confirm)
        candidate_error=mse(winner,confirm)
        accepted=mse(winner,select)+CONFIG["margin"]<mse(prior,select) and candidate_error+CONFIG["margin"]<before
        if accepted:
            self.models[actor][domain]={"basis":winner.basis,"coefficients":winner.coefficients}
        current=winner if accepted else prior
        value=assess(current,confirm)
        reward=min(1.,max(0.,(before-candidate_error)/max(TARGET,before))) if accepted else 0.
        visits=self.skills[actor].get(domain,{}).get("visits",0)+1
        self.skills[actor][domain]={"visits":visits,"error":mse(current,confirm),"cycle":cycle}
        self.assessments[actor][domain]={**value,"cycle":cycle}
        mkey="|".join(winner.basis)
        count,gain=self.meta[actor].get(mkey,[0,0.])
        self.meta[actor][mkey]=[count+1,gain+reward]
        skey=state+"|"+method
        count,gain=self.strategies[actor].get(skey,[0,0.])
        self.strategies[actor][skey]=[count+1,gain+reward]
        self.drive[actor]=clip(.8*self.drive[actor]+.2*(.3+.2*(visits==1)+.25*accepted+.1*(method=="peer")+.15*(1-self.load[actor])))
        r={"session":self.session_id,"actor":actor,"domain":domain,"cycle":cycle,"state":state,
           "action":method,"reward":reward,"accepted":accepted}
        r["origin"]=receipt_origin(r)
        self.method_receipts.append(r)
        event={**r,"forecast_probability":p,"forecast":forecast,"diagnostic_error":diagnosis["error"],
               "diagnostic_gap":observed,"prior_risk":raw,"before":before,"after":mse(current,confirm),
               "tool":list(winner.basis),"local_choice":local,"peer_evidence":peer["sources_digest"] if peer else None}
        self.method_trials.append(event)
        self.audit.update({"attempted_labels":DIAG+TRAIN+SELECT+CONFIRM,"candidate_tools":len(candidates)})
        self.audit["promotions" if accepted else "retained"]+=1
        self.audit["gap_studies"]+=before>TARGET
        self.audit["gap_closed"]+=before>TARGET and event["after"]<=TARGET
        self.meta_audit["diagnostics"]+=1
        self.meta_audit["method_"+method]+=1
        self.meta_audit["peer_prior_available"]+=peer is not None
        self.meta_audit["peer_changed_choice"]+=method!=local
        self.meta_audit["peer_changed_and_validated"]+=method!=local and accepted
        self.meta_audit["validated_peer_structure"]+=accepted and any(winner.basis==b for _,b in offered)
        self.meta_audit["diagnostic_gap"]+=observed
        self.meta_audit["independent_promotions"]+=accepted
        return event

    def step(self,seed,regime,scenario):
        if hash_obj(CONFIG)!=CONFIG_HASH or DIAG+TRAIN+SELECT+CONFIRM!=POLICY.observations:
            raise RuntimeError("META policy or budget changed")
        result=super().step(seed,regime,scenario)
        if self.meta_mode=="collective":
            evidence,conflicts=method_evidence(self.method_receipts,self.session_id,self.cycle+1)
            self.method_registry=evidence
            # Current eligible window; historical receipts remain immutable.
            self.meta_audit["quarantined_origins"]=len(conflicts)
        return result

    def evaluate(self,seed,scenario):
        losses=[]
        rows=[]
        unseen=0
        for actor in ACTORS:
            for domain in DOMAINS:
                error=mse(self.model(actor,domain),measurements(seed,actor,domain,self.cycle,scenario,"final",FINAL,noise=0.))
                p,state,_=self.forecast(actor,domain)
                rows.append((p,state,error>TARGET))
                losses.append(error)
                unseen+=domain not in self.assessments[actor]
        return {"mse":mean(losses),"n":len(losses)*FINAL,"unseen_pairs":unseen,**summarize_gaps(rows)}

    def snapshot(self):
        return {"version":VERSION,"policy":CONFIG_HASH,"mode":self.meta_mode,"habitat":super().snapshot(),
                "assessments":self.assessments,"calibration":self.calibration,"strategies":self.strategies,
                "receipts":self.method_receipts,"trials":self.method_trials,"registry":self.method_registry,
                "meta_audit":dict(self.meta_audit),"ancestor":self.ancestor}

    @classmethod
    def restore(cls,raw):
        if raw["version"]!=VERSION or raw["policy"]!=CONFIG_HASH:
            raise ValueError("Incompatible META checkpoint")
        h=cls(raw["mode"])
        h.__dict__.update(Habitat.restore(raw["habitat"]).__dict__)
        h.assessments=raw["assessments"]
        h.calibration=raw["calibration"]
        h.strategies=raw["strategies"]
        h.method_receipts=[check_receipt(r) for r in raw["receipts"]]
        h.method_trials=raw["trials"]
        h.method_registry=raw["registry"]
        h.meta_audit=Counter(raw["meta_audit"])
        h.ancestor=raw["ancestor"]
        return h

    def report(self):
        return {"version":VERSION,"mode":self.meta_mode,"cycle":self.cycle,"ancestor":self.ancestor,
                "identities":len(ACTORS),"audit":dict(self.audit),"meta_audit":dict(self.meta_audit),
                "method_candidates":len(self.method_registry),
                "individuals":{a:{"name":self.identities[a]["name"],"skills":{d:{"probability":self.forecast(a,d)[0],"state":self.forecast(a,d)[1]} for d in DOMAINS},
                                  "strategies":self.strategies[a]} for a in ACTORS},
                "digest":hash_obj(self.snapshot())}


def legacy_evaluate(h,seed,scenario):
    losses=[]
    rows=[]
    for a in ACTORS:
        for d in DOMAINS:
            error=mse(h.model(a,d),measurements(seed,a,d,h.cycle,scenario,"final",FINAL,noise=0.))
            flag=h.risk_bound(a,d)>TARGET
            rows.append((float(flag),"learn" if flag else "stable",error>TARGET))
            losses.append(error)
    return {"mse":mean(losses),"n":len(rows)*FINAL,
            "unseen_pairs":sum(d not in h.skills[a] for a in ACTORS for d in DOMAINS),**summarize_gaps(rows)}


def load_meta(memory,mode,inherit=False):
    memory.db.executescript(SCHEMA)
    row=memory.db.execute("SELECT payload,digest FROM meta_state ORDER BY cycle DESC LIMIT 1").fetchone()
    if row:
        raw=json.loads(row[0])
        if hash_obj(raw)!=row[1] or raw["mode"]!=mode:
            raise ValueError("Invalid META checkpoint or mode")
        return MetaHabitat.restore(raw)
    h=MetaHabitat(mode)
    if inherit:
        table=memory.db.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='habitat_state'").fetchone()
        if not table:
            raise ValueError("HABITAT checkpoint unavailable")
        row=memory.db.execute("SELECT payload,digest FROM habitat_state ORDER BY cycle DESC LIMIT 1").fetchone()
        if not row:
            raise ValueError("HABITAT checkpoint unavailable")
        raw=json.loads(row[0])
        if hash_obj(raw)!=row[1]:
            raise ValueError("Invalid HABITAT checkpoint")
        h.__dict__.update(Habitat.restore(raw).__dict__)
        h.mode="cooperative"
        h.meta={a:{} for a in ACTORS}  # prior raw gains use different units; archived in ancestor
        # Retain prior models; previous narrow-range error is not calibration.
        h.ancestor={"version":raw["version"],"mode":raw["mode"],"digest":row[1],"cycle":h.cycle}
    return h


def persist(memory,h,library=None):
    snap=h.snapshot()
    digest=hash_obj(snap)
    with memory.db:
        memory.db.execute("BEGIN IMMEDIATE")
        for event in h.method_trials:
            if event["cycle"]==h.cycle:
                memory._append(event["actor"][0],"private",h.cycle,"meta_trial",event["origin"],event)
                if library is not None:
                    library.attach_trial(event)
        if h.meta_mode=="collective":
            for receipt in h.method_receipts:
                if receipt["cycle"]==h.cycle:
                    memory._append(receipt["actor"][0],"shared",h.cycle,"meta_method_receipt",receipt["origin"],receipt)
            for key,record in h.method_registry.items():
                memory._append("A","shared",h.cycle,"meta_method_candidate",hash_obj([key,record["sources_digest"]]),record)
        memory.db.execute("INSERT INTO meta_state VALUES(?,?,?)",(h.cycle,canonical(snap),digest))


def run_persistent(path,seed,steps,mode="collective",regime="ramp",scenario="shift",inherit=False):
    if not 1<=steps<=MAX_CYCLES:
        raise ValueError("Invalid cycle budget")
    with Memory(path) as memory:
        h=load_meta(memory,mode,inherit)
        from atlas.worlds.alexandria import initialize
        library=initialize(memory)
        library.import_research()
        h.pending=[{k:v for k,v in r.items() if k!="records"} for r in queue(memory)]
        for _ in range(steps):
            h.step(seed,regime,scenario)
            persist(memory,h,library)
        return {**h.report(),"alexandria":library.status()}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--db",default="nexus-meta.sqlite3")
    p.add_argument("--mode",choices=MODES,default="collective")
    p.add_argument("--seed",type=int,default=172501)
    p.add_argument("--steps",type=int,default=1)
    p.add_argument("--regime",choices=REGIMES,default="ramp")
    p.add_argument("--scenario",choices=SCENARIOS,default="shift")
    p.add_argument("--inherit-habitat",action="store_true")
    a=p.parse_args()
    print(json.dumps(run_persistent(Path(a.db),a.seed,a.steps,a.mode,a.regime,a.scenario,a.inherit_habitat),
                     indent=2,ensure_ascii=False))


if __name__=="__main__":
    main()
