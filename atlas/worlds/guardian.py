"""NEXUS v0.6: cellular evidence agents, causal cords and shared information source.

The source, cords and bodies are computational constructs. No quantum signaling,
physical wormhole, divine entity, consciousness or afterlife is measured here.
"""
from __future__ import annotations

import argparse
import itertools
import json
import math
import random
from collections import Counter, deque
from dataclasses import dataclass
from pathlib import Path
from statistics import mean

from atlas.worlds.integration import (
    CHANNELS, PERSISTENCE, REGIMES, IntegrationConfig, IntegratedOrganism,
    FusionMemory, bit, rates, score_records, simulate,
)
from atlas.worlds.neural_dynamics import clamp

VERSION = "0.6.0"
# Four joint polarity states for electrical/optical channels; target is separate.
POLARITIES = tuple(itertools.product((0, 1), repeat=2))
STATES = tuple((h, x) for h in POLARITIES for x in (0, 1))
FLIP_PRIOR = .12
HAZARD = .004
DELAY = 2
MEASURE_COST = .22
HISTORY = 8


@dataclass(frozen=True)
class EvidenceCell:
    """Encodes a measured bit with provenance, never the hidden truth."""
    name: str

    def likelihood(self, observed, truth_candidate, reliability, inverted=False):
        if observed is None:
            return 1.
        r = clamp(reliability, .02, .98)
        if inverted:
            r = 1-r
        return r if observed == truth_candidate else 1-r


CELLS = {name: EvidenceCell(name) for name in CHANNELS}


@dataclass(frozen=True)
class Packet:
    origin: str
    domain: str
    tick: int
    bit: int
    reliability: float

    def validate(self):
        if not self.origin or not self.domain or type(self.tick) is not int or self.tick < 0:
            raise ValueError("Invalid provenance")
        if type(self.bit) is not int or self.bit not in (0, 1) or not .02 <= self.reliability <= .98:
            raise ValueError("Invalid packet measurement")

    @property
    def identity(self):
        return self.origin, self.domain, self.tick


class SourceBus:
    """A bounded source/archive; storage is information, retrieval is communication.

    Only explicit, delayed, same-domain independent sensor packets are eligible
    for inference. The bus has no target variable and no instantaneous delivery.
    """
    def __init__(self, delay=DELAY, capacity=256):
        if type(delay) is not int or not 1 <= delay <= HISTORY-1 or capacity < 1:
            raise ValueError("Invalid source constraints")
        self.delay = delay
        self.archive = deque(maxlen=capacity)
        self.pending = deque()
        self.seen = set()
        self.count = Counter()

    def publish(self, packet, now):
        packet.validate()
        if packet.tick != now:
            raise ValueError("Cannot publish a packet from before or after this tick")
        if packet.identity in self.seen:
            self.count["duplicate"] += 1
            return False
        # At most one accepted packet per sender/domain/tick. Bound memory.
        if len(self.archive) == self.archive.maxlen:
            self.seen.discard(self.archive[0].identity)
        self.archive.append(packet)
        self.seen.add(packet.identity)
        self.pending.append((now+self.delay, packet))
        if len(self.pending) > self.archive.maxlen:
            self.pending.popleft()
            self.count["overflow"] += 1
        self.count["stored"] += 1
        return True

    def receive(self, now, domain, connected=True):
        received = []
        while self.pending and self.pending[0][0] <= now:
            _, packet = self.pending.popleft()
            if now-packet.tick >= HISTORY or packet.domain != domain or not connected:
                self.count["rejected"] += 1
                continue
            received.append(packet)
            self.count["activated"] += 1
        return received


def peer_origin(index):
    return "independent_peer" if index == 0 else f"independent_peer_{index}"


def initial_joint(common_fault=False):
    if common_fault:
        mass = {(0,0):.84,(0,1):.04,(1,0):.04,(1,1):.08}
        return [.5*mass[h] for h,_ in STATES]
    return [(.5 * math.prod(FLIP_PRIOR if sign else 1-FLIP_PRIOR for sign in h))
            for h, _ in STATES]


def transition_matrix(hazard):
    return [[(PERSISTENCE if old_x == x else 1-PERSISTENCE) *
             math.prod((1-hazard) if a == b else hazard for a,b in zip(old_h,h,strict=True))
             for h,x in STATES] for old_h,old_x in STATES]


TRANSITION = transition_matrix(HAZARD)


def normalize(weights):
    total = sum(weights)
    if not math.isfinite(total) or total <= 0:
        raise ArithmeticError("Invalid evidence mass")
    return [w/total for w in weights]


class GuardianFilter:
    """Joint target/polarity filter, with fixed-lag replay of independent packets.

    Neither regime labels nor test targets determine polarity. The prior is
    symmetric across targets; the polarity prior prefers calibrated sensors.
    """
    def __init__(self, domain="world", shared=False, temporal=True, guard=True,
                 common_fault=False, peers=1):
        self.domain, self.shared, self.temporal, self.guard = domain, shared, temporal, guard
        self.joint = initial_joint(common_fault)
        self.allowed_origins = {peer_origin(i) for i in range(peers)}
        if not guard:
            self.joint = [(.5 if h == (0,0) else 0.) for h,_ in STATES]
        self.history = deque(maxlen=HISTORY)
        self.tick = -1
        self.rejected = 0
        self.accepted = 0
        self.polarity = {}

    def _forward(self, prior, frame):
        # Temporal transition or independent target prior; h evolves slowly.
        if self.guard:
            pri = [sum(prior[i]*TRANSITION[i][j] for i in range(8)) for j in range(8)]
        else:
            p = sum(prior[i] for i,(_,x) in enumerate(STATES) if x == 1)
            p = (1-PERSISTENCE)+(2*PERSISTENCE-1)*p if self.temporal else .5
            pri = [((p if x else 1-p) if h == (0,0) else 0.) for h,x in STATES]
        if not self.temporal:
            for j in range(0,8,2):
                pri[j] = pri[j+1] = .5*(pri[j]+pri[j+1])
        observation, reliability, peer = frame["observation"], frame["reliability"], frame["peer"]
        weights = []
        for j,(h,x) in enumerate(STATES):
            like = 1.
            for key,value in observation.items():
                if value is None or (self.shared and key == "optical" and observation.get("electrical") is not None):
                    continue
                inverted = h[0] if key == "electrical" else h[1] if key == "optical" else False
                like *= CELLS[key].likelihood(value,x,reliability[key],inverted)
            for packet in peer.values():
                like *= CELLS["sensory"].likelihood(packet.bit,x,packet.reliability)
            weights.append(pri[j]*like)
        return normalize(weights)

    def update(self, observation, reliability, packets=(), local_measurements=()):
        self.tick += 1
        # Snapshot of joint distribution before the frame: replay only causal
        # history affected by packets. Never add a delayed bit as fresh evidence.
        frame = dict(tick=self.tick, prior=self.joint[:], observation=dict(observation),
                     reliability=dict(reliability), peer={})
        # Current local measurements are ordinary independent sensors, not
        # zero-delay messages from the source; accept only explicit local IDs.
        for packet in local_measurements:
            packet.validate()
            if (packet.domain != self.domain or packet.tick != self.tick
                    or packet.origin not in {f"local_cell_{j}" for j in range(6)}
                    or packet.identity in frame["peer"]):
                self.rejected += 1
                continue
            frame["peer"][packet.identity] = packet
        self.history.append(frame)
        earliest = self.tick
        for packet in packets:
            packet.validate()
            found = next((f for f in self.history if f["tick"] == packet.tick), None)
            if (packet.domain != self.domain or packet.tick >= self.tick or found is None
                    or packet.origin not in self.allowed_origins or packet.identity in found["peer"]):
                self.rejected += 1
                continue
            found["peer"][packet.identity] = packet
            earliest = min(earliest, packet.tick)
            self.accepted += 1
        for frame in self.history:
            if frame["tick"] < earliest:
                continue
            if frame["tick"] == earliest:
                self.joint = frame["prior"][:]
            frame["prior"] = self.joint[:]
            self.joint = self._forward(self.joint, frame)
        self.polarity = {name: sum(self.joint[j] for j,(h,_) in enumerate(STATES) if h[k])
                         for k,name in enumerate(("electrical","optical"))}
        return sum(w for w,(_,x) in zip(self.joint,STATES,strict=True) if x)


class CordNetwork:
    """All body/level/sublevel agents linked through a sparse silver tree and gold
    links to a shared scalar source. Synchronous, one-tick delayed dynamics.
    No hidden truth, physical distance, wormhole or supernatural channel.
    """
    def __init__(self, shape=(7,7,7), silver=.20, gold=.12):
        if len(shape) != 3 or any(type(n) is not int or not 3 <= n <= 9 for n in shape):
            raise ValueError("Invalid aggregate shape")
        if not all(math.isfinite(x) and 0 <= x <= .4 for x in (silver,gold)):
            raise ValueError("Invalid coupling")
        self.shape, self.silver, self.gold = shape, silver, gold
        bodies,levels,sublevels = shape
        self.n = bodies*levels*sublevels
        self.state = [0.]*self.n
        self.roots = [i*levels*sublevels for i in range(bodies)]
        self.source = 0.
        self.tick = 0
        self.links = [[] for _ in self.state]
        for i,j,k in itertools.product(range(bodies),range(levels),range(sublevels)):
            ix=(i*levels+j)*sublevels+k
            # Hierarchical tree: sublevels -> level -> body -> adjacent body.
            parent = ix-1 if k else ix-sublevels if j else ix-levels*sublevels if i else None
            if parent is not None:
                self.links[ix].append(parent)
                self.links[parent].append(ix)

    def step(self, local, physical_connected=True, gold_connected=True, external_source=None):
        if len(local) != self.n or any(not math.isfinite(v) or not -1 <= v <= 1 for v in local):
            raise ValueError("Invalid cellular input")
        old, source = self.state, self.source if external_source is None else external_source
        width = self.shape[1]*self.shape[2]
        roots = self.roots if physical_connected else self.roots[1:]
        # Source is a common memory accumulator, not an independent sensor.
        active_gold = self.gold if gold_connected else 0.
        self.source = clamp(.8*source + .2*mean(old[j] for j in roots),-1,1) if gold_connected else .8*source
        next_state = []
        for j, neighbours in enumerate(self.links):
            # Cutting the physical branch prevents cross-boundary transfer and
            # external physical input; its stored dynamics may decay.
            allowed = [k for k in neighbours if physical_connected or (j<width)==(k<width)]
            near = mean(old[k] for k in allowed) if allowed else 0.
            local_drive = local[j] if physical_connected or j>=width else 0.
            gold_drive = active_gold*source if j in roots else 0.
            next_state.append(clamp(.55*old[j]+.25*local_drive+self.silver*near+gold_drive,-1,1))
        self.state = next_state
        self.tick += 1
        return self.source


class FractalField:
    """Independent aggregate lattices share one previous-tick virtual source.

    An impulse may propagate to another aggregate only through enabled gold
    links after finite delay. Broadcast state is never counted as new evidence.
    """
    def __init__(self, count=7, shape=(7,7,7), silver=.20, gold=.12):
        if type(count) is not int or not 1 <= count <= 7:
            raise ValueError("Invalid fractal count")
        self.cells = [CordNetwork(shape,silver,gold) for _ in range(count)]
        self.source = 0.
        self.tick = 0

    def step(self, drives, connected=True, external_source=None):
        if len(drives) != len(self.cells):
            raise ValueError("Missing fractal input")
        previous = self.source
        # Only previous-tick gateway states enter the source.
        values = [cell.state[j] for cell in self.cells for j in cell.roots
                  if connected or j!=0]
        self.source = clamp(.80*previous+.20*mean(values),-1,1) if connected else .80*previous
        # A higher-order source can modulate the cord state, never its likelihood.
        influence = previous if external_source is None else clamp(.5*previous+.5*external_source,-1,1)
        for cell,drive in zip(self.cells,drives,strict=True):
            cell.step(drive,physical_connected=connected,gold_connected=connected,external_source=influence)
        self.tick += 1
        return self.source


def decision_cost(rows, mode, threshold):
    values = []
    coverage = 0
    mistakes = 0
    for row in rows:
        p = row["forecasts"][mode]
        chosen = 1 if p >= threshold else 0 if p <= 1-threshold else None
        coverage += chosen is not None
        mistakes += chosen is not None and chosen != row["target"]
        values.append(MEASURE_COST if chosen is None else float(chosen != row["target"]))
    return dict(cost=mean(values),coverage=coverage/len(rows),mistakes=mistakes,
                selective_error=mistakes/coverage if coverage else None)


def lower_bound_error(reliability, shared=False):
    """Bayes error with even the previous hidden target given to an oracle.

    Independent noisy bit flips and known sensor polarity; all observation
    outcomes overlap. A real causal estimator has no better information.
    """
    r = [value for key,value in reliability.items() if not(shared and key == "optical")]
    result = 0.
    for y in itertools.product((0,1),repeat=len(r)):
        likelihood = [math.prod(q if o==x else 1-q for o,q in zip(y,r,strict=True)) for x in (0,1)]
        result += min(PERSISTENCE*likelihood[0],(1-PERSISTENCE)*likelihood[1])
    return result


def bell_control():
    """Analytic CHSH reference probabilities, not a simulated quantum device.

    Correlations violate the classical local CHSH bound while each marginal
    is unchanged by the other setting. No message is inferred from them.
    """
    settings = {}
    for x,y in itertools.product((0,1),repeat=2):
        corr = (-1 if x==y==1 else 1)/math.sqrt(2)
        p = {(a,b):(1+a*b*corr)/4 for a,b in itertools.product((-1,1),repeat=2)}
        settings[f"{x}{y}"] = {"correlation":corr,"marginal_a_plus":sum(v for (a,_),v in p.items() if a==1),
                               "marginal_b_plus":sum(v for (_,b),v in p.items() if b==1),
                               "mass":sum(p.values())}
    chsh = sum((1 if key!="11" else -1)*v["correlation"] for key,v in settings.items())
    return dict(settings=settings,chsh=chsh,no_signalling=all(
        abs(v["marginal_a_plus"]-.5)<1e-12 and abs(v["marginal_b_plus"]-.5)<1e-12
        for v in settings.values()),experimental_measurement=False)


def exact_oracle_bound(regime, local_count=0):
    """Exact model-based lower bound, known rates/polarity and previous target."""
    if not 0 <= local_count <= 6:
        raise ValueError("Invalid local sensor count")
    if regime == "ramp":
        return mean(exact_oracle_bound(phase,local_count) for phase in ("low","medium","high"))
    r = dict(zip(("sensory","electrical","optical"),rates(regime),strict=True))
    if regime == "shared_artifact":
        r["electrical"] = r.pop("optical")
    if regime == "injected_control":
        r["latent"] = .83
    r.update({f"cell_{i}":r["sensory"] for i in range(local_count)})
    return lower_bound_error(r)


class GuardianOrganism(IntegratedOrganism):
    """Live v0.5 organism plus guardian controller and delayed cellular source."""
    def __init__(self, config=IntegrationConfig(), network=True, peer=False, same_domain=True,
                 cut_tick=None, peers=1, local_cells=False):
        super().__init__(config)
        if type(peers) is not int or not 1 <= peers <= 6:
            raise ValueError("Invalid peer count")
        self.peer_count = peers if peer else 0
        self.local_cells = local_cells
        self.local_rng = [random.Random(config.seed+1110001+13007*i) for i in range(6)]
        self.guardian = GuardianFilter(shared=config.regime=="shared_artifact",peers=self.peer_count,
                                       common_fault=self.peer_count==6 or local_cells)
        self.fields = FractalField(self.peer_count+1,(config.bodies,config.levels,config.sublevels),
                                   silver=.20 if network else 0.,gold=.12 if network else 0.)
        self.cords = self.fields.cells[0]
        self.bus = SourceBus()
        self.peer = peer
        self.same_domain = same_domain
        self.cut_tick = cut_tick
        self.peer_rng = [random.Random(config.seed+810001+10007*i) for i in range(self.peer_count)]
        self.peer_world_rng = random.Random(config.seed+910001)
        self.guardian_trace = []
        self.peer_bits = []
        self.last_local_measurements = ()
        self.external_source = None

    def _external_packets(self):
        return ()

    def _control_posterior(self, forecasts, observations):
        tick = len(self.trace)
        connected = self.cut_tick is None or tick < self.cut_tick
        if self.peer:
            # Independent noisy measurement of shared simulated environment,
            # or unrelated domain control; hidden truth stays in sensor factory.
            physical_target = self.world.target if self.same_domain else self.peer_world_rng.randrange(2)
            self.peer_bits = [bit(rng,physical_target,.78) for rng in self.peer_rng]
            for i,value in enumerate(self.peer_bits):
                self.bus.publish(Packet(peer_origin(i),"world" if self.same_domain else "unrelated",
                                        tick,value,.78),tick)
        packets = self.bus.receive(tick,"world",connected)
        local = []
        if self.local_cells:
            sensor_rate = rates(self.phase)[0]
            local = [Packet(f"local_cell_{i}","world",tick,bit(rng,self.world.target,sensor_rate),
                            self.reliability["sensory"]) for i,rng in enumerate(self.local_rng)]
        self.last_local_measurements = tuple(local)
        p = self.guardian.update(observations,self.reliability,
                                 [*packets,*self._external_packets()],local)
        forecasts["guardian"] = p
        return p

    def step(self):
        row = super().step()
        tick = len(self.trace)-1
        connected = self.cut_tick is None or tick < self.cut_tick
        drives = [self.aggregate.lattice.state]
        for value in self.peer_bits:
            local = [0.]*self.cords.n
            local[0] = (2*value-1)*.4
            drives.append(local)
        source = self.fields.step(drives,connected=connected,external_source=self.external_source)
        row["guardian_polarity"] = dict(self.guardian.polarity)
        row["source_state"] = source
        row["cord_state"] = [self.cords.state[j] for j in self.cords.roots]
        row["physical_link_connected"] = connected
        row["accepted_packets"] = self.guardian.accepted
        self.guardian_trace.append(row)
        return row


def replay(config, baseline, peer=False, same_domain=True, peers=1, common_fault=False, local_cells=False):
    """Fair paired benchmark: replay the same local observations, add peer only
    in its separately labeled extra-information experiment."""
    robust = GuardianFilter(shared=config.regime=="shared_artifact",peers=peers,common_fault=common_fault)
    instantaneous = GuardianFilter(shared=config.regime=="shared_artifact",temporal=False,common_fault=common_fault)
    sensor_memory = FusionMemory("memory",{"sensory":.8},config.regime)
    bus = SourceBus()
    peer_rng = [random.Random(config.seed+810001+10007*i) for i in range(peers)]
    unrelated_rng = random.Random(config.seed+910001)
    local_rng = [random.Random(config.seed+1110001+13007*i) for i in range(6)]
    rows = []
    for tick,old in enumerate(baseline["trace"]):
        phase = old["phase"]
        reliability = baseline["phase_calibrations"].get(phase,baseline["calibrated_reliability"])
        o = old["observations"]
        if peer:
            target = old["target"] if same_domain else unrelated_rng.randrange(2)
            for i,rng in enumerate(peer_rng):
                bus.publish(Packet(peer_origin(i),"world" if same_domain else "unrelated",
                                   tick,bit(rng,target,.78),.78),tick)
        local = []
        if local_cells:
            local = [Packet(f"local_cell_{i}","world",tick,bit(rng,old["target"],rates(phase)[0]),
                            reliability["sensory"]) for i,rng in enumerate(local_rng)]
        p = robust.update(o,reliability,bus.receive(tick,"world"),local)
        instant = instantaneous.update(o,reliability,local_measurements=local)
        sensor_memory.reliability = {"sensory":reliability["sensory"]}
        anchor = sensor_memory.update({"sensory":o["sensory"]})
        row = dict(target=old["target"],forecasts=dict(old["forecasts"],guardian=p,
                   guardian_instant=instant,anchor_memory=anchor))
        rows.append(row)
    return rows,dict(polarity=robust.polarity,accepted=robust.accepted,source=dict(bus.count))


def paired_metrics(config, baseline):
    rows, stats = replay(config,baseline)
    peer_rows, peer_stats = replay(config,baseline,peer=True)
    common_rows, common_stats = replay(config,baseline,common_fault=True)
    fractal_rows, fractal_stats = replay(config,baseline,peer=True,peers=6,common_fault=True)
    cellular_rows, cellular_stats = replay(config,baseline,peer=True,peers=6,common_fault=True,local_cells=True)
    modes = ("sensory","naive","adaptive","memory","embodied","guardian","guardian_instant","anchor_memory")
    met = {mode:score_records(rows,mode) for mode in modes}
    met["guardian_peer"] = score_records(peer_rows,"guardian")
    met["guardian_common"] = score_records(common_rows,"guardian")
    met["guardian_fractal7"] = score_records(fractal_rows,"guardian")
    met["guardian_cellular"] = score_records(cellular_rows,"guardian")
    met["guardian_cellular_instant"] = score_records(cellular_rows,"guardian_instant")
    policy = decision_cost(rows,"guardian",.78)
    fractal_policy = decision_cost(fractal_rows,"guardian",.78)
    cellular_policy = decision_cost(cellular_rows,"guardian",.78)
    return met,policy,dict(stats=stats,peer=peer_stats,common=common_stats,fractal=fractal_stats,
                           fractal_policy=fractal_policy,cellular=cellular_stats,cellular_policy=cellular_policy)


def benchmark(repeats=16, holdout=16):
    if not 1 <= repeats <= 32 or not 1 <= holdout <= 32:
        raise ValueError("Invalid number of seeds")
    archived = json.loads((Path(__file__).resolve().parents[2]/"docs/research/integration-benchmark-v0.5.json").read_text())
    historical = {(r["seed"],r["regime"],r["criterion"]):r["met"] for r in archived["criteria_results"]}
    comparisons, samples, audits = [],[],[]
    for split, seeds in (("historical",[50923+719*i for i in range(repeats)]),
                         ("unseen",[3700003+929*i for i in range(holdout)])):
        for seed in seeds:
            for regime in REGIMES:
                c = IntegrationConfig(seed=seed,regime=regime,latent_channel=regime=="injected_control")
                base = simulate(c)
                m,policy,stats = paired_metrics(c,base)
                sample = dict(split=split,seed=seed,regime=regime,metrics=m,policy=policy,**stats)
                samples.append(sample)
                predicates = {
                    "adaptive_vs_naive_brier":(m["adaptive"]["brier"]<m["naive"]["brier"],
                                               m["guardian_instant"]["brier"]<m["naive"]["brier"]),
                    "memory_vs_adaptive_brier":(m["memory"]["brier"]<m["adaptive"]["brier"],
                                                m["guardian"]["brier"]<m["adaptive"]["brier"]),
                    "embodied_vs_memory_brier":(m["embodied"]["brier"]<m["memory"]["brier"],
                                               m["guardian"]["brier"]<m["memory"]["brier"]),
                    "embodied_vs_sensory_cost":(m["embodied"]["decision_cost"]<m["sensory"]["decision_cost"],
                                               m["guardian"]["decision_cost"]<m["sensory"]["decision_cost"]),
                }
                extra = {
                    "adaptive_vs_naive_brier":m["guardian_instant"]["brier"]<m["naive"]["brier"],
                    "memory_vs_adaptive_brier":m["guardian_fractal7"]["brier"]<m["adaptive"]["brier"],
                    "embodied_vs_memory_brier":m["guardian_fractal7"]["brier"]<m["memory"]["brier"],
                    "embodied_vs_sensory_cost":m["guardian_fractal7"]["decision_cost"]<m["sensory"]["decision_cost"],
                }
                cellular = {
                    "adaptive_vs_naive_brier":m["guardian_cellular_instant"]["brier"]<m["naive"]["brier"],
                    "memory_vs_adaptive_brier":m["guardian_cellular"]["brier"]<m["adaptive"]["brier"],
                    "embodied_vs_memory_brier":m["guardian_cellular"]["brier"]<m["memory"]["brier"],
                    "embodied_vs_sensory_cost":m["guardian_cellular"]["decision_cost"]<m["sensory"]["decision_cost"],
                }
                for criterion,(old,new) in predicates.items():
                    if split=="historical" and historical.get((seed,regime,criterion)) != old:
                        raise AssertionError("Historical benchmark drift")
                    comparisons.append(dict(split=split,seed=seed,regime=regime,criterion=criterion,
                                            old=old,new=new,extra_source=extra[criterion],cellular=cellular[criterion]))
                audits.append(dict(split=split,seed=seed,regime=regime,
                     oracle_bound=lower_bound_error(base["calibrated_reliability"],regime=="shared_artifact")))
    summary = {}
    for split in ("historical","unseen"):
        group = [r for r in comparisons if r["split"]==split]
        rows = [r for r in samples if r["split"]==split]
        summary[split] = dict(comparisons=len(group),old_met=sum(r["old"] for r in group),
                              new_met=sum(r["new"] for r in group),
                              recovered=sum(not r["old"] and r["new"] for r in group),
                              regressed=sum(r["old"] and not r["new"] for r in group),
                              extra_met=sum(r["extra_source"] for r in group),
                              extra_recovered=sum(not r["old"] and r["extra_source"] for r in group),
                              extra_regressed=sum(r["old"] and not r["extra_source"] for r in group),
                              cellular_met=sum(r["cellular"] for r in group),
                              cellular_recovered=sum(not r["old"] and r["cellular"] for r in group),
                              cellular_regressed=sum(r["old"] and not r["cellular"] for r in group),regimes={})
        for regime in REGIMES:
            g=[r for r in rows if r["regime"]==regime]
            summary[split]["regimes"][regime] = dict(
                brier={mode:mean(r["metrics"][mode]["brier"] for r in g) for mode in g[0]["metrics"]},
                cost={mode:mean(r["metrics"][mode]["decision_cost"] for r in g) for mode in g[0]["metrics"]},
                optimized_cost=mean(r["policy"]["cost"] for r in g),
                optimized_coverage=mean(r["policy"]["coverage"] for r in g),
                fractal_cost=mean(r["fractal_policy"]["cost"] for r in g),
                fractal_coverage=mean(r["fractal_policy"]["coverage"] for r in g),
                cellular_cost=mean(r["cellular_policy"]["cost"] for r in g),
                cellular_coverage=mean(r["cellular_policy"]["coverage"] for r in g),
                cellular_mistakes=sum(r["cellular_policy"]["mistakes"] for r in g),
                oracle_bound=mean(r["oracle_bound"] for r in audits if r["split"]==split and r["regime"]==regime))
    return dict(version=VERSION,summary=summary,comparisons=comparisons,samples=samples,
                oracle_bounds=audits,known_rate_oracle_minimum_error={regime:{
                    "base":exact_oracle_bound(regime),"local6":exact_oracle_bound(regime,6)} for regime in REGIMES},
                external_validation=False,bell_reference=bell_control(),
                controls=dict(peer="extra independent noisy sensor, delayed; not equivalent input",
                              source="virtual bounded memory, no supernatural assertion",
                              cellular="six additional current local sensors plus six delayed independent peers"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--benchmark",action="store_true")
    parser.add_argument("--repeats",type=int,default=16)
    parser.add_argument("--holdout",type=int,default=16)
    parser.add_argument("--regime",choices=REGIMES,default="medium")
    parser.add_argument("--peer",action="store_true")
    parser.add_argument("--peers",type=int,default=1)
    parser.add_argument("--local-cells",action="store_true")
    parser.add_argument("--seed",type=int,default=50923)
    parser.add_argument("--output",type=Path)
    args=parser.parse_args()
    if args.benchmark:
        result=benchmark(args.repeats,args.holdout)
    else:
        model=GuardianOrganism(IntegrationConfig(seed=args.seed,regime=args.regime,
                               latent_channel=args.regime=="injected_control"),peer=args.peer,peers=args.peers,local_cells=args.local_cells)
        result=model.run()
        result["guardian_metrics"]=score_records(model.trace,"guardian")
        result["source"]=dict(value=model.fields.source,stats=dict(model.bus.count),fractals=len(model.fields.cells))
    encoded=json.dumps(result,ensure_ascii=False,allow_nan=False,separators=(",",":"))
    if args.output:
        args.output.write_text(encoded+"\n",encoding="utf-8")
    else:
        print(encoded)


if __name__ == "__main__":
    main()
