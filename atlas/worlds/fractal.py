"""NEXUS FRACTAL v0.12: event-driven multiscale intelligence research.
All bodies, chakras, rays and archetypes are computational categories, not
anatomy, physical frequencies, subjective consciousness or clinical claims.
"""
from __future__ import annotations

import argparse
import json
import math
import random
from collections import Counter, defaultdict
from dataclasses import asdict, dataclass, field
from pathlib import Path
from statistics import mean

from atlas.worlds.evidence_gate import independent_origins, verified_choice
from atlas.worlds.mnemos import Memory, canonical, hash_obj
from atlas.worlds.mnemos_benchmark import prob, posterior

VERSION = "0.12.0"
BODIES = ("monada", "celeste", "atmico", "co_criador", "budico",
          "transcendental", "mental_superior", "integrativo", "mental_inferior",
          "emocional", "sutil", "astral", "fisico")
# The 14th role is the transverse network, not a physical dimension.
CHAKRAS = {
    "raiz": "fisico", "sacral": "co_criador", "plexo": "emocional",
    "cardiaco": "budico", "laringe": "celeste", "ajna_inferior": "mental_inferior",
    "ajna_superior": "mental_superior", "coronario": "integrativo",
    "alta_coroa": "transcendental", "estrela_alma": "atmico",
    "estrela_monada": "monada", "estrela_terra": "fisico", "maos": "co_criador",
    "pes": "sutil", "umbigo": "integrativo", "timo": "budico", "juntas": "eletrico",
    "boca_estomago": "astral", "escapulas": "celeste", "nuca": "celeste",
    "causa": "mental_inferior", "portal_estelar": "transcendental",
    "cosmico": "monada", "joelhos": "fisico", "coracao_estelar": "budico",
}
RAYS = ("direcao", "sabedoria", "cooperacao", "equilibrio", "verificacao",
        "servico", "adaptacao", "comunicacao", "harmonia", "integracao",
        "antecipacao", "unidade")
ARCHETYPES = {
    "fenix": "recovery", "tubarao": "resilience", "aguia": "planning",
    "lobo": "coalition", "urso": "support", "fada": "exploration",
    "dragao": "rerouting", "coruja": "verification", "gnomo": "incremental",
    "tigre": "persistence", "libelula": "revision", "cometa": "counterfactual",
    "celular": "transport", "molecular": "storage", "astral": "cross_layer",
    "mental_superior": "abstraction", "hipogrifo": "provenance",
    "centauro": "autonomy", "eu_sou": "identity",
}
GOALS = ("xor", "and", "or", "implies")
REGIMES = ("low", "medium", "high", "ramp")
SCENARIOS = ("stable", "drift", "poison", "echo")
CYCLES = 5
TRAIN = (168, 112, 0, 168, 0)
VERIFY = 168
PROBES = 4
MAX_N = 14
MARGIN = .002
SCHEMA = """
CREATE TABLE IF NOT EXISTS fractal_state(
 cycle INTEGER PRIMARY KEY, payload TEXT NOT NULL, digest TEXT NOT NULL
);
CREATE TRIGGER IF NOT EXISTS fractal_state_no_update BEFORE UPDATE ON fractal_state
BEGIN SELECT RAISE(ABORT,'immutable fractal checkpoint'); END;
CREATE TRIGGER IF NOT EXISTS fractal_state_no_delete BEFORE DELETE ON fractal_state
BEGIN SELECT RAISE(ABORT,'immutable fractal checkpoint'); END;
"""


def clamp(x):
    return max(0., min(1., x))


def tension(regime, cycle):
    return {"low": .15, "medium": .5, "high": .85,
            "ramp": .15+.7*cycle/(CYCLES-1)}[regime]


@dataclass(frozen=True)
class Config:
    fractals: int = 12
    topology: str = "adaptive"
    gate: bool = True
    cross: bool = True
    temporal: bool = True
    collective: bool = True
    detailed: bool = False
    focus: bool = False

    def __post_init__(self):
        if type(self.fractals) is not int or not 1 <= self.fractals <= MAX_N:
            raise ValueError("Number of fractals must be 1–14")
        if self.topology not in ("flat", "hierarchy", "ring", "adaptive"):
            raise ValueError("Unknown network topology")


def node_id(a, i):
    return f"{'AB'[a]}:{i+1:02d}"


def identity(n):
    return 0 if n.startswith("A:") else 1


def ids(config):
    return tuple(node_id(a, i) for a in range(2) for i in range(config.fractals))


def reliability(n, f, t, scenario, cycle):
    """Nested virtual sensor pool; no new physical data. Non-identical
    channels, common-mode in echo environment. Not accessible by learner."""
    a, i = identity(n), int(n[2:])-1
    if scenario == "echo":
        raw = .88 if a == f else .64
    else:
        if scenario == "drift" and cycle >= 3:
            f = 1-f
        raw = (.92 if a == f else .60) if i == 0 else (
            .58 + .36 * ((i*7 + f*5 + a*3) % 13)/12)
    return .5+(raw-.5)*(1-.60*t)


def calibration_data(seed, config, count, t, scenario, cycle, priority=None):
    """Exactly count labelled single-channel observations; not count per agent.
    Balanced allocation, independent split; the test scorer never teaches."""
    rng = random.Random(seed)
    pairs = [(n, f) for n in ids(config) for f in range(2)]
    rng.shuffle(pairs)
    out = []
    if priority and config.focus:
        # 60% of observations concentrate on four validated specialists
        # (initially the original pair); reserve 40% for exploration.
        # Same number of labels for all configurations.
        explore = min(count, max(len(pairs), int(.40*count)))
        assignments = [pairs[j % len(pairs)] for j in range(explore)]
        assignments += [priority[j % len(priority)] for j in range(count-explore)]
        rng.shuffle(assignments)
    else:
        assignments = [pairs[j % len(pairs)] for j in range(count)]
    for n, f in assignments:
        truth = rng.randrange(2)
        bit = truth if rng.random() < reliability(n, f, t, scenario, cycle) else 1-truth
        out.append((n, f, bit, truth))
    return out


@dataclass(frozen=True)
class TestCase:
    goal: str
    tape: dict
    target: int


def test_cases(seed, count, t, scenario, cycle):
    """Same complete hidden tape for all configurations; access cost is fixed.
    Echo measurements share an explicit lineage and bit across a family."""
    rng = random.Random(seed)
    result = []
    for k in range(count):
        goal = GOALS[k % 4]
        truth = [rng.randrange(2) for _ in range(2)]
        tape = {}
        common = {}
        for n in ids(Config(MAX_N)):
            a = identity(n)
            for f in range(2):
                for j in range(PROBES):
                    key = (a, f, j) if scenario == "echo" else (n, f, j)
                    if key not in common:
                        b = truth[f] if rng.random() < reliability(n, f, t, scenario, cycle) else 1-truth[f]
                        common[key] = b
                    tape[(n, f, j)] = (common[key], f"{k}:{key}")
        result.append(TestCase(goal, tape, int(prob(goal, *truth))))
    return result


@dataclass
class Fractal:
    identifier: str
    rates: list = field(default_factory=lambda: [.65, .65])
    # Distinct local identity, event count, experience and state.
    history: list = field(default_factory=list)
    state: list = field(default_factory=lambda: [.5]*13)
    experiences: int = 0
    messages: int = 0
    revision: int = 0
    substate: list = field(default_factory=list)
    episodes: list = field(default_factory=list)
    inbox: list = field(default_factory=list)

    @property
    def rays(self):
        # Independently inspectable normalized functional attributes.
        s = self.state
        return [s[2], s[6], s[3], 1-s[9], s[8], s[4], s[5],
                s[1], s[4], s[7], s[11], s[0]]

    def centers(self):
        return {key:(mean(self.state) if body=="eletrico" else self.state[BODIES.index(body)])
                for key,body in CHAKRAS.items()}

    def tick(self, *, t, p=.5, bit=None, sent=False, local_rate=None, conflict=False):
        """All layers have bounded independent states; activity is event-driven.
        A scalar per body is a coarse state, not a recreation of neural anatomy.
        Higher activation is not greater consciousness or moral standing."""
        self.experiences += int(bit is not None)
        self.messages += int(sent)
        r = mean(self.rates) if local_rate is None else local_rate
        targets = [1., float(sent), 1-t*.4, float(sent), 1-float(conflict),
                   1-abs(2*p-1), abs(2*p-1), (r+abs(2*p-1))/2,
                   r, t, r if bit is not None else .5,
                   p, float(bit) if bit is not None else p]
        old = self.state
        # Recurrent bidirectional local "silver" ring (one tick delay).
        self.state = [clamp(.55*old[i]+.30*targets[i]+.15*(old[(i-1)%13]+old[(i+1)%13])/2)
                      for i in range(13)]
        if self.substate:
            # 7 × 7 cells per body; synchronous diffusion on a local torus.
            # The compact benchmark does not allocate or execute these cells.
            old_cells = self.substate
            self.substate = [
                [.75*cells[j]+.15*self.state[i]+.025*(
                 cells[(j//7)*7+(j+1)%7]+cells[(j//7)*7+(j-1)%7]+
                 cells[(j+7)%49]+cells[(j-7)%49]) for j in range(49)]
                for i,cells in enumerate(old_cells)]


def fit_rate(rows, cycle, f, temporal=False):
    total = wins = 0.
    for c, ff, correct, count in rows:
        if ff != f:
            continue
        if c > cycle:
            raise ValueError("Future evidence")
        w = .5**(cycle-c) if temporal else 1.
        total += w*count
        wins += w*correct
    return (wins+3.25)/(total+5)


def train_summaries(data, cycle):
    result = defaultdict(lambda: [0, 0])
    for n, f, b, y in data:
        result[(n, f)][0] += int(b == y)
        result[(n, f)][1] += 1
    return {n: [(cycle, f, w, k) for (nn, f), (w, k) in result.items() if nn == n]
            for n in {n for n, _ in result}}


class Network:
    def __init__(self, config=Config()):
        self.config = config
        self.nodes = {n: Fractal(n,substate=[[.5]*49 for _ in BODIES] if config.detailed else []) for n in ids(config)}
        self.received = {w: {} for w in "AB"}
        self.reports = []
        self.links = Counter()
        self.coalitions = Counter()
        self.audit = Counter()
        self.cycle = -1
        self.tension = .15
        self.decision = 0
        self.routes = []
        self.ancestral = []
        self.last_feedback = []
        self.experiment = None

    def snapshot(self):
        return {"version": VERSION, "config": asdict(self.config), "cycle": self.cycle,
                "tension": self.tension, "decision": self.decision,
                "nodes": {n: asdict(v) for n,v in self.nodes.items()},
                "received": self.received, "reports": self.reports,
                "links": dict(self.links), "coalitions": dict(self.coalitions),
                "audit": dict(self.audit), "routes": self.routes,
                "ancestral": self.ancestral, "last_feedback": self.last_feedback,
                "experiment": self.experiment}

    @classmethod
    def restore(cls, raw):
        if raw["version"] != VERSION:
            raise ValueError("Incompatible checkpoint")
        # JSON round-trip keeps all representations reproducible.
        x = cls(Config(**raw["config"]))
        if set(raw["nodes"]) != set(x.nodes):
            raise ValueError("Invalid node identities")
        x.nodes = {n: Fractal(**v) for n, v in raw["nodes"].items()}
        if any(v.identifier != n or len(v.state) != 13 for n, v in x.nodes.items()):
            raise ValueError("Invalid fractal state")
        for k in ("cycle", "tension", "decision", "received", "reports",
                  "routes", "ancestral", "last_feedback", "experiment"):
            setattr(x, k, raw[k])
        for k in ("links", "coalitions", "audit"):
            setattr(x, k, Counter(raw[k]))
        return x

    def focus_routes(self):
        # Prior-cycle models only; fixed initial anchors have no oracle access.
        if not self.config.focus:
            return None
        if self.cycle<0:
            return [(node_id(a,0),f) for a in range(2) for f in range(2)]
        result=[]
        for a in range(2):
            who="AB"[a]
            for f in range(2):
                def quality(n, f=f, who=who):
                    support=sum(row[3] for row in self.nodes[n].history if row[1]==f)
                    return abs(self.received[who][n][f]-.5)*math.sqrt(support/(support+8))
                candidates=[n for n in self.nodes if identity(n)==a]
                result.append((max(candidates,key=quality),f))
        return result

    def teach(self, train, verify, cycle, t, scenario):
        if cycle != self.cycle+1:
            raise ValueError("Cycle must be sequential")
        self.cycle, self.tension = cycle, t
        self.last_feedback = []
        summaries = train_summaries(train, cycle)
        for n, obj in self.nodes.items():
            for row in summaries.get(n, []):
                obj.history.append(list(row))
                c, f, w, count = row
                record = dict(node=n, origin=f"{n}:{c}:{f}", row=list(row))
                if scenario == "poison" and cycle in (1, 3) and int(n[2:]) % 3 == 1:
                    bad = {**record, "row": [c, f, count-w, count]}
                    self.reports.extend([bad, {**bad, "echo": 1}, record])
                else:
                    self.reports.append(record)
            obj.episodes.clear()
            obj.inbox.clear()
            obj.tick(t=t)
        private_before = hash_obj({n: o.history for n,o in self.nodes.items()})
        checks = defaultdict(list)
        for n, f, bit, y in verify:
            checks[(n, f)].append((bit, y))
        clean, conflicts = independent_origins(self.reports, origin=lambda r:r["origin"],
                                              content=lambda r:tuple(r["row"]))
        raw_by, clean_by = defaultdict(list), defaultdict(list)
        for records, dest in ((self.reports, raw_by), (clean, clean_by)):
            for r in records:
                dest[r["node"]].append(r["row"])
        self.audit["duplicate_reports"] += len(self.reports)-len({r["origin"] for r in self.reports})
        self.audit["conflicting_lineages"] += len(conflicts)
        for n, obj in self.nodes.items():
            a = identity(n)
            for receiver in "AB":
                if receiver != "AB"[a] and not self.config.cross:
                    continue
                prior = self.received[receiver].get(n, [.65,.65])
                chosen_rates = []
                for f in range(2):
                    own = receiver == "AB"[a]
                    rows = obj.history if own else (clean_by[n] if self.config.gate else raw_by[n])
                    current = fit_rate(rows, cycle, f)
                    recent = fit_rate(rows, cycle, f, True)
                    options = {"retained":prior[f], "history":current, "default":.65}
                    if self.config.temporal:
                        options["recent"] = recent
                    v = checks[(n,f)]
                    def loss(rate, v=v):
                        return mean((posterior(.5,b,rate)-y)**2 for b,y in v)
                    if self.config.gate and v:
                        selected, name, scores = verified_choice(options, loss, "retained", MARGIN)
                        bad = fit_rate(raw_by[n], cycle, f)
                        if not own and loss(bad) > scores[name]+MARGIN:
                            self.audit["rejected_peer_estimates"] += 1
                        gain = scores["retained"]-scores[name]
                        if name != "retained":
                            self.audit["accepted_revisions"] += 1
                        if not own:
                            self.last_feedback.append({
                                "from": receiver, "to": n, "feature": f,
                                "cycle": cycle, "candidate": name, "validation_gain": gain,
                                "rate": selected, "support": len(v)})
                    else:
                        selected = current if v else prior[f]
                    if self.config.focus:
                        support=sum(row[3] for row in rows if row[1]==f)
                        # shrink uncertain small-sample estimates toward chance;
                        # do not shrink an already validated retained estimate twice.
                        if not (self.config.gate and v and name=="retained"):
                            selected=.5+(selected-.5)*math.sqrt(support/(support+5))
                    chosen_rates.append(selected)
                self.received[receiver][n] = chosen_rates
                if receiver == "AB"[a]:
                    obj.revision += int(obj.rates != chosen_rates)
                    obj.rates = chosen_rates
        if private_before != hash_obj({n:o.history for n,o in self.nodes.items()}):
            raise RuntimeError("Feedback rewrote private evidence")
        self.audit["training_probes"] += len(train)
        self.audit["verification_probes"] += len(verify)
        self.audit["cycles"] += 1

    def candidates(self, owner, f, selected, p):
        cfg = self.config
        rates = self.received[owner]
        available = tuple(rates)
        if not available:
            raise RuntimeError("No calibrated routes")
        def score(n):
            quality = abs(rates[n][f]-.5)
            if cfg.topology == "adaptive":
                # Small prior on updated local confidence; do not use labels.
                quality *= .9+.05*self.nodes[n].state[BODIES.index(CHAKRAS["coronario"])]+.05*self.nodes[n].rays[9]
                if cfg.collective and selected:
                    # Complementary origins during contraction; no identity bonus
                    # if evidence gate is disabled.
                    seen = selected[-1]
                    if identity(n) != identity(seen):
                        quality += .006*(1-self.tension)
            return quality
        if cfg.topology == "ring":
            q = (self.decision+f) % cfg.fractals
            subset = {node_id(a, (q+d)%cfg.fractals) for a in range(2) for d in (-1,0,1)}
            available = tuple(n for n in available if n in subset)
        elif cfg.topology in ("hierarchy","adaptive"):
            # Two local candidates per team, preserving local agency.
            available = tuple(n for a in range(2) for n in
                              sorted((n for n in available if identity(n)==a),
                                     key=lambda n:(-score(n),n))[:2])
        self.audit["route_evaluations"] += len(available)
        return sorted(available,key=lambda n:(-score(n),n))

    def decide(self, goal, tape, owner):
        """No label in interface. Source circulation returns only messages,
        no knowledge oracle; same four sensor reads for all topologies."""
        p = [.5,.5]
        counts = Counter()
        origins = set()
        participants = []
        events = []
        rates = self.received[owner]
        for step in range(PROBES):
            proposals = []
            features = (step,) if step<2 else (0,1)
            for f in features:
                candidates = self.candidates(owner,f,participants,p)
                for n in candidates:
                    if counts[n,f] >= PROBES:
                        continue
                    r = rates[n][f]
                    q = p[f]*r+(1-p[f])*(1-r)
                    expected = 0.
                    for b,w in ((0,1-q),(1,q)):
                        z = list(p)
                        z[f] = posterior(p[f],b,r)
                        y = prob(goal,*z)
                        expected += w*y*(1-y)
                    # Avoid oversampling an already represented team when
                    # multiple equally strong routes are available.
                    if self.config.topology == "adaptive" and self.config.collective and participants:
                        expected += .0015*sum(identity(i)==identity(n) for i in participants)
                    proposals.append((expected,n,f))
                    self.audit["planning_evaluations"] += 1
            _,n,f = min(proposals)
            j = counts[n,f]
            counts[n,f] += 1
            bit, origin = tape[n,f,j]
            duplicate = origin in origins
            if not self.config.gate or not duplicate:
                p[f] = posterior(p[f],bit,rates[n][f])
            else:
                self.audit["rejected_duplicate_observations"] += 1
            origins.add(origin)
            # Direct fractal-to-fractal exchange, with one event of delay.
            # A shared summary is not a second measurement.
            if participants and participants[-1] != n:
                sender=participants[-1]
                if self.config.cross or identity(sender)==identity(n):
                    prior=events[-1]
                    packet={"sender":sender,"receiver":n,"origin":prior["origin"],
                            "feature":prior["feature"],"decision":self.decision,
                            "kind":"observation_summary","posterior":prior["posterior"]}
                    self.nodes[n].inbox.append(packet)
                    self.nodes[n].tick(t=self.tension,p=packet["posterior"],sent=True)
                    self.links[f"{sender}->{n}"] += 1
                    self.audit["peer_messages"] += 1
                    self.audit["cross_fractal_messages"] += int(identity(sender)!=identity(n))
            participants.append(n)
            # Only observed bit and lineage return via source; no test truth.
            self.nodes[n].tick(t=self.tension,p=p[f],bit=bit,sent=True,
                               local_rate=rates[n][f],conflict=duplicate)
            edge = f"{n}->{owner}"
            self.links[edge] += 1
            event={"sender":n,"feature":f,"origin":origin,"duplicate":duplicate,
                   "decision":self.decision,"bit":bit,"posterior":p[f]}
            events.append(event)
            self.nodes[n].episodes.append(event)
            self.audit["cross_messages"] += int(identity(n)!="AB".index(owner))
        unique = sorted(set(participants))
        if self.config.collective and len(unique)>1:
            # The group is observed from interactions, not a preassigned
            # intelligence. Frequency counts describe emergent partnerships.
            for i,a in enumerate(unique):
                for b in unique[i+1:]:
                    self.coalitions[f"{a}|{b}"] += 1
        self.audit["test_probes"] += PROBES
        self.decision += 1
        self.routes = events
        return prob(goal,*p)

    def report(self):
        return {"version":VERSION,"config":asdict(self.config),"cycle":self.cycle,
                "fractals":len(self.nodes),"layers":len(self.nodes)*len(BODIES),
                "electrical_networks":len(self.nodes),"substates":len(self.nodes)*13*49 if self.config.detailed else 0,
                "decisions":self.decision,
                "audit":dict(self.audit),
                "top_coalitions":self.coalitions.most_common(12),
                "sample_fractal":{"identity":next(iter(self.nodes)),
                                  "bodies":dict(zip(BODIES,next(iter(self.nodes.values())).state,strict=True)),
                                  "rays":dict(zip(RAYS,next(iter(self.nodes.values())).rays,strict=True)),
                                  "centers":next(iter(self.nodes.values())).centers()},
                "state_hash":hash_obj(self.snapshot())}


class PersistentNetwork:
    """MNEMOS checkpoint in same SQLite transaction as explicit publications.
    Parent histories and individual identities remain private, publication
    does not automatically count as verified truth. No auth/crypto claims."""
    def __init__(self, path, config=Config()):
        self.memory = Memory(path)
        self.memory.db.executescript(SCHEMA)
        row = self.memory.db.execute("SELECT payload,digest FROM fractal_state ORDER BY cycle DESC LIMIT 1").fetchone()
        if row:
            raw = json.loads(row[0])
            if hash_obj(raw) != row[1]:
                self.memory.db.close()
                raise ValueError("Corrupt fractal checkpoint")
            self.net = Network.restore(raw)
            if self.net.config != config:
                self.memory.db.close()
                raise ValueError("Database belongs to another configuration")
        else:
            self.net = Network(config)

    def __enter__(self):
        return self

    def __exit__(self,*exc):
        self.memory.db.close()

    def persist(self):
        n = self.net
        raw = n.snapshot()
        digest = hash_obj(raw)
        with self.memory.db:
            self.memory.db.execute("BEGIN IMMEDIATE")
            row = self.memory.db.execute("SELECT digest FROM fractal_state WHERE cycle=?",(n.cycle,)).fetchone()
            if row and row[0]!=digest:
                raise ValueError("Conflicting cycle checkpoint")
            for who in "AB":
                private = {k:asdict(v) for k,v in n.nodes.items() if k.startswith(who)}
                self.memory._append(who,"private",n.cycle,"fractal_experience",
                                    f"fractal:{who}:{n.cycle}",private)
            for f in n.last_feedback:
                self.memory._append(f["from"],"shared",n.cycle,"fractal_feedback",
                                    f"fractal:{f['from']}:{f['to']}:{f['feature']}:{n.cycle}",f)
            self.memory.db.execute("INSERT OR IGNORE INTO fractal_state VALUES(?,?,?)",
                                   (n.cycle,canonical(raw),digest))
        return digest

    def inherit(self, parent_memory):
        """Read only explicit shared records from the existing v0.11 dyad.
        Store references as inherited context, never as sensor evidence."""
        known = set(self.net.ancestral)
        known.update(r["id"] for r in parent_memory.read("A",shared=True)
                     if r["kind"] in ("offer","feedback"))
        self.net.ancestral = sorted(known)
        return len(known)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--db",default="nexus-fractal.sqlite3")
    p.add_argument("--fractals",type=int,default=12)
    p.add_argument("--topology",choices=("flat","hierarchy","ring","adaptive"),default="adaptive")
    p.add_argument("--regime",choices=REGIMES,default="ramp")
    p.add_argument("--scenario",choices=SCENARIOS,default="stable")
    p.add_argument("--seed",type=int,default=12122501)
    p.add_argument("--steps",type=int,default=1)
    p.add_argument("--compact",action="store_true",help="Omit the 7 × 7 substate grids")
    p.add_argument("--focus",action="store_true",help="Concentrate calibration on validated routes")
    p.add_argument("--parent-db",help="Read shared MNEMOS offers, not private state")
    a = p.parse_args()
    c = Config(a.fractals,a.topology,detailed=not a.compact,focus=a.focus)
    if a.steps<1:
        p.error("steps must be positive")
    with PersistentNetwork(a.db,c) as runner:
        experiment={"seed":a.seed,"regime":a.regime,"scenario":a.scenario}
        if runner.net.experiment is not None and runner.net.experiment != experiment:
            p.error("Database belongs to a different seed or environment")
        runner.net.experiment=experiment
        if a.parent_db:
            if Path(a.parent_db).resolve()==Path(a.db).resolve() or not Path(a.parent_db).is_file():
                p.error("Provide an existing separate parent database")
            with Memory(a.parent_db) as parent:
                runner.inherit(parent)
        for cycle in range(runner.net.cycle+1,min(CYCLES,runner.net.cycle+1+a.steps)):
            t = tension(a.regime,cycle)
            seed = a.seed+cycle*1009
            priority=runner.net.focus_routes()
            runner.net.teach(calibration_data(seed+11,c,TRAIN[cycle],t,a.scenario,cycle,priority),
                             calibration_data(seed+301,c,VERIFY,t,a.scenario,cycle,priority),
                             cycle,t,a.scenario)
            for j,case in enumerate(test_cases(seed+601,32,t,a.scenario,cycle)):
                runner.net.decide(case.goal,case.tape,"AB"[j%2])
            runner.persist()
        print(json.dumps(runner.net.report(),indent=2,ensure_ascii=False))


if __name__ == "__main__":
    main()
