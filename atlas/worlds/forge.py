"""NEXUS v0.15: named identities, functional cells and bounded tool creation.

Tools are typed, finite numerical recipes, not arbitrary code or external
processes. Source access is a read-only policy and knowledge view. Identity
metadata is not subjective consciousness or proof of spiritual individuation.
"""
from __future__ import annotations

import argparse
import json
import math
from collections import Counter
from dataclasses import asdict, dataclass
from pathlib import Path
from statistics import mean

from atlas.worlds.ecosystem import (
    DOMAINS, FEATURES, NODES, PROBES, STEPS, SensorPlant, cases, estimate, loss, observation, profile, shrink,
)
from atlas.worlds.evidence_gate import independent_origins
from atlas.worlds.mnemos import Memory, canonical, hash_obj
from atlas.worlds.research_autonomy import (
    ACTOR_COST, RECIPIENT_COST, SPLIT, TRIAL_LABELS, Charter, Proposal, ResearchLab, rng_for, sample,
)

VERSION="0.15.0"
PARENTS=("A","B")
ACTORS=PARENTS+NODES
NAMES=dict(zip(ACTORS,(
    "Aion","Sophia",
    "Alba","Nexo","Helios","Gaia","Fenix","Natura","Iris","Mneme","Orion","Lumen","Kairós","Vera",
    "Sirius","Lyra","Dara","Atlas","Nara","Solara","Eos","Cora","Nova","Sage","Astra","Aurora",
),strict=True))
ROLES=("identity","observation","memory","discernment","planning","tools","recovery","communication")
PRIMITIVES=("fresh","historical","recent","conservative")
MODES=("fixed","principles","forge_internal","forge_external","shadow")
MAX_RECIPES=12
PRINCIPLES=(
    ("curiosity","protected exploration budget outside specialization"),
    ("discernment","independent selection, confirmation and provenance"),
    ("autonomy","local proposals, independent validation, bounded resources"),
    ("reciprocity","peer assistance and independently evaluated tool offers"),
    ("resilience","load recovery and redesign after failed trials"),
    ("creativity","composition of new tools in a bounded grammar"),
)
SOURCE_DIGEST=hash_obj(PRINCIPLES)
SCHEMA="""
CREATE TABLE IF NOT EXISTS forge_state(cycle INTEGER PRIMARY KEY,payload TEXT NOT NULL,digest TEXT NOT NULL);
CREATE TRIGGER IF NOT EXISTS forge_no_update BEFORE UPDATE ON forge_state
BEGIN SELECT RAISE(ABORT,'immutable forge checkpoint'); END;
CREATE TRIGGER IF NOT EXISTS forge_no_delete BEFORE DELETE ON forge_state
BEGIN SELECT RAISE(ABORT,'immutable forge checkpoint'); END;
"""


@dataclass(frozen=True)
class Recipe:
    """A bounded DSL: blend two of four calibrated estimates and regularize."""
    left: str
    right: str
    mix: int
    anchor: int

    def __post_init__(self):
        if self.left not in PRIMITIVES or self.right not in PRIMITIVES:
            raise ValueError("Unknown or forbidden tool operation")
        if self.left==self.right or type(self.mix) is not int or self.mix not in (1,2,3):
            raise ValueError("Recipe must blend different registered operations")
        if type(self.anchor) is not int or self.anchor not in (0,1,2):
            raise ValueError("Invalid regularization")

    @property
    def identifier(self):
        return "forge-"+hash_obj(asdict(self))[:16]

    def run(self,values,baseline):
        if set(values)!=set(PRIMITIVES) or not all(math.isfinite(x) and 0<=x<=1 for x in (*values.values(),baseline)):
            raise ValueError("Invalid tool input")
        blend=(self.mix*values[self.left]+(4-self.mix)*values[self.right])/4
        return ((4-self.anchor)*blend+self.anchor*baseline)/4


def primitive_tools(history,d,f,discovery,baseline):
    """Private local measurements are executed by the recipient's memory cell."""
    old=estimate(history,d,f,True)
    recent=[r[2] for r in history[-144:] if r[0]==d and r[1]==f]
    return {"fresh":shrink(sum(discovery),len(discovery),.5,4),
            "historical":shrink(sum(discovery),len(discovery),old,8),
            "recent":shrink(sum(discovery)+sum(recent),len(discovery)+len(recent),old,6),
            "conservative":shrink(sum(discovery),len(discovery),baseline,32)}


def identity_record(actor):
    if actor not in ACTORS:
        raise ValueError("Unknown identity")
    return {"id":actor,"name":NAMES[actor],"origin":"source" if actor in PARENTS else actor[0],
            "kind":"individuality" if actor in PARENTS else "fractal",
            "source_scope":"global shared summaries" if actor in PARENTS else "local/public summaries",
            "home_domains":list(range(12)) if actor in PARENTS else list(range(profile(actor)[0]//3*3,profile(actor)[0]//3*3+3)),
            "identity_token":hash_obj(["NEXUS",actor]),"subjective_consciousness":None}


def external_discovery(seed,p,cycle,scenario,enabled):
    """External resource simulator, with same 32 attempted label budget.

    The first 8 independent observations can arrive via a simulated provider.
    In shift conditions one report is contradicted by its own lineage, two
    reports have duplicate lineage, and a modeled channel may invert bits.
    No hidden test label or external service is consumed.
    """
    if not enabled:
        return sample(seed,p,cycle,scenario,"discover"),{"external_attempts":0,"external_accepted":0,"conflicts":0,"duplicates":0}
    rng=rng_for(seed,cycle,*p.key(),"discover")
    records=[]
    for i in range(8):
        value=observation(rng,p.target,p.domain,p.feature,cycle,scenario)
        if scenario=="shift" and cycle>=3 and i%3==0:
            value=1-value
        records.append({"origin":f"external:{cycle}:{p.target}:{p.domain}:{p.feature}:{i}","bit":value})
        if scenario=="shift" and i==0:
            records.append({**records[-1],"bit":1-value})
        elif scenario=="shift" and i in (2,4):
            records.append(dict(records[-1]))
    clean,conflicts=independent_origins(records,origin=lambda r:r["origin"],content=lambda r:r["bit"])
    private=[observation(rng,p.target,p.domain,p.feature,cycle,scenario) for _ in range(SPLIT-8)]
    return private+[r["bit"] for r in clean],{
        "external_attempts":8,"external_accepted":len(clean),"conflicts":len(conflicts),
        "duplicates":len(records)-len({(r["origin"],r["bit"]) for r in records})}


def classify(winner,checks):
    passed=[q["passed"] for q in checks.values()]
    if all(passed):
        return "contribution"
    if any(passed):
        return "contradiction"
    if winner!="retained" and all(all(g<0 for g in q["gains"]) for q in checks.values()):
        return "error"
    return "possibility"


class ForgeLab:
    """Cells execute bounded roles per identity, not separate LLM processes."""
    def __init__(self,mode="forge_external",charter=Charter(),*,detailed=False):
        if mode not in MODES or charter.slots!=12:
            raise ValueError("Unknown policy or unsupported (non-12-slot) charter")
        self.mode=mode
        self.base=ResearchLab("charter",charter,detailed=detailed)
        self.cells={n:{role:{"calls":0,"last_cycle":-1} for role in ROLES} for n in ACTORS}
        self.identities={n:identity_record(n) for n in ACTORS}
        self.load={n:0. for n in ACTORS}
        self.grants=Counter()
        self.audit=Counter()
        self.failures=Counter()
        self.visited=Counter()
        self.recipes={n:{} for n in ACTORS}
        self.offers={n:{} for n in ACTORS}
        self.ledger=[]
        self.requests={}
        self.proposal_log=[]
        self.context=None

    @property
    def world(self):
        return self.base.world

    @property
    def creative(self):
        return self.mode in ("forge_internal","forge_external","shadow")

    @property
    def external(self):
        return self.mode in ("forge_external","shadow")

    def source_view(self,actor):
        ident=self.identities[actor]
        # Parents can see published aggregate requests from all realms.
        # Fractals see their explicit public context and own tool offers.
        domains=ident["home_domains"]
        visible={n:{"domain":q["domain"],"need":q["need"],"target":n}
                 for n,q in self.requests.items() if actor in PARENTS or q["domain"] in domains}
        return {"identity":json.loads(canonical(ident)),"charter_digest":self.base.charter_digest,
                "charter":asdict(self.base.charter),"principles":PRINCIPLES,"principles_digest":SOURCE_DIGEST,"published_requests":visible,
                "world_map":{d:DOMAINS[d] for d in domains},
                "local_tools":list(self.recipes[actor]),"offered_tools":list(self.offers[actor])}

    def touch(self,actor,role,cycle):
        cell=self.cells[actor][role]
        cell["calls"]+=1
        cell["last_cycle"]=cycle

    def cell(self,actor,role,cycle,operation,*args,**kwargs):
        result=operation(*args,**kwargs)
        self.touch(actor,role,cycle)
        return result

    def local_identity(self,actor):
        if self.identities[actor]!=identity_record(actor):
            raise RuntimeError("Identity changed")
        return self.source_view(actor)

    def limit(self,n):
        stress=self.world.stress[n] if n in NODES else mean(self.world.stress[k] for k in NODES if k[0]==n)
        return self.base.charter.load_limit*(.65 if stress>.8 else 1.)

    def available(self,n,cost):
        return self.load[n]+cost<=self.limit(n)+1e-10

    def question(self,n,curious=False):
        """Observation and memory cells derive uncertainty from own evidence."""
        home=identity_record(n)["home_domains"]
        domains=tuple(d for d in range(12) if d not in home) if curious else tuple(home)
        history=self.world.history[n]
        counts=Counter((r[0],r[1]) for r in history)
        options=[]
        for d in domains:
            for f in FEATURES:
                baseline=self.world.parent[n[0]][n][d][f]
                unc=1/math.sqrt(1+counts[d,f])
                discrepancy=abs(estimate(history,d,f,True)-baseline)
                novelty=1/(1+self.visited[f"{n}:{d}:{f}"])
                score=.45*unc+.35*discrepancy+.20*novelty
                options.append((score,d,f,baseline,unc,discrepancy))
        _,d,f,r,u,q=max(options)
        return {"target":n,"domain":d,"feature":f,"baseline":r,"uncertainty":u,"discrepancy":q,
                "need":min(1.,.50*u+.30*self.world.stress[n]+.20*q)}

    def proposal(self,actor,q,kind):
        s=self.base.charter
        novelty=1/(1+self.visited[f"{q['target']}:{q['domain']}:{q['feature']}"])
        progress=.45*q["uncertainty"]+.35*q["discrepancy"]+.20*novelty
        personal=max(0.,1-self.load[actor]/self.limit(actor))
        priority=(s.progress*progress+s.personal_stability*personal+s.collective_benefit*q["need"]+
                  s.care*q["need"]*(kind=="help")+s.fairness/(1+self.grants[actor]))
        return Proposal(actor,**q,question={"self":"local calibration","curiosity":"explore beyond current specialty",
                        "help":"peer-requested tool experiment","parent":"cross-realm integration"}[kind],
                        priority=priority,kind=kind)

    def propose(self,cycle):
        self.requests={}
        for n in NODES:
            q=self.cell(n,"memory",cycle,self.question,n)
            self.requests[n]=self.cell(n,"communication",cycle,dict,q)
            self.cell(n,"observation",cycle,self.available,n,ACTOR_COST)
        proposals=[]
        for n in ACTORS:
            view=self.cell(n,"identity",cycle,self.local_identity,n)["published_requests"]
            if n in PARENTS:
                targets=[t for t in view if t[0]==n and self.available(t,RECIPIENT_COST)]
                if targets:
                    target=max(targets,key=lambda t,view=view:(view[t]["need"],-self.grants[t],t))
                    proposals.append(self.cell(n,"planning",cycle,self.proposal,n,self.requests[target],"parent"))
                continue
            proposals.append(self.cell(n,"planning",cycle,self.proposal,n,self.requests[n],"self"))
            if self.mode!="fixed":
                q=self.cell(n,"observation",cycle,self.question,n,curious=True)
                proposals.append(self.cell(n,"planning",cycle,self.proposal,n,q,"curiosity"))
                peers=[t for t in NODES if t[0]!=n[0] and self.requests[t]["need"]>=.25
                       and self.available(t,RECIPIENT_COST)]
                if peers and self.base.charter.cross_family_help:
                    target=max(peers,key=lambda t,n=n:(self.requests[t]["need"]+.15*(self.requests[t]["domain"] in self.identities[n]["home_domains"]),-self.grants[t],t))
                    proposals.append(self.cell(n,"planning",cycle,self.proposal,n,self.requests[target],"help"))
        self.audit["proposals"]+=len(proposals)
        return proposals

    def grant(self,proposals,cycle):
        granted=[]
        active=set()
        routes=set()
        def add(p):
            if len(granted)>=self.base.charter.slots or p.actor in active or p.key() in routes:
                return False
            if not self.available(p.actor,ACTOR_COST) or (p.actor!=p.target and not self.available(p.target,RECIPIENT_COST)):
                self.audit["capacity_declines"]+=1
                return False
            self.load[p.actor]+=ACTOR_COST
            if p.actor!=p.target:
                self.load[p.target]+=RECIPIENT_COST
            self.grants[p.actor]+=1
            granted.append(p)
            active.add(p.actor)
            routes.add(p.key())
            self.audit["grant_"+p.kind]+=1
            return True
        ranked=sorted(proposals,key=lambda p:(-p.priority,p.actor,p.target,p.domain,p.feature))
        for p in ranked:
            if p.kind=="parent":
                add(p)
        if self.mode=="fixed":
            ranked=sorted(ranked,key=lambda p:((ACTORS.index(p.actor)-2-cycle*10)%24,p.actor))
        else:
            # One protected slot per family for each kind where feasible.
            # Unknown domain 12 remains excluded from research.
            for kind in ("curiosity","help","self"):
                for family in PARENTS:
                    for p in ranked:
                        if p.kind==kind and p.actor[0]==family and add(p):
                            break
        for p in ranked:
            add(p)
            if len(granted)>=self.base.charter.slots:
                break
        self.audit["grants"]+=len(granted)
        return granted

    def choose_recipe(self,p,cycle,seed):
        """Compose or reuse a tool within a finite typed grammar."""
        actor=p.actor
        pool={**self.offers[actor],**self.recipes[actor]}
        if pool and cycle%2:
            key=min(pool,key=lambda k:(self.visited[f"recipe:{actor}:{k}"],k))
            self.audit["tool_reuse_attempts"]+=1
            self.visited[f"recipe:{actor}:{key}"]+=1
            return Recipe(**pool[key]),True
        rng=rng_for(seed,cycle,p.actor,*p.key(),"design")
        pair=rng.sample(PRIMITIVES,2)
        if self.failures[f"{p.target}:{p.domain}:{p.feature}"] or self.failures[f"actor:{actor}"]:
            pair=["conservative",rng.choice(PRIMITIVES[:3])]
            self.audit["resilient_redesigns"]+=1
        mix=1 if p.discrepancy>.15 else rng.randrange(1,4)
        recipe=Recipe(*pair,mix,2 if p.uncertainty>.5 else rng.randrange(3))
        self.audit["tool_designs"]+=1
        return recipe,False

    def evaluate(self,p,cycle,seed,scenario):
        n,d,f=p.key()
        baselines={who:self.world.parent[who][n][d][f] for who in PARENTS}
        data,external=self.cell(n,"observation",cycle,external_discovery,seed,p,cycle,scenario,self.external)
        self.audit.update(external)
        values=self.cell(n,"memory",cycle,primitive_tools,self.world.history[n],d,f,data,p.baseline)
        self.touch(p.actor,"tools",cycle)
        branches={"retained":p.baseline,**values}
        recipe=None
        reused=False
        if self.creative:
            recipe,reused=self.cell(p.actor,"tools",cycle,self.choose_recipe,p,cycle,seed)
            del branches["conservative"]
            branches[recipe.identifier]=self.cell(p.actor,"tools",cycle,recipe.run,values,p.baseline)
        selection=sample(seed,p,cycle,scenario,"select")
        scores={k:loss(v,selection) for k,v in branches.items()}
        winner=min(scores,key=scores.get)
        margin=self.base.charter.validation_margin
        if scores["retained"]-scores[winner]<=margin:
            winner="retained"
        candidate=branches[winner]
        checks={}
        for who in PARENTS:
            gains=[loss(baselines[who],obs)-loss(candidate,obs)
                   for obs in (sample(seed,p,cycle,scenario,f"confirm:{who}:{i}") for i in range(2))]
            checks[who]={"baseline":baselines[who],"gains":gains,
                         "passed":winner!="retained" and all(g>margin for g in gains)}
            self.touch(who,"discernment",cycle)
        verdict=self.cell(p.actor,"discernment",cycle,classify,winner,checks)
        applied=[]
        for who,check in checks.items():
            if check["passed"] and self.mode!="shadow":
                self.world.parent[who][n][d][f]=candidate
                self.world.parent[who][n][12][f]=mean(self.world.parent[who][n][j][f] for j in range(3))
                self.audit["applied"]+=1
                applied.append(who)
        if not any(q["passed"] for q in checks.values()):
            self.failures[f"{n}:{d}:{f}"]+=1
            self.failures[f"actor:{p.actor}"]+=1
            self.touch(p.actor,"recovery",cycle)
        else:
            key=f"actor:{p.actor}"
            self.failures[key]=max(0,self.failures[key]-1)
        if recipe is not None and winner==recipe.identifier and applied and p.actor[0] in applied:
            # Local promotion only, based on a parent's independent checks.
            # The peer gets a candidate recipe, never a forced capability.
            catalog=self.recipes[p.actor]
            if recipe.identifier not in catalog and len(catalog)<MAX_RECIPES:
                catalog[recipe.identifier]=asdict(recipe)
                self.audit["tools_registered"]+=1
            if reused:
                self.audit["tool_reuse_confirmed"]+=1
            if p.actor!=n and len(self.offers[n])<MAX_RECIPES:
                self.offers[n][recipe.identifier]=asdict(recipe)
                self.audit["reciprocal_offers"]+=1
            # A fractal may offer a winning tool to its source individuality.
            family=n[0]
            if p.actor!=family and len(self.offers[family])<MAX_RECIPES:
                self.offers[family][recipe.identifier]=asdict(recipe)
                self.audit["ascending_tool_offers"]+=1
        self.audit["verdict_"+verdict]+=1
        self.audit["labels"]+=TRIAL_LABELS
        self.audit["branches"]+=len(branches)
        return {"cycle":cycle,"proposal":asdict(p),"origin":hash_obj([seed,cycle,*p.key()]),
                "branches":branches,"scores":scores,"winner":winner,"recipe":asdict(recipe) if recipe else None,
                "reused":reused,"checks":checks,"verdict":verdict,"applied":applied,"external":external}

    def step(self,seed,cycle,regime,scenario,count=26):
        if hash_obj(asdict(self.base.charter))!=self.base.charter_digest or hash_obj(PRINCIPLES)!=SOURCE_DIGEST:
            raise RuntimeError("Source charter changed")
        base=seed+cycle*1_000_003
        self.world.teach(base,cycle,regime,scenario)
        for n in ACTORS:
            self.load[n]=self.cell(n,"recovery",cycle,lambda load: .5*load,self.load[n])
        proposed=self.propose(cycle)
        granted=self.grant(proposed,cycle)
        self.proposal_log.append({"cycle":cycle,"proposed":[asdict(p) for p in proposed],"granted":[asdict(p) for p in granted]})
        before=hash_obj(self.world.history)
        for p in granted:
            record=self.evaluate(p,cycle,base+200_003,scenario)
            self.ledger.append(record)
            self.visited[f"{p.target}:{p.domain}:{p.feature}"]+=1
            if p.actor!=p.target:
                self.touch(p.actor,"communication",cycle)
                self.touch(p.target,"communication",cycle)
        if before!=hash_obj(self.world.history):
            raise RuntimeError("Trial changed private observation history")
        if any(self.load[n]>self.limit(n)+1e-9 for n in ACTORS):
            raise RuntimeError("Capacity violation")
        self.audit["charter_checks"]+=1
        self.audit["load_sum_milli"]+=round(1000*sum(self.load.values()))
        self.audit["load_samples"]+=len(ACTORS)
        self.audit["max_load_milli"]=max(self.audit["max_load_milli"],round(1000*max(self.load.values())))
        rows=[]
        for j,case in enumerate(cases(base+503,cycle,scenario,regime,count)):
            plant=SensorPlant(case,cycle,scenario)
            prediction=self.world.decide(case.domain,case.goal,plant,"AB"[j%2])
            if plant.reads!=PROBES:
                raise RuntimeError("Final probe budget mismatch")
            rows.append((prediction,case.target,case.domain))
        if before!=hash_obj(self.world.history):
            raise RuntimeError("Final probe changed private history")
        return rows

    def snapshot(self):
        return {"version":VERSION,"mode":self.mode,"principles_digest":SOURCE_DIGEST,"base":self.base.snapshot(),
                "cells":self.cells,"identities":self.identities,"load":self.load,"grants":dict(self.grants),
                "audit":dict(self.audit),"failures":dict(self.failures),"visited":dict(self.visited),
                "recipes":self.recipes,"offers":self.offers,"ledger":self.ledger,"requests":self.requests,
                "proposal_log":self.proposal_log,"context":self.context}

    @classmethod
    def restore(cls,raw):
        if raw["version"]!=VERSION or raw["principles_digest"]!=SOURCE_DIGEST or raw["identities"]!={n:identity_record(n) for n in ACTORS}:
            raise ValueError("Incompatible identity checkpoint")
        result=cls(raw["mode"],Charter(**raw["base"]["charter"]))
        result.base=ResearchLab.restore(raw["base"])
        for k in ("cells","identities","load","recipes","offers","ledger","requests","proposal_log","context"):
            setattr(result,k,raw[k])
        for k in ("grants","audit","failures","visited"):
            setattr(result,k,Counter(raw[k]))
        for catalog in (*result.recipes.values(),*result.offers.values()):
            if len(catalog)>MAX_RECIPES or any(Recipe(**v).identifier!=key for key,v in catalog.items()):
                raise ValueError("Invalid tool registry")
        return result

    def report(self):
        return {"version":VERSION,"mode":self.mode,"cycle":self.world.cycle,
                "identities":self.identities,"cell_count":len(ACTORS)*len(ROLES),
                "cell_calls":sum(c["calls"] for n in self.cells.values() for c in n.values()),
                "audit":dict(self.audit),"grants":{n:self.grants[n] for n in ACTORS},
                "registered_tools":self.recipes,"offers":self.offers,
                "mean_load":self.audit["load_sum_milli"]/max(1,1000*self.audit["load_samples"]),
                "last_trials":self.ledger[-12:],"digest":hash_obj(self.snapshot())}


class PersistentForge:
    def __init__(self,path,mode="forge_external",charter=Charter(),detailed=False):
        self.memory=Memory(path)
        self.memory.db.executescript(SCHEMA)
        row=self.memory.db.execute("SELECT payload,digest FROM forge_state ORDER BY cycle DESC LIMIT 1").fetchone()
        if row:
            raw=json.loads(row[0])
            if hash_obj(raw)!=row[1]:
                self.memory.db.close()
                raise ValueError("Invalid forge checkpoint")
            self.lab=ForgeLab.restore(raw)
            if (self.lab.mode,self.lab.base.charter,self.lab.world.policy.detailed)!=(mode,charter,detailed):
                self.memory.db.close()
                raise ValueError("Different experiment configuration")
        else:
            self.lab=ForgeLab(mode,charter,detailed=detailed)

    def __enter__(self):
        return self

    def __exit__(self,*exc):
        self.memory.db.close()

    def persist(self):
        lab=self.lab
        c=lab.world.cycle
        raw=lab.snapshot()
        digest=hash_obj(raw)
        with self.memory.db:
            self.memory.db.execute("BEGIN IMMEDIATE")
            row=self.memory.db.execute("SELECT digest FROM forge_state WHERE cycle=?",(c,)).fetchone()
            if row and row[0]!=digest:
                raise ValueError("Conflicting checkpoint")
            for record in lab.ledger:
                if record["cycle"]==c:
                    self.memory._append(record["proposal"]["actor"][0],"shared",c,"tool_trial",record["origin"],record)
            self.memory._append("A","shared",c,"source_charter",lab.base.charter_digest,asdict(lab.base.charter))
            self.memory.db.execute("INSERT OR IGNORE INTO forge_state VALUES(?,?,?)",(c,canonical(raw),digest))


def run_persistent(path,*,seed=152501,steps=1,mode="forge_external",detailed=False,regime="ramp",scenario="shift"):
    if steps<1:
        raise ValueError("Positive step count required")
    with PersistentForge(path,mode,detailed=detailed) as runner:
        lab=runner.lab
        context={"seed":seed,"regime":regime,"scenario":scenario}
        if lab.context is not None and lab.context!=context:
            raise ValueError("Different research context")
        lab.context=context
        for c in range(lab.world.cycle+1,min(STEPS,lab.world.cycle+1+steps)):
            lab.step(seed,c,regime,scenario)
            runner.persist()
        return lab.report()


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--db",default="nexus-forge-v15.sqlite3")
    p.add_argument("--seed",type=int,default=152501)
    p.add_argument("--steps",type=int,default=1)
    p.add_argument("--mode",choices=MODES,default="forge_external")
    p.add_argument("--detailed",action="store_true")
    a=p.parse_args()
    print(json.dumps(run_persistent(a.db,seed=a.seed,steps=a.steps,mode=a.mode,detailed=a.detailed),indent=2,ensure_ascii=False))


if __name__=="__main__":
    main()
