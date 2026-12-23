"""NEXUS v0.7 — two independent embodied organisms, causal social exchange.

A common source is a computational field and a delayed message archive.
Two complete neural/endocrine organisms retain independent identities, memories,
sensor RNGs and ledgers. No physical or spiritual consciousness is measured.
"""
from __future__ import annotations

import argparse
import heapq
import json
import math
import random
from collections import Counter, deque
from dataclasses import asdict, dataclass, replace
from pathlib import Path
from statistics import mean

from atlas.worlds.guardian import GuardianOrganism, HISTORY, Packet
from atlas.worlds.integration import IntegrationConfig, REGIMES, World, score_records
from atlas.worlds.neural_dynamics import clamp

VERSION = "0.7.0"
IDS = ("A", "B")
ROUTES = {"isolated": (), "direct": ("direct",), "source": ("source",),
          "dual": ("direct", "source")}
EXCHANGE = ("anchor", "bundle", "adaptive")


@dataclass(frozen=True)
class DyadConfig:
    seed: int = 8_130_019
    steps: int = 120
    regime_a: str = "low"
    regime_b: str = "high"
    mode: str = "source"
    exchange: str = "bundle"
    same_world: bool = True
    local_cells: bool = True
    internal_peers: int = 0
    direct_delay: int = 1
    source_delay: int = 2
    loss: float = 0.
    source_cut: int | None = None
    invert_b: bool = False
    guard: bool = True

    def validate(self):
        if type(self.seed) is not int or not 0 <= self.seed < 2**31-2_000_000:
            raise ValueError("Invalid seed")
        if self.regime_a not in REGIMES or self.regime_b not in REGIMES:
            raise ValueError("Invalid regime")
        if self.mode not in ROUTES or self.exchange not in EXCHANGE:
            raise ValueError("Invalid exchange")
        if self.internal_peers not in (0,6):
            raise ValueError("Use zero or six internal proxy sensors")
        if any(type(x) is not bool for x in (self.same_world,self.local_cells,self.invert_b,self.guard)):
            raise ValueError("Invalid switch")
        if type(self.steps) is not int or not 60 <= self.steps <= 300:
            raise ValueError("Invalid duration")
        if not all(type(x) is int and 1 <= x < HISTORY for x in (self.direct_delay,self.source_delay)):
            raise ValueError("Invalid transport delay")
        if type(self.loss) not in (float,int) or not math.isfinite(self.loss) or not 0 <= self.loss <= 1:
            raise ValueError("Invalid loss")
        if self.source_cut is not None and (type(self.source_cut) is not int or not 1 <= self.source_cut < self.steps):
            raise ValueError("Invalid cut")


@dataclass(frozen=True)
class Experience:
    """A genuine sample bundle plus a non-evidential belief and request."""
    sender: str
    receiver: str
    domain: str
    tick: int
    measurements: tuple[Packet, ...]
    belief: float
    affect: float
    request: bool = False
    response: bool = False

    @property
    def identity(self):
        return self.sender,self.receiver,self.tick

    def validate(self):
        if self.sender not in IDS or self.receiver not in IDS or self.sender == self.receiver:
            raise ValueError("Invalid address")
        if not self.domain or type(self.tick) is not int or self.tick < 0:
            raise ValueError("Invalid message context")
        if not math.isfinite(self.belief) or not 0 <= self.belief <= 1:
            raise ValueError("Invalid belief")
        if not math.isfinite(self.affect):
            raise ValueError("Invalid state metadata")
        if type(self.request) is not bool or type(self.response) is not bool:
            raise ValueError("Invalid message flags")
        names={f"{self.sender}:sensory",*(f"{self.sender}:local_cell_{i}" for i in range(6))}
        if len(self.measurements)>7 or len({p.identity for p in self.measurements})!=len(self.measurements):
            raise ValueError("Invalid measurement bundle")
        for packet in self.measurements:
            packet.validate()
            if packet.origin not in names or packet.domain != self.domain or packet.tick != self.tick:
                raise ValueError("Leaked or relabelled provenance")


class ExchangeBus:
    """Bounded, addressed transport; direct and shared-source routes deduplicate.

    All messages are sent after both organisms step. Each route has >=1 tick
    latency. Beliefs and affect are available for interaction, never likelihoods.
    """
    def __init__(self,c):
        self.c=c
        self.pending={i:[] for i in IDS}
        self.archive=deque(maxlen=512)
        self.sent=deque(maxlen=512)
        self.seen={i:deque(maxlen=512) for i in IDS}
        self.seq=0
        self.count=Counter()
        self.rng={(route,who):random.Random(c.seed+870_019+1009*i+101*j)
                  for i,route in enumerate(("direct","source")) for j,who in enumerate(IDS)}

    def source_connected(self,tick):
        return self.c.source_cut is None or tick<self.c.source_cut

    def send(self,message,now):
        message.validate()
        if message.tick != now:
            raise ValueError("Noncausal message")
        if message.identity in self.sent:
            self.count["duplicate_publication"]+=1
            return
        self.sent.append(message.identity)
        self.count["authored"]+=1
        if message.request:
            self.count["requests_authored"]+=1
        if message.response:
            self.count["responses_authored"]+=1
        for route in ROUTES[self.c.mode]:
            if route=="source" and not self.source_connected(now):
                self.count["source_disconnected_send"]+=1
                continue
            if route=="source":
                self.archive.append(message)
                self.count["source_stored"]+=1
            self.count[f"{route}_transmissions"]+=1
            self.count["measurement_transmissions"]+=len(message.measurements)
            if self.rng[route,message.sender].random()<self.c.loss:
                self.count["lost"]+=1
                continue
            delay=self.c.direct_delay if route=="direct" else self.c.source_delay
            self.seq+=1
            heapq.heappush(self.pending[message.receiver],(now+delay,self.seq,route,message))
            if len(self.pending[message.receiver])>512:
                heapq.heappop(self.pending[message.receiver])
                self.count["overflow"]+=1

    def receive(self,receiver,now):
        inbox=[]
        queue=self.pending[receiver]
        while queue and queue[0][0]<=now:
            _,_,route,message=heapq.heappop(queue)
            if route=="source" and not self.source_connected(now):
                self.count["source_disconnected_receive"]+=1
                continue
            if now-message.tick >= HISTORY:
                self.count["expired"]+=1
                continue
            if message.identity in self.seen[receiver]:
                self.count["duplicate_delivery"]+=1
                continue
            self.seen[receiver].append(message.identity)
            self.count[f"{route}_delivered"]+=1
            self.count["delivered"]+=1
            self.count["measurements_delivered"]+=len(message.measurements)
            if message.request:
                self.count["requests_delivered"]+=1
            if message.response:
                self.count["responses_delivered"]+=1
            inbox.append(message)
        return inbox


class AgreementMonitor:
    """A conservative, label-free communication quality monitor.

    Compare raw historical anchor samples, not posterior opinions (which may
    already contain the sender's data). A disagreement can be ordinary noise.
    This monitor is not a proof of independence or trustworthy information.
    """
    def __init__(self,enabled=True):
        self.enabled=enabled
        self.window=deque(maxlen=32)
        self.trust=1.

    def observe(self,own,own_r,remote):
        expected=own_r*remote.reliability+(1-own_r)*(1-remote.reliability)
        self.window.append((float(own==remote.bit),expected))
        if not self.enabled or len(self.window)<12:
            return self.trust
        actual=mean(a for a,_ in self.window)
        expected=mean(e for _,e in self.window)
        # Only shrink evidence after a sizeable persistent disagreement.
        # No polarity inversion, since agreement cannot identify the true cause.
        if actual < expected-.16:
            self.trust=max(.0,self.trust-.22)
        elif actual > expected-.06:
            self.trust=min(1.,self.trust+.08)
        return self.trust


class SocialOrganism(GuardianOrganism):
    """A complete v0.6 organism with an explicitly addressed social interface."""
    def __init__(self,c,identity,domain,internal_peers,local_cells,guard):
        super().__init__(c,peer=bool(internal_peers),peers=6 if internal_peers else 1,local_cells=local_cells)
        self.identity=identity
        self.domain=domain
        self.partner="B" if identity=="A" else "A"
        self.guardian.allowed_origins.update({f"{self.partner}:sensory",
                               *(f"{self.partner}:local_cell_{i}" for i in range(6))})
        self.monitor=AgreementMonitor(guard)
        self.inbox=()
        self.experiences=deque(maxlen=128)
        self.raw_anchor={}
        self.domain_rejections=0
        self.quarantined=0
        self.imported=0
        self.last_request=-10
        self.last_partner_belief=None
        self.last_partner_affect=None

    def _external_packets(self):
        packets=[]
        for message in self.inbox:
            # Descriptive social memory, even across unrelated worlds.
            self.experiences.append(dict(sender=message.sender,tick=message.tick,
                                        belief=message.belief,affect=message.affect,domain=message.domain,
                                        request=message.request,response=message.response))
            self.last_partner_belief=message.belief
            self.last_partner_affect=message.affect
            if message.domain!=self.domain:
                self.domain_rejections+=len(message.measurements)
                continue
            anchor=next((p for p in message.measurements if p.origin==f"{self.partner}:sensory"),None)
            if anchor is not None and anchor.tick in self.raw_anchor:
                own,own_r=self.raw_anchor[anchor.tick]
                self.monitor.observe(own,own_r,anchor)
            for packet in message.measurements:
                if self.monitor.trust<=.05:
                    self.quarantined+=1
                    continue
                r=.5+(packet.reliability-.5)*self.monitor.trust
                # Semantic domain checked above; translate to internal namespace.
                packets.append(replace(packet,domain="world",reliability=clamp(r,.02,.98)))
                self.imported+=1
        return packets

    def step(self):
        row=super().step()
        tick=len(self.trace)-1
        self.raw_anchor[tick]=(row["observations"]["sensory"],self.reliability["sensory"])
        self.raw_anchor.pop(tick-HISTORY,None)
        row["social_trust"]=self.monitor.trust
        row["partner_belief"]=self.last_partner_belief
        row["partner_affect"]=self.last_partner_affect
        row["social_imports"]=self.imported
        row["social_quarantine"]=self.quarantined
        row["social_domain_rejected"]=self.domain_rejections
        return row

    def experience(self,row,exchange,invert=False):
        tick=len(self.trace)-1
        response=exchange=="adaptive" and any(m.request for m in self.inbox)
        request=exchange=="adaptive" and abs(row["forecasts"]["guardian"]-.5)<.22 and tick-self.last_request>=3
        if request:
            self.last_request=tick
        bit=row["observations"]["sensory"]
        packets=[Packet(f"{self.identity}:sensory",self.domain,tick,1-bit if invert else bit,self.reliability["sensory"])]
        if exchange=="bundle" or response:
            packets.extend(Packet(f"{self.identity}:{p.origin}",self.domain,tick,1-p.bit if invert else p.bit,p.reliability)
                           for p in self.last_local_measurements)
        return Experience(self.identity,self.partner,self.domain,tick,tuple(packets),
                          row["forecasts"]["guardian"],row["affect"],request,response)


class Dyad:
    """Two complete living-model instances in a synchronous controlled environment."""
    def __init__(self,c=DyadConfig()):
        c.validate()
        self.c=c
        self.bus=ExchangeBus(c)
        config_a=IntegrationConfig(seed=c.seed,steps=c.steps,regime=c.regime_a,
                                   latent_channel=c.regime_a=="injected_control")
        config_b=IntegrationConfig(seed=c.seed+1_700_021,steps=c.steps,regime=c.regime_b,
                                   latent_channel=c.regime_b=="injected_control")
        domain_a="shared" if c.same_world else "domain_A"
        domain_b="shared" if c.same_world else "domain_B"
        self.a=SocialOrganism(config_a,"A",domain_a,c.internal_peers,c.local_cells,c.guard)
        self.b=SocialOrganism(config_b,"B",domain_b,c.internal_peers,c.local_cells,c.guard)
        if c.same_world:
            # Separate world objects and ledgers, same deterministic target stream.
            # Neither partner's decisions or records can mutate the other.
            self.a.world=World(c.seed+601_009)
            self.b.world=World(c.seed+601_009)
        self.organisms={"A":self.a,"B":self.b}
        self.source=0.
        self.trace=[]

    def step(self,order=IDS):
        if len(order)!=2 or set(order)!=set(IDS):
            raise ValueError("Both identities must advance once")
        tick=len(self.trace)
        if tick>=self.c.steps:
            raise RuntimeError("Configured dyad complete")
        source_active="source" in ROUTES[self.c.mode] and self.bus.source_connected(tick)
        previous=self.source
        self.source=clamp(.8*previous+.2*mean(o.fields.source for o in self.organisms.values()),-1,1) if source_active else .8*previous
        # Freeze both inboxes and both source inputs before either organism advances.
        for identity,o in self.organisms.items():
            o.inbox=tuple(self.bus.receive(identity,tick))
            o.external_source=previous if source_active else None
        rows={}
        for identity in order:
            rows[identity]=self.organisms[identity].step()
        # Publish only after both bodies have advanced. No order-dependent leakage.
        if ROUTES[self.c.mode]:
            for identity in IDS:
                message=self.organisms[identity].experience(rows[identity],self.c.exchange,
                            invert=self.c.invert_b and identity=="B")
                self.bus.send(message,tick)
        self.trace.append(dict(tick=tick,t=rows["A"]["t"],a=rows["A"],b=rows["B"],source=self.source,
                               source_active=source_active,belief_gap=abs(rows["A"]["forecasts"]["guardian"]-rows["B"]["forecasts"]["guardian"]),
                               accepted=self.bus.count["delivered"],measurement_transmissions=self.bus.count["measurement_transmissions"]))
        return self.trace[-1]

    def run(self):
        while len(self.trace)<self.c.steps:
            self.step()
        return self.summary()

    def summary(self):
        metrics={name:score_records(o.trace,"guardian") for name,o in self.organisms.items() if o.trace}
        # Joint outcomes are evaluator-only, not an omniscient controller.
        same = [r for r in self.trace if r["a"]["target"]==r["b"]["target"]] if self.c.same_world else []
        joint = dict(both_correct=mean(r["a"]["action"]==r["a"]["target"] and
                                      r["b"]["action"]==r["b"]["target"] for r in same) if same else None,
                     both_act=mean(r["a"]["action"] is not None and r["b"]["action"] is not None for r in same) if same else None,
                     action_agreement=mean(r["a"]["action"]==r["b"]["action"] for r in same) if same else None)
        return dict(version=VERSION,config=asdict(self.c),metrics=metrics,
                    source=self.source,source_archive=len(self.bus.archive),transport=dict(self.bus.count),
                    social={name:dict(accepted=o.imported,quarantined=o.quarantined,domain_rejections=o.domain_rejections,
                                      memories=len(o.experiences),trust=o.monitor.trust) for name,o in self.organisms.items()},
                    organism_states={name:dict(neural_populations=len(o.aggregate.organism.activity),
                                              principal_states=o.aggregate.lattice.n,cord_states=sum(cell.n for cell in o.fields.cells),
                                              material_residual=o.world.reserve+o.world.visible-100,
                                              energy_residual=o.aggregate.organism.summary()["energy_ledger"]["residual"])
                                     for name,o in self.organisms.items()},
                    coordination=dict(mean_belief_gap=mean(r["belief_gap"] for r in self.trace) if self.trace else None,**joint),
                    trace=self.trace,external_validation=False,subjective_experience_measure=None)


# All configurations within a scenario use identical seed, local measurements,
# hidden target streams and internal hardware. Only the exchange is intervened on.
SCENARIOS={
    "asymmetric":dict(regime_a="low",regime_b="high"),
    "ramp":dict(regime_a="ramp",regime_b="ramp"),
    "high":dict(regime_a="high",regime_b="high"),
    "unrelated":dict(regime_a="low",regime_b="high",same_world=False),
    "inversion":dict(regime_a="medium",regime_b="low",invert_b=True),
    "cut":dict(regime_a="medium",regime_b="high",source_cut=60,loss=.15),
}
VARIANTS={
    "isolated":dict(mode="isolated"),
    "direct":dict(mode="direct"),
    "source":dict(mode="source"),
    "dual":dict(mode="dual"),
    "adaptive":dict(mode="source",exchange="adaptive"),
    "unguarded":dict(mode="source",guard=False),
}


def summarize_samples(samples):
    summary={}
    for scenario in SCENARIOS:
        summary[scenario]={}
        variants=sorted({r["variant"] for r in samples if r["scenario"]==scenario})
        isolated={r["seed"]:r for r in samples if r["scenario"]==scenario and r["variant"]=="isolated"}
        for variant in variants:
            g=[r for r in samples if r["scenario"]==scenario and r["variant"]==variant]
            paired={}
            for who in IDS:
                diffs=[isolated[r["seed"]]["metrics"][who]["brier"]-r["metrics"][who]["brier"] for r in g]
                rng=random.Random(59123)
                draws=sorted(mean(rng.choices(diffs,k=len(diffs))) for _ in range(1000))
                paired[who]=dict(mean_improvement=mean(diffs),win_count=sum(x>0 for x in diffs),
                                 seeds=len(diffs),seed_bootstrap_95=[draws[25],draws[974]])
            summary[scenario][variant]=dict(
                brier={who:mean(r["metrics"][who]["brier"] for r in g) for who in IDS},
                accuracy={who:mean(r["metrics"][who]["accuracy"] for r in g) for who in IDS},
                cost={who:mean(r["metrics"][who]["decision_cost"] for r in g) for who in IDS},
                trust={who:mean(r["social"][who]["trust"] for r in g) for who in IDS},
                mean_belief_gap=mean(r["coordination"]["mean_belief_gap"] for r in g),
                measurements=mean(r["transport"].get("measurement_transmissions",0) for r in g),
                replies=mean(r["transport"].get("responses_delivered",0) for r in g),
                domain_rejections=sum(r["social"][who]["domain_rejections"] for r in g for who in IDS),
                paired=paired)
    return summary


def benchmark(repeats=8):
    if type(repeats) is not int or not 1 <= repeats <= 32:
        raise ValueError("Invalid seed count")
    samples=[]
    for i in range(repeats):
        seed=8_130_019+1_027*i
        for scenario,options in SCENARIOS.items():
            modes=("isolated","source") if scenario=="unrelated" else (
                ("isolated","source","unguarded") if scenario=="inversion" else
                ("isolated","source","dual") if scenario=="cut" else
                ("isolated","direct","source","dual","adaptive"))
            for variant in modes:
                model=Dyad(DyadConfig(seed=seed,**options,**VARIANTS[variant]))
                run=model.run()
                samples.append(dict(seed=seed,scenario=scenario,variant=variant,
                                    metrics=run["metrics"],transport=run["transport"],social=run["social"],
                                    coordination=run["coordination"],organism_states=run["organism_states"]))
    summary=summarize_samples(samples)
    return dict(version=VERSION,repeats=repeats,runs=len(samples),organism_ticks=len(samples)*120*2,
                summary=summary,samples=samples,external_validation=False,
                comparison="paired local evidence and target streams; inter-agent exchange adds access to partner's independent raw measurements; no ground truth or posterior echo")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--benchmark",action="store_true")
    parser.add_argument("--repeats",type=int,default=8)
    parser.add_argument("--mode",choices=ROUTES,default="source")
    parser.add_argument("--exchange",choices=EXCHANGE,default="bundle")
    parser.add_argument("--regime-a",choices=REGIMES,default="low")
    parser.add_argument("--regime-b",choices=REGIMES,default="high")
    parser.add_argument("--full",action="store_true",help="Six internal proxy sensors/aggregate cords per complete organism.")
    parser.add_argument("--different-worlds",action="store_true")
    parser.add_argument("--output",type=Path)
    args=parser.parse_args()
    result=benchmark(args.repeats) if args.benchmark else Dyad(DyadConfig(mode=args.mode,exchange=args.exchange,
           regime_a=args.regime_a,regime_b=args.regime_b,internal_peers=6 if args.full else 0,
           same_world=not args.different_worlds)).run()
    encoded=json.dumps(result,ensure_ascii=False,allow_nan=False,separators=(",",":"))
    if args.output:
        args.output.write_text(encoded+"\n",encoding="utf-8")
    else:
        print(encoded)


if __name__=="__main__":
    main()
