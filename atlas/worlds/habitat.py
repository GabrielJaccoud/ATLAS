"""NEXUS 0.16: evolving tool intelligence in a bounded shared habitat.

Synthetic normalized physics tasks, not a reconstruction of a human or
evidence for paranormal phenomena. Agents receive samples, not target laws.
"""
from __future__ import annotations

import argparse
import json
import math
import random
from collections import Counter
from dataclasses import asdict, dataclass
from itertools import combinations
from pathlib import Path
from statistics import mean

from atlas.worlds.evidence_gate import independent_origins
from atlas.worlds.forge import ACTORS, PRINCIPLES, SOURCE_DIGEST, identity_record
from atlas.worlds.mnemos import Memory, canonical, hash_obj
from atlas.worlds.research_portal import queue

VERSION = "0.16.0"
DOMAINS = ("gravity", "electricity", "elasticity", "thermal", "optics", "magnetism", "kinetic", "wave")
BASIS = ("x", "y", "product", "ratio", "inverse2", "inverse3", "attenuation", "kinetic", "wave")
GRAMMAR = tuple((x,) for x in BASIS) + tuple(combinations(BASIS, 2))
MODES = ("baseline", "fixed", "adaptive", "cooperative", "ecosystem")
REGIMES = ("low", "high", "ramp")
SCENARIOS = ("stable", "shift")
PROVIDERS = ("observatory", "archive")
TARGET = .012
MAX_CYCLES = 24
TRAIN, SELECT, CONFIRM, FINAL = 12, 12, 12, 12
SCHEMA = """
CREATE TABLE IF NOT EXISTS habitat_state(cycle INTEGER PRIMARY KEY,payload TEXT NOT NULL,digest TEXT NOT NULL);
CREATE TRIGGER IF NOT EXISTS habitat_no_update BEFORE UPDATE ON habitat_state
BEGIN SELECT RAISE(ABORT,'immutable habitat checkpoint'); END;
CREATE TRIGGER IF NOT EXISTS habitat_no_delete BEFORE DELETE ON habitat_state
BEGIN SELECT RAISE(ABORT,'immutable habitat checkpoint'); END;
"""


def rng_for(*parts):
    return random.Random(int(hash_obj(parts)[:16], 16))


def clip(x):
    return min(1., max(0., x))


def feature(name, x, y):
    if name=="x":
        return x
    if name=="y":
        return y
    if name=="product":
        return x*y
    if name=="ratio":
        return x/y
    if name=="inverse2":
        return x/y**2
    if name=="inverse3":
        return x/y**3
    if name=="attenuation":
        return math.exp(-x*y)
    if name=="kinetic":
        return x*y*y
    if name=="wave":
        return math.sin(x*y*math.pi/2)
    raise ValueError("Unknown feature")



def truth(domain, x, y, cycle, scenario):
    # Scaled textbook idealizations with a hidden coefficient drift.
    value = {"gravity": .35*x/y**2, "electricity": .60*x/y,
             "elasticity": .45*x*y, "thermal": .24*(x+y),
             "optics": .80*math.exp(-x*y), "magnetism": .28*x/y**3,
             "kinetic": .24*x*y*y, "wave": .65*math.sin(x*y*math.pi/2)}[domain]
    return clip(value*(.72 if scenario == "shift" and cycle >= 6 else 1.))


def measurements(seed, actor, domain, cycle, scenario, split, count, noise=.025):
    rng = rng_for(seed, actor, domain, cycle, split)
    out = []
    for _ in range(count):
        # Novel inputs in final evaluation; no reuse as training labels.
        x = rng.uniform(.02, .98) if split == "final" else rng.uniform(.12, .88)
        y = rng.uniform(.72, 1.92) if split == "final" else rng.uniform(.84, 1.72)
        value = truth(domain, x, y, cycle, scenario)
        out.append((x, y, clip(value+rng.gauss(0, noise))))
    return out


@dataclass(frozen=True)
class Tool:
    basis: tuple
    coefficients: tuple

    def __post_init__(self):
        if self.basis not in GRAMMAR and self.basis != ():
            raise ValueError("Tool outside finite grammar")
        if len(self.coefficients) != len(self.basis)+1 or any(
            type(v) not in (float, int) or not math.isfinite(v) or abs(v) > 100 for v in self.coefficients
        ):
            raise ValueError("Invalid coefficients")

    def predict(self, x, y):
        return clip(self.coefficients[0]+sum(v*feature(k,x,y) for k,v in zip(self.basis,self.coefficients[1:],strict=True)))

    @classmethod
    def restore(cls, record):
        return cls(tuple(record["basis"]), tuple(record["coefficients"]))


def fit(basis, rows):
    if not rows:
        return Tool((), (.5,))
    design = [[1.]+[feature(k,x,y) for k in basis] for x,y,_ in rows]
    n = len(basis)+1
    a = [[sum(r[i]*r[j] for r in design)+(.006 if i==j else 0.) for j in range(n)] +
         [sum(r[i]*row[2] for r,row in zip(design,rows,strict=True))] for i in range(n)]
    for i in range(n):
        pivot = max(range(i,n),key=lambda j,i=i:abs(a[j][i]))
        a[i],a[pivot]=a[pivot],a[i]
        scale=a[i][i]
        a[i]=[v/scale for v in a[i]]
        for j in range(n):
            if j!=i:
                scale=a[j][i]
                a[j]=[v-scale*w for v,w in zip(a[j],a[i],strict=True)]
    return Tool(basis,tuple(r[-1] for r in a))


def mse(tool, rows):
    return mean((tool.predict(x,y)-v)**2 for x,y,v in rows)


@dataclass(frozen=True)
class Constitution:
    population: int = len(ACTORS)
    cap: int = len(ACTORS)
    candidates: int = 4
    observations: int = TRAIN+SELECT+CONFIRM
    max_cycles_per_run: int = MAX_CYCLES
    principles_digest: str = SOURCE_DIGEST


POLICY = Constitution()
POLICY_HASH = hash_obj(asdict(POLICY))


class ExternalRelations:
    """Independent simulated providers. No credentials, network or shell."""
    def __init__(self):
        self.reliability = {a:{p:[.05,0] for p in PROVIDERS} for a in ACTORS}
        self.audit = Counter()

    def request(self, seed, actor, domain, cycle, scenario, local):
        # Calibration uses 2 matched local observations; 4 external attempts
        # replace 4 local attempts. Never add new labels to the budget.
        scores=self.reliability[actor]
        # Explore each provider once; thereafter prefer calibrated quality.
        name=min(PROVIDERS,key=lambda p:(scores[p][1]>0,scores[p][0],p))
        if scores[name][1]>=2 and scores[name][0]>.085:
            self.audit["fallback_local"]+=1
            return None
        rng=rng_for(seed,name,actor,domain,cycle,"external")
        points=[(x,y) for x,y,_ in local[:2]]+[(rng.uniform(.12,.88),rng.uniform(.84,1.72)) for _ in range(2)]
        records=[]
        bias=.015 if name=="observatory" else .045
        if scenario=="shift" and cycle>=6:
            bias=.09 if name=="observatory" else .16
        for i,(x,y) in enumerate(points):
            origin=hash_obj([seed,name,actor,domain,cycle,i])
            value=clip(truth(domain,x,y,cycle,scenario)+bias+rng.gauss(0,.018))
            records.append((origin,x,y,value))
            if scenario=="shift" and i==3:
                records.append((origin,x,y,clip(value+.25) if value<.75 else value-.25))
            if i==2:
                records.append(records[-1])
        accepted,conflicts=independent_origins(records,origin=lambda r:r[0],content=lambda r:r[1:])
        err=mean(abs(records[i][3]-local[i][2]) for i in range(2))
        previous,count=scores[name]
        scores[name]=[.45*previous+.55*err,count+1]
        self.audit["external_attempts"]+=4
        self.audit["conflicting_lineages"]+=len(conflicts)
        self.audit["duplicates"]+=len(records)-len(set(records))
        if err>.095:
            self.audit["calibration_rejections"]+=1
            return []
        # Matched controls are used only for calibration, not duplicated in fit.
        matched={records[0][0],records[1][0]}
        additional=[r[1:] for r in accepted if r[0] not in matched]
        self.audit["external_retained"]+=len(additional)
        return additional


class Habitat:
    def __init__(self, mode="ecosystem", legacy=None):
        if mode not in MODES:
            raise ValueError("Unknown habitat mode")
        self.mode=mode
        self.cycle=-1
        self.legacy=legacy
        self.context=None
        self.identities={a:identity_record(a) for a in ACTORS}
        self.models={a:{} for a in ACTORS}
        self.skills={a:{} for a in ACTORS}
        self.meta={a:{} for a in ACTORS}
        self.drive={a:.5 for a in ACTORS}
        self.load={a:0. for a in ACTORS}
        self.grants=Counter()
        self.audit=Counter()
        self.external=ExternalRelations()
        self.stock=0
        self.events=[]
        self.atlas_candidates={}
        self.pending=[]

    @property
    def adaptive(self):
        return self.mode in ("adaptive","cooperative","ecosystem")

    @property
    def cooperative(self):
        return self.mode in ("cooperative","ecosystem")

    def model(self, actor, domain):
        v=self.models[actor].get(domain)
        return Tool.restore(v) if v else Tool((),(.5,))

    def risk_bound(self, actor, domain):
        s=self.skills[actor].get(domain,{"visits":0,"error":.08,"cycle":-1})
        # A bounded conservative heuristic, not a statistical confidence bound.
        age=max(0,self.cycle-s["cycle"])
        return s["error"]+.0025/math.sqrt(1+s["visits"])+.003*age

    def gap(self, actor, domain):
        s=self.skills[actor].get(domain,{"visits":0})
        return min(1.,self.risk_bound(actor,domain)/(.08)+.12/(1+s["visits"]))

    def choose_domain(self, actor, cycle):
        home=DOMAINS[ACTORS.index(actor)%len(DOMAINS)]
        if not self.adaptive:
            return DOMAINS[(ACTORS.index(actor)+cycle)%len(DOMAINS)]
        # Every fourth study protected for exploration of least visited domain.
        if self.grants[actor]%4==1:
            return min(DOMAINS,key=lambda d:(self.skills[actor].get(d,{}).get("visits",0),-self.gap(actor,d),d))
        return max(DOMAINS,key=lambda d:(self.gap(actor,d)+.08*(d==home)+
                    self.drive[actor]*.10/(1+self.skills[actor].get(d,{}).get("visits",0)),d))

    def structures(self, actor, domain, cycle, seed, public):
        rng=rng_for(seed,actor,domain,cycle,"design")
        if self.mode=="baseline":
            return [(),("x",),("y",),("x","y")],None
        if not self.adaptive:
            return rng.sample(GRAMMAR,4),None
        meta=self.meta[actor]
        def rank(b):
            count,gain=meta.get("|".join(b),[0,0.])
            return gain/(1+count)+.015/math.sqrt(1+count)
        ordered=sorted(GRAMMAR,key=lambda b:(-rank(b),b))
        local=self.model(actor,domain).basis
        best=ordered[0]
        result=[best]
        if local:
            variants=[b for b in GRAMMAR if set(local)&set(b) and b!=local]
            if variants:
                result.append(rng.choice(variants))
                self.audit["mutations"]+=1
        source=None
        if self.cooperative:
            # Cross-family suggestion, only structure, from prior cycle.
            offers=[(a,tuple(m["basis"])) for a,ms in public.items() if a[0]!=actor[0]
                    for d,m in ms.items() if d==domain and m["basis"]]
            if offers:
                source,basis=rng.choice(offers)
                if basis not in result:
                    result.append(basis)
                else:
                    source=None
        remaining=[b for b in GRAMMAR if b not in result]
        return result+rng.sample(remaining,4-len(result)),source

    def learn(self, seed, actor, domain, cycle, scenario, public):
        forecast=self.risk_bound(actor,domain)>TARGET
        local=measurements(seed,actor,domain,cycle,scenario,"train",8 if self.mode=="ecosystem" else TRAIN)
        if self.mode=="ecosystem":
            external=self.external.request(seed,actor,domain,cycle,scenario,local)
            if external is not None:
                local=local+external
            else:
                local=measurements(seed,actor,domain,cycle,scenario,"train",TRAIN)
        select=measurements(seed,actor,domain,cycle,scenario,"select",SELECT)
        confirm=measurements(seed,actor,domain,cycle,scenario,"confirm",CONFIRM)
        prior=self.model(actor,domain)
        structures,source=self.structures(actor,domain,cycle,seed,public)
        candidates=[fit(b,local) for b in structures]
        winner=min(candidates,key=lambda t:mse(t,select))
        baseline_error=mse(prior,confirm)
        error=mse(winner,confirm)
        # Require independent selection and confirmation gains.
        accepted=mse(winner,select)+.0005<mse(prior,select) and error+.0005<baseline_error
        gain=baseline_error-error
        visits=self.skills[actor].get(domain,{}).get("visits",0)
        if accepted:
            self.models[actor][domain]=asdict(winner)
            self.audit["promotions"]+=1
            if source and winner.basis==tuple(public[source][domain]["basis"]):
                self.audit["peer_validations"]+=1
            error=mse(winner,confirm)
        else:
            error=baseline_error
            self.audit["retained"]+=1
        key="|".join(winner.basis)
        n,total=self.meta[actor].get(key,[0,0.])
        self.meta[actor][key]=[n+1,total+max(-.05,min(.05,gain if accepted else min(0.,gain)))]
        self.skills[actor][domain]={"visits":visits+1,"error":error,"cycle":cycle}
        self.drive[actor]=clip(.8*self.drive[actor]+.2*(.25+.25*(visits==0)+.20*accepted+.15*(source is not None)+.15*(1-self.load[actor])))
        self.audit["attempted_labels"]+=TRAIN+SELECT+CONFIRM
        self.audit["candidate_tools"]+=len(candidates)
        self.audit["gap_studies"]+=baseline_error>TARGET
        self.audit["gap_closed"]+=baseline_error>TARGET and error<=TARGET
        record={"actor":actor,"domain":domain,"cycle":cycle,"before":baseline_error,"after":error,
                "accepted":accepted,"tool":asdict(winner),"peer":source,"gap_forecast":forecast,"gap_before":baseline_error>TARGET}
        self.events.append(record)
        # A real independent recipient, using its private confirmation data,
        # must accept the same structure before a candidate export exists.
        if accepted and source and winner.basis==tuple(public[source][domain]["basis"]):
            candidate=hash_obj([domain,winner.basis])
            self.atlas_candidates[candidate]={"domain":domain,"basis":winner.basis,"status":"synthetic_candidate_only",
                        "validated_by":[source,actor],"event":hash_obj(record)}
        return record

    def step(self, seed, regime, scenario):
        if regime not in REGIMES or scenario not in SCENARIOS:
            raise ValueError("Habitat regime/cycle")
        if hash_obj(asdict(POLICY))!=POLICY_HASH or hash_obj(PRINCIPLES)!=SOURCE_DIGEST:
            raise RuntimeError("Constitution changed")
        context={"seed":seed,"regime":regime,"scenario":scenario}
        if self.context is not None and self.context!=context:
            raise ValueError("Different habitat context")
        self.context=context
        self.cycle+=1
        c=self.cycle
        supply=26 if regime=="low" else 20 if regime=="high" else max(20,26-c)
        before=self.stock
        self.stock=min(POLICY.cap,self.stock+supply)
        spill=before+supply-self.stock
        available=self.stock
        public=json.loads(canonical(self.models))
        # Equal energy budgets and same allocation independent of policy.
        rotated=ACTORS[c%len(ACTORS):]+ACTORS[:c%len(ACTORS)]
        ordered=sorted(rotated,key=lambda a:self.grants[a])
        for a in ACTORS:
            self.load[a]*=.5
        for actor in ordered[:available]:
            self.stock-=1
            self.grants[actor]+=1
            self.load[actor]=min(1.,self.load[actor]+.35)
            d=self.choose_domain(actor,c)
            self.learn(seed,actor,d,c,scenario,public)
        self.audit["energy_supply"]+=supply
        self.audit["energy_spill"]+=spill
        self.audit["energy_spent"]+=available
        self.audit["cycles"]+=1
        if self.stock!=before+supply-spill-available or self.stock<0:
            raise RuntimeError("Resource conservation violated")
        return self.evaluate(seed,scenario)

    def evaluate(self, seed, scenario):
        # Evaluator uses novel labels after decisions. No feedback to agents.
        losses=[]
        gaps=[]
        unseen=[]
        for actor in ACTORS:
            for domain in DOMAINS:
                model=self.model(actor,domain)
                rows=measurements(seed,actor,domain,self.cycle,scenario,"final",FINAL,noise=0.)
                error=mse(model,rows)
                forecast=self.risk_bound(actor,domain)>TARGET
                gaps.append((forecast,error>TARGET))
                losses.append(error)
                if self.skills[actor].get(domain,{}).get("visits",0)==0:
                    unseen.append(error)
        tp=sum(a and b for a,b in gaps)
        fp=sum(a and not b for a,b in gaps)
        fn=sum(not a and b for a,b in gaps)
        return {"mse":mean(losses),"n":len(losses)*FINAL,"gap_precision":tp/max(1,tp+fp),
                "gap_recall":tp/max(1,tp+fn),"gap_accuracy":mean(a==b for a,b in gaps),
                "unseen_mse":mean(unseen) if unseen else None,"unseen_pairs":len(unseen)}

    def snapshot(self):
        return {"version":VERSION,"policy":POLICY_HASH,"legacy":self.legacy,"mode":self.mode,
                "cycle":self.cycle,"context":self.context,"identities":self.identities,"models":self.models,
                "skills":self.skills,"meta":self.meta,"drive":self.drive,"load":self.load,"grants":dict(self.grants),
                "audit":dict(self.audit),"reliability":self.external.reliability,"external_audit":dict(self.external.audit),
                "stock":self.stock,"events":self.events,"atlas_candidates":self.atlas_candidates,
                "pending":self.pending}

    @classmethod
    def restore(cls, raw):
        if raw["version"]!=VERSION or raw["policy"]!=POLICY_HASH or raw["identities"]!={a:identity_record(a) for a in ACTORS}:
            raise ValueError("Incompatible habitat checkpoint")
        h=cls(raw["mode"],raw["legacy"])
        for key in ("cycle","context","models","skills","meta","drive","load","stock","events","atlas_candidates","pending"):
            setattr(h,key,raw[key])
        h.grants=Counter(raw["grants"])
        h.audit=Counter(raw["audit"])
        h.external.reliability=raw["reliability"]
        h.external.audit=Counter(raw["external_audit"])
        for models in h.models.values():
            for model in models.values():
                Tool.restore(model)
        return h

    def report(self):
        return {"version":VERSION,"mode":self.mode,"cycle":self.cycle,"legacy":self.legacy,
                "identities":len(ACTORS),"audit":dict(self.audit),"external":dict(self.external.audit),
                "gaps":{a:sorted(DOMAINS,key=lambda d,a=a:-self.gap(a,d)) for a in ACTORS},
                "specialization":{a:min(self.skills[a],key=lambda d,a=a:self.skills[a][d]["error"]) if self.skills[a] else None for a in ACTORS},
                "atlas_candidates":len(self.atlas_candidates),"pending_research":len(self.pending),
                "digest":hash_obj(self.snapshot())}


def read_legacy(memory):
    table=memory.db.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='forge_state'").fetchone()
    if table:
        row=memory.db.execute("SELECT payload,digest FROM forge_state ORDER BY cycle DESC LIMIT 1").fetchone()
        if row:
            raw=json.loads(row[0])
            if hash_obj(raw)!=row[1] or raw["identities"]!={a:identity_record(a) for a in ACTORS}:
                raise ValueError("Invalid FORGE checkpoint")
            return {"version":raw["version"],"digest":row[1],"mode":raw["mode"],"registries":{a:len(v) for a,v in raw["recipes"].items()}}
    return None


def load_habitat(memory, mode):
    memory.db.executescript(SCHEMA)
    row=memory.db.execute("SELECT payload,digest FROM habitat_state ORDER BY cycle DESC LIMIT 1").fetchone()
    if not row:
        return Habitat(mode,read_legacy(memory))
    raw=json.loads(row[0])
    if hash_obj(raw)!=row[1] or raw["mode"]!=mode:
        raise ValueError("Invalid habitat checkpoint or different mode")
    return Habitat.restore(raw)


def persist(memory, h):
    raw=h.snapshot()
    digest=hash_obj(raw)
    with memory.db:
        memory.db.execute("BEGIN IMMEDIATE")
        for event in h.events:
            if event["cycle"]==h.cycle:
                memory._append(event["actor"][0],"private",h.cycle,"habitat_trial",hash_obj(event),event)
        # Shared only explicitly verified synthetic candidate descriptions.
        for key,candidate in h.atlas_candidates.items():
            memory._append("A","shared",h.cycle,"habitat_candidate",key,candidate)
        memory.db.execute("INSERT INTO habitat_state VALUES(?,?,?)",(h.cycle,canonical(raw),digest))


def run_persistent(path, seed, steps, mode, regime, scenario):
    if not 1<=steps<=MAX_CYCLES:
        raise ValueError("Steps outside constitution")
    with Memory(path) as memory:
        h=load_habitat(memory,mode)
        h.pending=[{k:v for k,v in q.items() if k!="records"} for q in queue(memory)]
        for _ in range(steps):
            h.step(seed,regime,scenario)
            persist(memory,h)
        return h.report()


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--db",default="nexus-habitat.sqlite3")
    p.add_argument("--seed",type=int,default=162501)
    p.add_argument("--steps",type=int,default=1)
    p.add_argument("--mode",choices=MODES,default="ecosystem")
    p.add_argument("--regime",choices=REGIMES,default="ramp")
    p.add_argument("--scenario",choices=SCENARIOS,default="shift")
    a=p.parse_args()
    print(json.dumps(run_persistent(Path(a.db),a.seed,a.steps,a.mode,a.regime,a.scenario),indent=2,ensure_ascii=False))


if __name__=="__main__":
    main()
