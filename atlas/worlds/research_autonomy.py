"""NEXUS v0.14: bounded autonomous research and source charter.

The charter is an operator-owned policy, not a simulated deity or a claim
of felt emotion. Well-being is a workload/stability proxy. Agents select
questions and models within a finite sandbox, never arbitrary executable
code, external actions, hidden test labels or modifications of the charter.
"""
from __future__ import annotations

import argparse
import json
import math
import random
from collections import Counter
from dataclasses import asdict, dataclass
from pathlib import Path
from statistics import mean

from atlas.worlds.ecosystem import (
    FEATURES, NODES, PROBES, STEPS, Ecosystem, Policy, SensorPlant,
    cases, estimate, loss, observation, profile, shrink,
)
from atlas.worlds.mnemos import Memory, canonical, hash_obj

VERSION = "0.14.0"
MODES = ("scheduled", "progress", "charter", "shadow")
SPLIT = 32
TRIAL_LABELS = SPLIT*6  # discovery, selection, two independent checks per parent
ACTOR_COST = .035
RECIPIENT_COST = .015
SCHEMA = """
CREATE TABLE IF NOT EXISTS research_state(
 cycle INTEGER PRIMARY KEY,payload TEXT NOT NULL,digest TEXT NOT NULL);
CREATE TRIGGER IF NOT EXISTS research_no_update BEFORE UPDATE ON research_state
BEGIN SELECT RAISE(ABORT,'immutable research checkpoint'); END;
CREATE TRIGGER IF NOT EXISTS research_no_delete BEFORE DELETE ON research_state
BEGIN SELECT RAISE(ABORT,'immutable research checkpoint'); END;
"""


@dataclass(frozen=True)
class Charter:
    """Human-authorized parameters. All modes share the hard safeguards."""
    progress: float = .35
    personal_stability: float = .15
    collective_benefit: float = .20
    care: float = .20
    fairness: float = .10
    slots: int = 12
    load_limit: float = .18
    validation_margin: float = .002
    cross_family_help: bool = True

    def __post_init__(self):
        weights=(self.progress,self.personal_stability,self.collective_benefit,self.care,self.fairness)
        if not all(math.isfinite(x) and 0<=x<=1 for x in weights) or not math.isclose(sum(weights),1.):
            raise ValueError("Charter weights must be nonnegative and sum to one")
        if type(self.slots) is not int or not 1<=self.slots<=12:
            raise ValueError("Bounded research budget")
        if not .07<=self.load_limit<=.18 or not .002<=self.validation_margin<=.05:
            raise ValueError("Invalid safety/verification margin")


@dataclass(frozen=True)
class Proposal:
    actor: str
    target: str
    domain: int
    feature: int
    question: str
    baseline: float
    uncertainty: float
    discrepancy: float
    need: float
    priority: float
    kind: str

    def key(self):
        return (self.target,self.domain,self.feature)


def rng_for(seed,*keys):
    return random.Random(int(hash_obj([seed,*keys])[:16],16))


def sample(seed,proposal,cycle,scenario,label):
    """Environment-only sampling. Independent stream per split and route."""
    rng=rng_for(seed,cycle,*proposal.key(),label)
    return [observation(rng,proposal.target,proposal.domain,proposal.feature,cycle,scenario)
            for _ in range(SPLIT)]


def hypothesis_models(history,proposal,discovery):
    """Pure, isolated branches: no write to history and no access to scorer."""
    d,f=proposal.domain,proposal.feature
    recent=history[-144:]
    relevant=[r[2] for r in recent if r[0]==d and r[1]==f]
    old=estimate(history,d,f,True)
    local=shrink(sum(discovery),len(discovery),old,8)
    return {
        "retained":proposal.baseline,
        "fresh":shrink(sum(discovery),len(discovery),.5,4),
        "historical":local,
        "recent":shrink(sum(discovery)+sum(relevant),len(discovery)+len(relevant),old,6),
        "conservative":shrink(sum(discovery),len(discovery),proposal.baseline,32),
    }


def experiment(seed,proposal,cycle,scenario,history,baselines,margin):
    """Discover, choose and independently challenge without modifying world.

    Both parents have their own disjoint confirmations, each consisting of
    two predeclared split checks. Failed hypotheses remain explicit records.
    The rule is a conservative heuristic, not a formal multiplicity-corrected
    significance test. Final decision-scoring tapes are never accessed here.
    """
    discovery=sample(seed,proposal,cycle,scenario,"discover")
    selection=sample(seed,proposal,cycle,scenario,"select")
    branches=hypothesis_models(history,proposal,discovery)
    scores={k:loss(v,selection) for k,v in branches.items()}
    winner=min(scores,key=scores.get)
    if scores["retained"]-scores[winner]<=margin:
        winner="retained"
    candidate=branches[winner]
    checks={}
    for p in "AB":
        gains=[]
        for k in range(2):
            independent=sample(seed,proposal,cycle,scenario,f"confirm:{p}:{k}")
            gains.append(loss(baselines[p],independent)-loss(candidate,independent))
        checks[p]={"baseline":baselines[p],"gains":gains,
                   "passed":winner!="retained" and all(g>margin for g in gains)}
    return {"proposal":asdict(proposal),"origin":hash_obj([seed,cycle,*proposal.key()]),
            "cycle":cycle,"branches":branches,"selection_losses":scores,"winner":winner,
            "candidate":candidate,"confirmation":checks,"labels":TRIAL_LABELS,
            "applied":[]}


class ResearchLab:
    def __init__(self,mode="charter",charter=Charter(),*,detailed=False):
        if mode not in MODES:
            raise ValueError("Unknown policy")
        self.mode=mode
        self.charter=charter
        self.charter_digest=hash_obj(asdict(charter))
        self.world=Ecosystem(Policy(adaptive_curriculum=True,detailed=detailed))
        self.load={n:0. for n in NODES}
        self.grants=Counter()
        self.visited=Counter()
        self.audit=Counter()
        self.ledger=[]
        self.proposal_log=[]
        self.capabilities={n:[] for n in NODES}
        self.context=None

    def snapshot(self):
        return {"version":VERSION,"mode":self.mode,"charter":asdict(self.charter),
                "charter_digest":self.charter_digest,"world":self.world.snapshot(),
                "load":self.load,"grants":dict(self.grants),"visited":dict(self.visited),
                "audit":dict(self.audit),"ledger":self.ledger,"proposal_log":self.proposal_log,
                "capabilities":self.capabilities,"context":self.context}

    @classmethod
    def restore(cls,raw):
        if raw["version"]!=VERSION or hash_obj(raw["charter"])!=raw["charter_digest"]:
            raise ValueError("Invalid charter/checkpoint")
        x=cls(raw["mode"],Charter(**raw["charter"]))
        x.world=Ecosystem.restore(raw["world"])
        for k in ("load","ledger","proposal_log","capabilities","context"):
            setattr(x,k,raw[k])
        for k in ("grants","visited","audit"):
            setattr(x,k,Counter(raw[k]))
        return x

    def limit(self,n):
        # High external tension leaves less discretionary research capacity.
        return self.charter.load_limit*(.65 if self.world.stress[n]>.8 else 1.)

    def available(self,n,cost):
        return self.load[n]+cost<=self.limit(n)+1e-12

    def route_question(self,n,forced=None):
        """Local uncertainty and disagreement only; no true reliability."""
        home,_=profile(n)
        history=self.world.history[n]
        counts=Counter((r[0],r[1]) for r in history)
        options=[]
        for d in range(home//3*3,home//3*3+3):
            for f in FEATURES:
                if forced is not None and (d,f)!=forced:
                    continue
                baseline=self.world.parent[n[0]][n][d][f]
                unc=1/math.sqrt(1+counts[d,f])
                delta=abs(estimate(history,d,f,True)-baseline)
                novelty=1/(1+self.visited[f"{n}:{d}:{f}"])
                priority=.45*unc+.35*delta+.20*novelty
                options.append((priority,d,f,baseline,unc,delta))
        _,d,f,r,u,q=max(options)
        return {"target":n,"domain":d,"feature":f,"baseline":r,"uncertainty":u,
                "discrepancy":q,"need":min(1.,.50*u+.30*self.world.stress[n]+.20*q)}

    def score(self,actor,q,kind):
        novelty=1/(1+self.visited[f"{q['target']}:{q['domain']}:{q['feature']}"])
        progress=.45*q["uncertainty"]+.35*q["discrepancy"]+.20*novelty
        if self.mode in ("scheduled","progress"):
            return progress
        s=self.charter
        personal=max(0.,1-self.world.stress[actor]-self.load[actor])
        fairness=1/(1+self.grants[actor])
        help_credit=q["need"] if kind=="help" else 0.
        return (s.progress*progress+s.personal_stability*personal+
                s.collective_benefit*q["need"]+s.care*help_credit+s.fairness*fairness)

    def proposals(self,cycle):
        # Request book: each node publishes one explicit ask based on its own
        # evidence. No access by other actors to private learning history.
        requests={n:self.route_question(n) for n in NODES}
        proposals=[]
        for i,n in enumerate(NODES):
            q=requests[n]
            if self.mode=="scheduled":
                home,_=profile(n)
                d=home//3*3+(cycle+i)%3
                f=(cycle+i//3)%3
                q=self.route_question(n,forced=(d,f))
            proposals.append(Proposal(n,**q,question="recalibrate under local uncertainty",
                                      priority=self.score(n,q,"self"),kind="self"))
            if self.mode in ("charter","shadow") and self.charter.cross_family_help:
                peers=[p for p in NODES if p[0]!=n[0] and requests[p]["need"]>=.25
                       and self.available(p,RECIPIENT_COST)]
                if peers:
                    # Recipient has published an opt-in request; select by
                    # need, not hidden talent or the ability to force assent.
                    other=max(peers,key=lambda p:(requests[p]["need"],-self.grants[p],p))
                    q=requests[other]
                    proposals.append(Proposal(n,**q,question="validate a requested peer capability",
                                              priority=self.score(n,q,"help"),kind="help"))
        self.audit["proposals"]+=len(proposals)
        self.audit["help_proposals"]+=sum(p.kind=="help" for p in proposals)
        return proposals

    def grant(self,proposals,cycle):
        if self.mode=="scheduled":
            ordered=sorted(proposals,key=lambda p:((NODES.index(p.actor)-cycle*12)%len(NODES),p.actor))
        else:
            ordered=sorted(proposals,key=lambda p:(-p.priority,p.actor,p.target,p.domain,p.feature))
        chosen=[]
        active=set()
        keys=set()
        for p in ordered:
            if len(chosen)>=self.charter.slots:
                break
            if p.actor in active or p.key() in keys:
                continue
            if not self.available(p.actor,ACTOR_COST):
                self.audit["capacity_declines"]+=1
                continue
            if p.kind=="help" and not self.available(p.target,RECIPIENT_COST):
                self.audit["capacity_declines"]+=1
                continue
            self.load[p.actor]+=ACTOR_COST
            if p.kind=="help":
                self.load[p.target]+=RECIPIENT_COST
            chosen.append(p)
            active.add(p.actor)
            keys.add(p.key())
            self.grants[p.actor]+=1
            self.audit["grants"]+=1
            self.audit["help_grants"]+=int(p.kind=="help")
        return chosen

    def research(self,seed,cycle,scenario):
        if self.proposal_log and self.proposal_log[-1]["cycle"]>=cycle:
            raise ValueError("Research cycle already executed")
        if hash_obj(asdict(self.charter))!=self.charter_digest:
            raise RuntimeError("Source charter changed")
        for n in NODES:
            # Recover discretionary research capacity between cycles; clamp
            # to a newly reduced cap before a new allocation.
            self.load[n]=min(.5*self.load[n],self.limit(n))
        proposed=self.proposals(cycle)
        granted=self.grant(proposed,cycle)
        self.proposal_log.append({"cycle":cycle,"proposed":[asdict(p) for p in proposed],
                                  "granted":[asdict(p) for p in granted]})
        before=hash_obj(self.world.history)
        for p in granted:
            n,d,f=p.key()
            baselines={who:self.world.parent[who][n][d][f] for who in "AB"}
            trial=experiment(seed,p,cycle,scenario,self.world.history[n],baselines,self.charter.validation_margin)
            self.audit["labels"]+=trial["labels"]
            self.audit["branches"]+=len(trial["branches"])
            self.audit["negative_trials"]+=int(not any(v["passed"] for v in trial["confirmation"].values()))
            self.visited[f"{n}:{d}:{f}"]+=1
            for who,result in trial["confirmation"].items():
                self.audit["confirmed"]+=int(result["passed"])
                self.audit["rejected_parent_checks"]+=int(not result["passed"])
                if result["passed"] and self.mode!="shadow":
                    # This is an actual v0.13 decision adapter weight.
                    self.world.parent[who][n][d][f]=trial["candidate"]
                    self.world.parent[who][n][12][f]=mean(self.world.parent[who][n][x][f] for x in range(3))
                    trial["applied"].append(who)
                    self.audit["applied"]+=1
                    self.audit["help_applied"]+=int(p.kind=="help")
            if trial["applied"]:
                self.capabilities[n].append({"cycle":cycle,"domain":d,"feature":f,
                    "old":baselines,"new":trial["candidate"],"parents":trial["applied"],
                    "origin":trial["origin"]})
                self.world.nodes[n].rates=[mean(self.world.parent[n[0]][n][x][i] for x in range(12)) for i in (0,1)]
            self.ledger.append(trial)
        if before!=hash_obj(self.world.history):
            raise RuntimeError("Research changed the original observations")
        if any(self.load[n]>self.limit(n)+1e-9 for n in NODES):
            raise RuntimeError("Research burden exceeded")
        self.audit["load_sum_milli"]+=round(1000*sum(self.load.values()))
        self.audit["load_samples"]+=len(NODES)
        self.audit["max_load_milli"]=max(self.audit["max_load_milli"],round(1000*max(self.load.values())))
        self.audit["charter_checks"]+=1

    def step(self,seed,cycle,regime,scenario,count=26):
        base=seed+cycle*1_000_003
        self.world.teach(base,cycle,regime,scenario)
        self.research(base+200_003,cycle,scenario)
        # Extra research labels are never part of the untouched scorer tape.
        before=hash_obj(self.world.history)
        rows=[]
        for j,case in enumerate(cases(base+503,cycle,scenario,regime,count)):
            plant=SensorPlant(case,cycle,scenario)
            prediction=self.world.decide(case.domain,case.goal,plant,"AB"[j%2])
            if plant.reads!=PROBES:
                raise RuntimeError("Unmatched final probe budget")
            rows.append((prediction,case.target,case.domain))
        if before!=hash_obj(self.world.history):
            raise RuntimeError("Final scorer changed historical observations")
        return rows

    def report(self):
        return {"version":VERSION,"mode":self.mode,"cycle":self.world.cycle,
                "charter":asdict(self.charter),"charter_digest":self.charter_digest,
                "audit":dict(self.audit),"mean_load":self.audit["load_sum_milli"]/(1000*max(1,self.audit["load_samples"])),
                "coverage":len([n for n in NODES if self.grants[n]]),
                "grants_by_node":{n:self.grants[n] for n in NODES},
                "capabilities":{n:len(x) for n,x in self.capabilities.items()},
                "last_trials":self.ledger[-self.charter.slots:],
                "digest":hash_obj(self.snapshot())}


class PersistentResearch:
    def __init__(self,path,mode="charter",charter=Charter(),*,detailed=False):
        self.memory=Memory(path)
        self.memory.db.executescript(SCHEMA)
        row=self.memory.db.execute("SELECT payload,digest FROM research_state ORDER BY cycle DESC LIMIT 1").fetchone()
        if row:
            raw=json.loads(row[0])
            if hash_obj(raw)!=row[1]:
                self.memory.db.close()
                raise ValueError("Invalid research checkpoint")
            self.lab=ResearchLab.restore(raw)
            if (self.lab.mode,self.lab.charter,self.lab.world.policy.detailed)!=(mode,charter,detailed):
                self.memory.db.close()
                raise ValueError("Different charter or mode; use a separate experiment")
        else:
            self.lab=ResearchLab(mode,charter,detailed=detailed)

    def __enter__(self):
        return self

    def __exit__(self,*exc):
        self.memory.db.close()

    def persist(self):
        x=self.lab
        cycle=x.world.cycle
        raw=x.snapshot()
        digest=hash_obj(raw)
        with self.memory.db:
            self.memory.db.execute("BEGIN IMMEDIATE")
            row=self.memory.db.execute("SELECT digest FROM research_state WHERE cycle=?",(cycle,)).fetchone()
            if row and row[0]!=digest:
                raise ValueError("Conflicting checkpoint")
            self.memory._append("A","shared",cycle,"source_charter",x.charter_digest,asdict(x.charter))
            for trial in x.ledger:
                if trial["cycle"]!=cycle:
                    continue
                owner=trial["proposal"]["actor"][0]
                # Publish positive AND negative outcomes, no raw private
                # observations or claims about metaphysical reality.
                self.memory._append(owner,"shared",cycle,"research_result",trial["origin"],trial)
            self.memory.db.execute("INSERT OR IGNORE INTO research_state VALUES(?,?,?)",(cycle,canonical(raw),digest))
        return digest


def run_persistent(path,*,seed=142501,steps=1,mode="charter",charter=Charter(),detailed=False,regime="ramp",scenario="shift"):
    if steps<1:
        raise ValueError("At least one step required")
    with PersistentResearch(path,mode,charter,detailed=detailed) as p:
        x=p.lab
        context={"seed":seed,"regime":regime,"scenario":scenario}
        if x.context is not None and x.context!=context:
            raise ValueError("Different experiment context")
        x.context=context
        for c in range(x.world.cycle+1,min(STEPS,x.world.cycle+1+steps)):
            x.step(seed,c,regime,scenario)
            p.persist()
        return x.report()


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--db",default="nexus-research-v14.sqlite3")
    p.add_argument("--mode",choices=MODES,default="charter")
    p.add_argument("--seed",type=int,default=142501)
    p.add_argument("--steps",type=int,default=1)
    p.add_argument("--detailed",action="store_true")
    p.add_argument("--charter",type=Path,help="Explicit operator-approved JSON charter; use a new DB for changes")
    a=p.parse_args()
    charter=Charter(**json.loads(a.charter.read_text(encoding="utf-8"))) if a.charter else Charter()
    print(json.dumps(run_persistent(a.db,seed=a.seed,steps=a.steps,mode=a.mode,charter=charter,detailed=a.detailed),indent=2))


if __name__=="__main__":
    main()
