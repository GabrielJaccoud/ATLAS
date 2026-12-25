"""NEXUS 0.13: differentiated trajectories and relational adaptation.

All quantities are synthetic computational variables. Projection is a
counterfactual plan, not an entity or a physical dimension. Channels are
classical packet models, not evidence of biological or nonlocal signalling.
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

from atlas.worlds.evidence_gate import independent_origins, verified_choice
from atlas.worlds.fractal import BODIES, Fractal, clamp
from atlas.worlds.mnemos import Memory, canonical, hash_obj

VERSION = "0.13.0"
DOMAINS = (
    "materia", "estrutura", "energia", "vida", "regeneracao", "ambiente",
    "percepcao", "memoria", "comunicacao", "cooperacao", "criacao", "verificacao",
    "integracao_inedita",
)
REALMS = ("material", "vital", "informacional", "relacional")
# Source-inspired identifiers; no physical/clinical interpretation.
PROJECTIONS = {
    "PAPS": "bounded counterfactual candidate plan",
    "NIVA": "verified cooperative contribution",
    "REN": "recurrent conflicting report lineage",
    "centelha": "immutable individual identity key",
    "paralelas": "13 synthetic contexts including one withheld context",
    "coletivas": "coalitions formed from local interactions",
}
CONSTRUCTIVE = ("recovery", "exploration", "memory", "transport", "validation",
                "planning", "abstraction", "communication", "support",
                "coordination", "integration")
STRESSORS = ("drift", "poison", "echo", "obstruction", "interference", "shock")
FEATURES = range(3)
NODES = tuple(f"{p}:{i+1:02d}" for p in "AB" for i in range(12))
STEPS = 6
TRAIN = (144, 144, 0, 144, 144, 0)  # PER NODE, identical across arms
VERIFY = 24  # per node/context/feature: 4 local + 8 verification per parent
PROBES = 6
CHANNELS = ("direct", "optical", "electromagnetic", "hybrid", "null")
REGIMES = ("low", "high", "ramp")
SCENARIOS = ("stable", "shift")
SCHEMA = """
CREATE TABLE IF NOT EXISTS ecosystem_state(
 cycle INTEGER PRIMARY KEY, payload TEXT NOT NULL, digest TEXT NOT NULL);
CREATE TRIGGER IF NOT EXISTS ecosystem_no_update BEFORE UPDATE ON ecosystem_state
BEGIN SELECT RAISE(ABORT,'immutable ecosystem checkpoint'); END;
CREATE TRIGGER IF NOT EXISTS ecosystem_no_delete BEFORE DELETE ON ecosystem_state
BEGIN SELECT RAISE(ABORT,'immutable ecosystem checkpoint'); END;
"""


@dataclass(frozen=True)
class Policy:
    diverse: bool = True
    coalition: bool = True
    homeostasis: bool = True
    ascent: bool = True
    multiscale: bool = True
    cocreate: bool = True
    channel: str = "direct"
    detailed: bool = False
    adaptive_curriculum: bool = False

    def __post_init__(self):
        if self.channel not in CHANNELS:
            raise ValueError("Invalid channel")


def realm(d):
    return (d // 3) if d < 12 else 0


def profile(n):
    i = int(n[2:]) - 1
    d = i if n[0] == "A" else (5*i+1) % 12
    return d, (d + (n[0] == "B")) % 3


def tension(regime, cycle):
    return {"low": .12, "high": .82, "ramp": .12+.7*cycle/(STEPS-1)}[regime]


def quality(n, d, f, cycle, scenario):
    """Generator-only latent sensor quality, same population in every arm."""
    home, skill = profile(n)
    if scenario == "shift" and cycle >= 3:
        skill = (skill+1) % 3
    near = realm(home) == realm(d)
    # Individual differences persist even in the uniform-experience control.
    return .54 + .11*near + .12*(home == d) + .17*(skill == f)


def observation(rng, n, d, f, c, scenario):
    return int(rng.random() < quality(n, d, f, c, scenario))


def learn_rows(seed, n, c, scenario, diverse, focus=None):
    """Each agent gains equal count; 2/3 personalized and 1/3 overlap/explore.
    Common context allocation does not imply shared or independent copies.
    """
    rng = random.Random(seed)
    home, skill = focus if focus is not None else profile(n)
    rows = []
    for j in range(TRAIN[c]):
        if diverse and j < TRAIN[c]*2//3:
            d = home if j % 3 != 0 else (home//3)*3 + rng.randrange(3)
            f = skill if j % 2 == 0 else rng.randrange(3)
        else:
            d, f = (j//3)%12, j%3
        rows.append([d, f, observation(rng,n,d,f,c,scenario)])
    return rows


def validation(seed, n, c, scenario):
    rng = random.Random(seed)
    return [[[observation(rng,n,d,f,c,scenario) for _ in range(VERIFY)]
             for f in FEATURES] for d in range(12)]


def shrink(w, k, prior=.65, strength=6):
    return (w + strength*prior)/(k+strength)


def loss(rate, labels):
    return mean((rate-y)**2 for y in labels)


def estimate(history, d, f, multi):
    """Local experience; realm pooling gives a prediction on unseen d=12."""
    rows = [r for r in history if r[1] == f]
    base = shrink(sum(r[2] for r in rows),len(rows))
    local = [r[2] for r in rows if r[0] == d]
    if multi:
        group = [r[2] for r in rows if realm(r[0]) == realm(d)]
        base = shrink(sum(group),len(group),base,12)
    return shrink(sum(local),len(local),base,8)


def goal_probability(goal, p):
    a,b,c = p
    if goal == "and":
        return a*b*c
    if goal == "or":
        return 1-(1-a)*(1-b)*(1-c)
    if goal == "xor":
        return (1-(1-2*a)*(1-2*b)*(1-2*c))/2
    if goal == "majority":
        return a*b+a*c+b*c-2*a*b*c
    if goal == "conditional":
        return a*b+(1-a)*c
    raise ValueError("Unknown goal")


def posterior(p, bit, r):
    a = p*(r if bit else 1-r)
    b = (1-p)*(1-r if bit else r)
    return a/(a+b)


@dataclass(frozen=True)
class Case:
    domain: int
    goal: str
    tape: dict
    noise: dict
    target: int


def cases(seed, c, scenario, regime, count=26):
    """Scorer-only case target. Complete matched tapes generated in advance."""
    rng = random.Random(seed)
    out = []
    for j in range(count):
        d = j % len(DOMAINS)
        goal = ("and","or","xor","majority","conditional")[(j+c)%5]
        truth = [rng.randrange(2) for _ in FEATURES]
        tape = {}
        noise = {}
        for n in NODES:
            for f in FEATURES:
                for k in range(PROBES):
                    # Store uniform draws rather than actual bits: bounded
                    # local state affects sensor fidelity in the plant.
                    tape[n,f,k] = (truth[f],rng.random())
        for k in range(PROBES):
            noise[k] = (rng.random(),rng.random(),rng.random())
        out.append(Case(d,goal,tape,noise,int(goal_probability(goal,truth))))
    return out


class SensorPlant:
    """Isolates truth and true rates from the planner API."""
    def __init__(self, case, cycle, scenario):
        self._case = case
        self._cycle = cycle
        self._scenario = scenario
        self.reads = 0

    def read(self,n,f,j,stress):
        self.reads += 1
        if self.reads > PROBES:
            raise RuntimeError("Probe budget exceeded")
        truth,u = self._case.tape[n,f,j]
        q = .5+(quality(n,self._case.domain,f,self._cycle,self._scenario)-.5)*(1-.55*stress)
        return truth if u<q else 1-truth, f"{n}:{f}:{j}"

    def packet(self, bit, channel, step, scenario):
        # Arbitrary parameters to vary line of sight / interference; not
        # measured optical or electromagnetic properties of human tissue.
        u,v,w = self._case.noise[step]
        obstruction = scenario == "shift" and self._cycle in (2,3)
        interference = scenario == "shift" and self._cycle in (4,5)
        params = {
            "direct": (0.,0.,1),
            "optical": (.34 if obstruction else .06,.015,2),
            "electromagnetic": (.24 if interference else .04,.09 if interference else .025,3),
            "null": (1.,0.,1),
        }
        if channel == "hybrid":
            channel = "optical" if w<.5 else "electromagnetic"
        drop,flip,delay = params[channel]
        # Detection of corrupted packets modeled as checksum rejection.
        received = u>=drop and v>=flip
        return (bit if received else None,channel,delay,int(u>=drop and v<flip))


class Ecosystem:
    def __init__(self, policy=Policy()):
        self.policy = policy
        self.nodes = {n:Fractal(n,substate=[[.5]*49 for _ in BODIES] if policy.detailed else []) for n in NODES}
        self.history = {n:[] for n in NODES}
        self.curriculum = {n:[] for n in NODES}
        self.stress = {n:.12 for n in NODES}
        self.parent = {p:{n:[[.65]*3 for _ in DOMAINS] for n in NODES} for p in "AB"}
        self.local_reads = {p:{n:[[[0,0] for _ in FEATURES] for _ in range(12)] for n in NODES} for p in "AB"}
        self.edge = Counter()
        self.audit = Counter()
        self.coalition_memory = Counter()
        self.projections = []
        self.revisions = []
        self.parent_context = {"A":.5,"B":.5}
        self.cycle = -1
        self.experiment = None
        self.last_regime = "low"
        self.last_scenario = "stable"

    def snapshot(self):
        return {"version":VERSION,"policy":asdict(self.policy),
                "nodes":{n:asdict(x) for n,x in self.nodes.items()},
                "history":self.history,"curriculum":self.curriculum,"stress":self.stress,"parent":self.parent,
                "local_reads":self.local_reads,"edge":dict(self.edge),
                "audit":dict(self.audit),"coalition_memory":dict(self.coalition_memory),
                "projections":self.projections,"revisions":self.revisions,
                "parent_context":self.parent_context,"cycle":self.cycle,
                "experiment":self.experiment,"last_regime":self.last_regime,
                "last_scenario":self.last_scenario}

    @classmethod
    def restore(cls, data):
        if data["version"] != VERSION or set(data["nodes"]) != set(NODES):
            raise ValueError("Incompatible checkpoint")
        x = cls(Policy(**data["policy"]))
        x.nodes = {n:Fractal(**v) for n,v in data["nodes"].items()}
        for k in ("history","curriculum","stress","parent","local_reads","projections","revisions",
                  "parent_context","cycle","experiment","last_regime","last_scenario"):
            setattr(x,k,data[k])
        for k in ("edge","audit","coalition_memory"):
            setattr(x,k,Counter(data[k]))
        return x

    def teach(self, seed, c, regime, scenario):
        if c != self.cycle+1:
            raise ValueError("Cycle must be sequential")
        self.cycle,self.last_regime,self.last_scenario = c,regime,scenario
        t = tension(regime,c)
        self.projections.clear()
        self.revisions.clear()
        # Decay links to permit disbanding and new partnerships.
        self.edge = Counter({k:v*.70 for k,v in self.edge.items() if v*.70>=.1})
        for i,n in enumerate(NODES):
            node = self.nodes[n]
            focus = profile(n)
            if self.policy.adaptive_curriculum and c>0:
                home,_ = focus
                # Learn a new focus within the home realm from the previous
                # parent validation model, without access to true quality.
                focus = max(((d,f) for d in range(home//3*3,home//3*3+3) for f in FEATURES),
                            key=lambda df,n=n:self.parent[n[0]][n][df[0]][df[1]]+.015*(df==profile(n)))
                self.audit["curriculum_changes"] += int(focus!=tuple(self.curriculum[n][-1]))
            self.curriculum[n].append(list(focus))
            rows = learn_rows(seed+101*i,n,c,scenario,self.policy.diverse,focus)
            self.history[n].extend(rows)
            node.history.extend([[c,*r] for r in rows])
            self.audit["train"] += len(rows)
            node.experiences += len(rows)
            node.inbox.clear()
            node.episodes.clear()
            # Distinct external disturbances, no moral/emotional diagnosis.
            shock = .34 if scenario=="shift" and (i+c)%5==0 else 0.
            inherited = 1-self.parent_context[n[0]]
            self.stress[n] = clamp(.35*self.stress[n]+.65*t+shock+.04*(inherited-.5))
            node.tick(t=self.stress[n])
            checks = validation(seed+100_003+101*i,n,c,scenario)
            self.audit["verify"] += 12*3*VERIFY
            for d in range(12):
                for f in FEATURES:
                    # Independent local samples for the parent; child never
                    # sees these in its training history. Separate verification
                    # gate for proposed weights, not the final test outcomes.
                    observed = checks[d][f]
                    candidate = estimate(self.history[n],d,f,self.policy.multiscale)
                    origin = f"{n}:{c}:{d}:{f}"
                    packets = [(origin,candidate)]
                    if scenario=="shift" and c in (1,3) and i%4==0:
                        packets += [(origin,1-candidate),(origin,1-candidate)]
                    clean,conflict = independent_origins(packets,origin=lambda x:x[0],content=lambda x:x[1])
                    self.audit["quarantined_lineages"] += len(conflict)
                    self.audit["duplicate_reports"] += len(packets)-len({x[0] for x in packets})
                    for pi,p in enumerate("AB"):
                        local,check = observed[pi*12:pi*12+4],observed[pi*12+4:pi*12+12]
                        counts = self.local_reads[p][n][d][f]
                        counts[0] += sum(local)
                        counts[1] += 4
                        # Independent parent-local evidence, equal fixed cost.
                        old = self.parent[p][n][d][f]
                        options = {"retained":old,"local":shrink(*counts)}
                        if self.policy.ascent and clean:
                            options["child"] = clean[0][1]
                        new,chosen,scores = verified_choice(options,lambda r,check=check:loss(r,check),"retained",.002)
                        self.parent[p][n][d][f] = new
                        if chosen=="child" and new!=old:
                            self.audit["ascending_updates"] += 1
                            self.revisions.append([p,n,d,f,old,new,scores["retained"]-scores["child"],origin])
            # Distinct parent-level routing weights. Context 12 absent from
            # all labelled training/verification; parent derives from learned
            # related contexts, or a global estimate in flat control.
            for p in "AB":
                for f in FEATURES:
                    related = range(3) if self.policy.multiscale else range(12)
                    self.parent[p][n][12][f] = mean(self.parent[p][n][d][f] for d in related)
            node.rates = [mean(self.parent[n[0]][n][d][f] for d in range(12)) for f in (0,1)]
        self.aid(t)

    def aid(self,t):
        before = sum(self.stress.values())
        self.audit["stress_before_milli"] += round(1000*before)
        # At most 6 support events/cycle. Donor gains a load, recipient
        # recovers; no free energy claim, support is an explicit intervention.
        if self.policy.homeostasis:
            donors_used = set()
            for recipient in sorted(NODES,key=lambda n:(-self.stress[n],n))[:6]:
                donors = [n for n in NODES if n[0]!=recipient[0] and n not in donors_used]
                if not donors:
                    break
                donor = min(donors,key=lambda n:(self.stress[n],n))
                gap = self.stress[recipient]-self.stress[donor]
                if gap<.12:
                    continue
                amount=.25*gap
                self.stress[recipient] = clamp(self.stress[recipient]-amount)
                self.stress[donor] = clamp(self.stress[donor]+.4*amount)
                donors_used.add(donor)
                self.audit["support_events"] += 1
                self.nodes[recipient].tick(t=self.stress[recipient],sent=True)
                self.nodes[donor].tick(t=self.stress[donor],sent=True)
                self.nodes[recipient].inbox.append({"kind":"support","from":donor,"amount":amount})
        self.audit["stress_after_milli"] += round(1000*sum(self.stress.values()))
        self.audit["stress_samples"] += len(NODES)

    def route_rate(self, p, n, d, f):
        r = self.parent[p][n][d][f]
        return .5+(r-.5)*(1-.55*self.stress[n])

    def choose(self, p, d, goal, beliefs, selected, f_choices, solo):
        # Parent's currently learned routing model; no oracle access.
        options = []
        pool = (solo,) if solo else NODES
        for f in f_choices:
            for n in pool:
                r = self.route_rate(p,n,d,f)
                q = beliefs[f]*r+(1-beliefs[f])*(1-r)
                expected = 0.
                for bit,weight in ((0,1-q),(1,q)):
                    z = list(beliefs)
                    z[f] = posterior(z[f],bit,r)
                    g = goal_probability(goal,z)
                    expected += weight*g*(1-g)
                if self.policy.coalition and selected and selected[-1]!=n:
                    # Learned affinity for previously successful co-delivery;
                    # bounded so it cannot outweigh strong evidence.
                    key = "|".join(sorted((selected[-1],n)))
                    expected -= .001*min(1.,self.edge[key]/5.)
                options.append((expected,n,f))
        self.audit["plan_candidates"] += len(options)
        best = min(options)
        if len(options)>1:
            alt = sorted(options)[1]
            # PAPS counterfactual: only estimates and identity, no observed
            # outcome from the unexecuted branch.
            self.projections.append({"chosen":list(best),"alternative":list(alt),"domain":d})
            self.audit["counterfactuals"] += 1
        return best[1:]

    def decide(self, domain, goal, plant, owner):
        beliefs = [.5]*3
        selected = []
        delivered = []
        used = Counter()
        # Solo chooses its strongest averaged route before observing any
        # test bit. Same six probes as cooperative arm.
        solo = None
        if not self.policy.cocreate:
            solo = max(NODES,key=lambda n:mean(self.route_rate(owner,n,domain,f) for f in FEATURES))
        for step in range(PROBES):
            fs = (step,) if step<3 else tuple(FEATURES)
            n,f = self.choose(owner,domain,goal,beliefs,selected,fs,solo)
            k = used[n,f]
            used[n,f] += 1
            bit,origin = plant.read(n,f,k,self.stress[n])
            origin = f"{self.cycle}:{self.audit['decisions']}:{origin}"
            rec,channel,delay,corrupt = plant.packet(bit,self.policy.channel,step,self.last_scenario)
            self.audit["probe"] += 1
            self.audit["packet_attempt"] += 1
            self.audit["packet_delay_ticks"] += delay
            self.audit["checksum_reject"] += corrupt
            self.audit["channel_"+channel] += 1
            self.audit["packet_delivered"] += int(rec is not None)
            if rec is not None:
                beliefs[f] = posterior(beliefs[f],rec,self.route_rate(owner,n,domain,f))
                if delivered and delivered[-1]!=n:
                    key = "|".join(sorted((delivered[-1],n)))
                    # Group forms out of consecutive successful contributions,
                    # not the hidden target; actual affinity affects future plans.
                    if self.policy.coalition:
                        self.edge[key] += 1
                        if self.edge[key]>=3:
                            self.coalition_memory[key] += 1
                    self.audit["cross_delivered"] += int(delivered[-1][0]!=n[0])
                    self.nodes[n].inbox.append({"kind":"complementary_summary",
                                                "from":delivered[-1],"domain":domain,
                                                "beliefs":list(beliefs)})
                delivered.append(n)
                self.nodes[n].episodes.append({"domain":domain,"feature":f,"bit":rec,"origin":origin})
            selected.append(n)
            self.nodes[n].tick(t=self.stress[n],p=beliefs[f],bit=bit,sent=rec is not None)
        self.audit["decisions"] += 1
        self.audit["multi_agent_decisions"] += int(len(set(delivered))>1)
        return goal_probability(goal,beliefs)

    def report(self):
        total=self.audit["stress_samples"] or 1
        # Compare actual experience distributions (unique by actor) rather
        # than assuming differences from static role labels.
        diversity = []
        for n in NODES:
            counts=Counter((r[0],r[1]) for r in self.history[n])
            total_rows=sum(counts.values())
            h=-sum(v/total_rows*math.log(v/total_rows) for v in counts.values()) if total_rows else 0.
            diversity.append({"id":n,"profile":profile(n),"experience":total_rows,
                              "domains":dict(Counter(DOMAINS[r[0]] for r in self.history[n])),
                              "focus_history":self.curriculum[n],
                              "entropy":h,"stress":self.stress[n]})
        return {"version":VERSION,"cycle":self.cycle,"audit":dict(self.audit),
                "stress_before":self.audit["stress_before_milli"]/1000/total,
                "stress_after":self.audit["stress_after_milli"]/1000/total,
                "active_coalitions":sum(v>=3 for v in self.edge.values()),
                "top_coalitions":self.coalition_memory.most_common(12),
                "trajectories":diversity,"state_hash":hash_obj(self.snapshot())}


class PersistentEcosystem:
    def __init__(self,path,policy=Policy()):
        self.memory=Memory(path)
        self.memory.db.executescript(SCHEMA)
        row=self.memory.db.execute("SELECT payload,digest FROM ecosystem_state ORDER BY cycle DESC LIMIT 1").fetchone()
        if row:
            raw=json.loads(row[0])
            if hash_obj(raw)!=row[1]:
                self.memory.db.close()
                raise ValueError("Corrupt checkpoint")
            self.net=Ecosystem.restore(raw)
            if self.net.policy!=policy:
                self.memory.db.close()
                raise ValueError("Database belongs to different policy")
        else:
            self.net=Ecosystem(policy)

    def __enter__(self):
        return self

    def __exit__(self,*exc):
        self.memory.db.close()

    def persist(self):
        net=self.net
        raw=net.snapshot()
        digest=hash_obj(raw)
        with self.memory.db:
            self.memory.db.execute("BEGIN IMMEDIATE")
            row=self.memory.db.execute("SELECT digest FROM ecosystem_state WHERE cycle=?",(net.cycle,)).fetchone()
            if row and row[0]!=digest:
                raise ValueError("Conflicting checkpoint")
            for p in "AB":
                private={n:asdict(v) for n,v in net.nodes.items() if n.startswith(p)}
                self.memory._append(p,"private",net.cycle,"trajectory",f"ecosystem:{net.cycle}:{p}",private)
                for j,r in enumerate(net.revisions):
                    if r[0]==p:
                        self.memory._append(p,"shared",net.cycle,"ascending_revision",
                                            f"ecosystem:{net.cycle}:{j}",r)
            self.memory.db.execute("INSERT OR IGNORE INTO ecosystem_state VALUES(?,?,?)",
                                   (net.cycle,canonical(raw),digest))
        return digest


def step(net,seed,c,regime,scenario,count=26):
    base=seed+c*1_000_003
    net.teach(base,c,regime,scenario)
    result=[]
    before=hash_obj(net.history)
    for j,case in enumerate(cases(base+503,c,scenario,regime,count)):
        plant=SensorPlant(case,c,scenario)
        z=net.decide(case.domain,case.goal,plant,"AB"[j%2])
        assert plant.reads==PROBES
        result.append((z,case.target,case.domain,case.goal))
    if before!=hash_obj(net.history):
        raise RuntimeError("Scoring mutated calibration histories")
    return result


def run_persistent(path, *, seed=13122501, steps=1, policy=Policy(), regime="ramp", scenario="shift", parent_db=None):
    """Optional original full organism integration. New parent decision
    adapters use child revisions; original neuronal weights are preserved."""
    from contextlib import nullcontext
    from atlas.worlds.mnemos_bridge import PersistentPair
    if parent_db and Path(parent_db).resolve()==Path(path).resolve():
        raise ValueError("Use distinct databases")
    parent_ctx=PersistentPair(parent_db,seed=seed,regime=regime,rounds=STEPS,full=True) if parent_db else nullcontext(None)
    with parent_ctx as parent, PersistentEcosystem(path,policy) as runner:
        n=runner.net
        exp={"seed":seed,"regime":regime,"scenario":scenario,"full_parent":bool(parent)}
        if n.experiment is not None and n.experiment!=exp:
            raise ValueError("Database belongs to different experiment")
        if parent and parent.pair.cycle<n.cycle+1:
            raise ValueError("Parent is behind ecosystem checkpoint")
        n.experiment=exp
        for c in range(n.cycle+1,min(STEPS,n.cycle+1+steps)):
            if parent:
                while parent.pair.cycle<c+1:
                    parent.step()
                n.parent_context.update(parent.pair.task_results[c]["readiness"])
            step(n,seed,c,regime,scenario)
            runner.persist()
        if parent:
            for r in runner.memory.read("A","ascending_revision",shared=True):
                parent.memory.append(r["owner"],"shared",r["cycle"],"ecosystem_adapter_revision",r["id"],r["body"])
        return {"ecosystem":n.report(),"original_parent":parent.status() if parent else None,
                "ascending_adapter_active":policy.ascent,
                "original_neural_weights_changed_by_children":False}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--db",default="nexus-ecosystem-v13.sqlite3")
    p.add_argument("--parent-db")
    p.add_argument("--seed",type=int,default=13122501)
    p.add_argument("--steps",type=int,default=1)
    p.add_argument("--detailed",action="store_true")
    p.add_argument("--channel",choices=CHANNELS,default="direct")
    a=p.parse_args()
    if a.steps<1:
        p.error("steps must be positive")
    print(json.dumps(run_persistent(a.db,seed=a.seed,steps=a.steps,parent_db=a.parent_db,
                                    policy=Policy(channel=a.channel,detailed=a.detailed)),indent=2))

if __name__=="__main__":
    main()
