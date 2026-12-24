"""NEXUS v0.9: longitudinal, constructive, reciprocal skill revision.

Synthetic observers with independent records and delayed, addressed dialogue.
Affective readouts are computational states, not subjective experiences.
"""
from __future__ import annotations

import argparse
import heapq
import json
import math
from collections import Counter, deque
from dataclasses import asdict, dataclass, replace
from pathlib import Path
from statistics import mean

from atlas.worlds.dyad import IDS
from atlas.worlds.integration import score_records
from atlas.worlds.learning import (
    GENERIC, SENSORS, TASK_RATES, TASKS, LearningOrganism, Skill, digest, filter_records,
)

VERSION = "0.9.0"
SCENARIOS = ("stable", "drift", "mismatch", "corrupted")
POLICIES = ("local", "blind", "relational")
SPECIALIZE, PRACTICE, OWN_VERIFY, VERIFY, REFLECT, TEST, OWN_TEST = 48, 12, 24, 36, 3, 40, 24
ROUND_TICKS = SPECIALIZE + PRACTICE + OWN_VERIFY + VERIFY + REFLECT + TEST + OWN_TEST
MARGIN = .001
LOG_TOL = .005
WINDOW = 48


def blend(local, remote, weight):
    return tuple((1-weight)*a+weight*b for a,b in zip(local,remote,strict=True))


def improves(candidate, baseline):
    return candidate["brier"] < baseline["brier"]-MARGIN and candidate["log_loss"] <= baseline["log_loss"]+LOG_TOL


@dataclass(frozen=True)
class InternalObservation:
    attention: float
    affect: float
    uncertainty: float

    def validate(self):
        if not all(math.isfinite(x) for x in (self.attention,self.affect,self.uncertainty)):
            raise ValueError("Invalid internal observation")
        if not 0 <= self.uncertainty <= 1:
            raise ValueError("Invalid uncertainty")

    @classmethod
    def from_row(cls,row):
        return cls(row["attention"],row["affect"],1-2*abs(row["forecasts"]["guardian"]-.5))


@dataclass(frozen=True)
class Message:
    sender: str
    receiver: str
    tick: int
    cycle: int
    kind: str
    task: str
    state: InternalObservation
    text: str
    skill: Skill | None = None
    weight: float | None = None
    proposal: str | None = None
    accepted: bool | None = None
    gain: float | None = None

    def validate(self):
        if self.sender not in IDS or self.receiver not in IDS or self.sender == self.receiver:
            raise ValueError("Invalid address")
        if type(self.tick) is not int or self.tick < 0 or type(self.cycle) is not int or self.cycle < 0:
            raise ValueError("Invalid clock")
        if not self.text or self.task not in TASKS or self.kind not in ("offer","feedback","request","observation"):
            raise ValueError("Invalid dialogue")
        self.state.validate()
        if self.kind == "offer":
            if self.skill is None or self.weight is None or not .2 <= self.weight <= .85:
                raise ValueError("Missing model or teaching weight")
            self.skill.validate()
            if self.sender != self.skill.author or self.task != self.skill.task:
                raise ValueError("Invalid lineage")
        elif self.skill is not None or self.weight is not None:
            raise ValueError("Unexpected model payload")
        if self.kind == "feedback":
            if not self.proposal or type(self.accepted) is not bool or self.gain is None or not math.isfinite(self.gain) or not -1 <= self.gain <= 1:
                raise ValueError("Invalid constructive feedback")
        elif any(x is not None for x in (self.proposal,self.accepted,self.gain)):
            raise ValueError("Unexpected feedback payload")

    @property
    def identifier(self):
        return digest(asdict(self))


class RelationalSource:
    """Collective archive of immutable messages, not a shared private memory."""
    def __init__(self, delay=2):
        if type(delay) is not int or delay < 1:
            raise ValueError("Causal delay required")
        self.delay = delay
        self.connected = True
        self.archive = {}
        self.skills = {}
        self.queue = {who:[] for who in IDS}
        self.seq = 0
        self.count = Counter()

    def send(self,message,now):
        message.validate()
        if now != message.tick:
            raise ValueError("Noncausal publication")
        if not self.connected:
            self.count["blocked"] += 1
            return False
        key = message.identifier
        if key in self.archive:
            self.count["duplicate"] += 1
            return False
        if message.skill is not None:
            identity = message.skill.identity
            old = self.skills.get(identity)
            if old is not None and old != message.skill:
                self.count["conflicting_lineage"] += 1
                return False
            self.skills[identity] = message.skill
        self.archive[key] = message
        self.seq += 1
        heapq.heappush(self.queue[message.receiver],(now+self.delay,self.seq,message))
        self.count[message.kind] += 1
        return True

    def receive(self,who,now):
        if not self.connected:
            return ()
        pending = self.queue[who]
        messages = []
        while pending and pending[0][0] <= now:
            messages.append(heapq.heappop(pending)[2])
        self.count["delivered"] += len(messages)
        return tuple(messages)


class RelationalOrganism(LearningOrganism):
    def __init__(self,seed,identity,rounds,full=False):
        super().__init__(seed,identity,full)
        self.tick_budget = rounds*ROUND_TICKS
        self.recent = {task:deque(maxlen=WINDOW) for task in TASKS}
        self.champion = {policy:{task:GENERIC for task in TASKS} for policy in ("local","relational")}
        self.versions = {task:[] for task in TASKS}
        self.teaching = {task:.60 for task in TASKS}
        self.sent = {}
        self.seen = set()
        self.reviewed = set()
        self.offers = {}
        self.feedback = []
        self.requests = []
        self.received_observations = []
        self.last_request = -20

    def experience(self,row):
        """Append independent local evidence only after perception."""
        self.observe_outcome(row)
        tick = len(self.trace)-1
        correct = tuple(int(row["observations"][k]==row["target"]) for k in SENSORS)
        self.recent[self.current_task].append((tick,correct))

    def recent_skill(self,task,limit=WINDOW):
        history = list(self.recent[task])[-limit:]
        if not history:
            return None
        correct = tuple(sum(record[1][i] for record in history) for i in range(3))
        skill = Skill(self.identity,task,correct,len(history),digest([self.identity,task,history]))
        skill.validate()
        return skill

    def send(self,source,cycle,now,kind,task,text,**payload):
        message = Message(self.identity,self.partner,now,cycle,kind,task,
                          InternalObservation.from_row(self.trace[-1]),text,**payload)
        if source.send(message,now):
            if kind == "offer":
                self.sent[message.identifier] = message
            return message
        return None

    def offer(self,source,cycle,now,corrupt=False):
        skill = self.recent_skill(self.identity)
        if corrupt:
            skill = replace(skill,correct=tuple(skill.total-v for v in skill.correct))
        requests = [m for m in self.requests if m.cycle==cycle and m.task==self.identity]
        text = ("Recebi seu pedido de ajuda e compartilho uma habilidade de minha experiência recente."
                if requests else "Posso compartilhar uma habilidade de minha experiência recente.")
        return self.send(source,cycle,now,"offer",self.identity,
                         text+" Experimente no seu contexto.",skill=skill,weight=self.teaching[self.identity])

    def process_messages(self,messages,cycle):
        for message in messages:
            message.validate()
            if message.receiver != self.identity or message.cycle > cycle:
                raise ValueError("Invalid message delivery")
            identifier = message.identifier
            if identifier in self.seen:
                continue
            self.seen.add(identifier)
            if message.kind == "offer":
                self.offers[message.cycle,message.task] = message
            elif message.kind == "request":
                self.requests.append(message)
            elif message.kind == "observation":
                self.received_observations.append(message)
            elif message.kind == "feedback":
                original = self.sent.get(message.proposal)
                if (original is None or original.receiver != message.sender or original.task != message.task
                        or original.cycle != message.cycle or original.identifier in self.reviewed
                        or message.tick <= original.tick):
                    continue
                self.reviewed.add(original.identifier)
                before = self.teaching[message.task]
                # The learner's independent review changes the NEXT lesson's
                # recommended reliance, not the teacher's evidence counts.
                # High uncertainty moderates a positive recommendation and
                # reinforces caution after a non-improving review. It is not
                # an additional sensor measurement or a training label.
                uncertainty = message.state.uncertainty
                delta = .10*(1-.5*uncertainty) if message.accepted else -.15*(.5+.5*uncertainty)
                self.teaching[message.task] = max(.2,min(.85,before+delta))
                self.feedback.append(dict(message=asdict(message),before=before,after=self.teaching[message.task]))

    def request_if_uncertain(self,source,cycle,now,row):
        state = InternalObservation.from_row(row)
        if state.uncertainty >= .55 and now-self.last_request >= 12:
            if self.send(source,cycle,now,"request",self.current_task,
                         "Minha percepção está incerta; uma segunda perspectiva pode ajudar."):
                self.last_request = now

    def revise(self,task,rows,cycle,offer=None):
        """Choose without held-out outcomes; labels here never enter experience memory."""
        private_before = self.knowledge.fingerprint()
        recent = self.recent_skill(task).rates
        cumulative = self.knowledge.rates(task)
        latest = self.recent_skill(task,SPECIALIZE if task==self.identity else PRACTICE).rates
        metrics = {}
        results = {}
        for policy in ("local","relational"):
            previous = self.champion[policy][task]
            best = previous
            origin = "retained"
            baseline = filter_records(rows,previous)
            for name,rates in (("cumulative",cumulative),("recent",recent),("latest_cycle",latest)):
                candidate = filter_records(rows,rates)
                if improves(candidate,baseline):
                    best,origin,baseline = rates,name,candidate
            self_model,self_score = best,baseline
            proposal_score = None
            accepted = False
            if policy == "relational" and offer is not None:
                candidate = blend(latest,offer.skill.rates,offer.weight)
                proposal_score = filter_records(rows,candidate)
                if improves(proposal_score,baseline):
                    best,origin,baseline,accepted = candidate,"peer",proposal_score,True
            self.champion[policy][task] = best
            results[policy] = dict(rates=best,origin=origin,self_rates=self_model,
                                   self_score=self_score,proposal_score=proposal_score,accepted=accepted)
            metrics[policy] = baseline
        # Fixed blind policy, with no feedback-based protection.
        blind = blend(latest,offer.skill.rates,.60) if offer is not None else results["local"]["rates"]
        results["blind"] = dict(rates=blind,origin="peer_unverified" if offer else "local")
        chosen = results["relational"]
        parent = self.versions[task][-1]["version"] if self.versions[task] else None
        version = dict(owner=self.identity,task=task,cycle=cycle,parent=parent,
                       rates=chosen["rates"],origin=chosen["origin"],
                       proposal=offer.identifier if chosen["accepted"] else None,
                       validation=metrics["relational"],private_fingerprint=private_before)
        version["version"] = digest(version)
        self.versions[task].append(version)
        if self.knowledge.fingerprint() != private_before:
            raise RuntimeError("Private evidence mutated during revision")
        return results

    def constructive_feedback(self,source,cycle,now,offer,decision):
        if offer is None:
            return
        gain = decision["self_score"]["brier"]-decision["proposal_score"]["brier"]
        text = ("Sua perspectiva ampliou meu desempenho na verificação; podemos aprofundar esta abordagem."
                if decision["accepted"] else
                "Minha verificação favoreceu outro modelo. Sugiro reavaliar a compatibilidade e reduzir a confiança da transferência.")
        self.send(source,cycle,now,"feedback",offer.task,text,proposal=offer.identifier,
                  accepted=decision["accepted"],gain=gain)


class RelationalPair:
    """Advance two bodies on one clock; independent labels, immutable skill versions."""
    def __init__(self,seed=23_120_027,scenario="stable",rounds=4,full=False):
        if type(seed) is not int or not 0 <= seed < 2**31-8_000_000 or scenario not in SCENARIOS:
            raise ValueError("Invalid experiment")
        if type(rounds) is not int or not 2 <= rounds <= 16:
            raise ValueError("Two to sixteen cycles required")
        self.seed,self.scenario,self.rounds,self.full = seed,scenario,rounds,full
        self.organisms = {who:RelationalOrganism(seed+i*1_700_021,who,rounds,full) for i,who in enumerate(IDS)}
        self.source = RelationalSource()
        self.tick = self.cycle = self.phase = 0
        self.results = []

    def _actual(self,who,task):
        r = TASK_RATES[task]
        if self.scenario == "drift" and self.cycle >= self.rounds//2:
            return tuple(1-q for q in r)
        if self.scenario == "mismatch" and who != task:
            return tuple(1-q for q in r)
        return r

    def _phase(self,title,count,own,rates,training=False,request=False):
        self.phase += 1
        for i,(who,o) in enumerate(self.organisms.items()):
            task = who if own else o.partner
            ep_seed = self.seed+3_000_001+i*1_100_003+self.phase*31_013
            o.activate(task,ep_seed,self._actual(who,task),rates(o,task),title)
        rows = {who:[] for who in IDS}
        for _ in range(count):
            for who,o in self.organisms.items():
                o.process_messages(self.source.receive(who,self.tick),self.cycle)
            shared = mean(o.fields.source for o in self.organisms.values()) if self.source.connected else None
            for o in self.organisms.values():
                o.external_source = shared
            current = {who:o.step() for who,o in self.organisms.items()}
            for who,o in self.organisms.items():
                row = current[who]
                rows[who].append(row)
                if training:
                    o.experience(row)
                    o.set_rates(o.recent_skill(o.current_task).rates)
                if request:
                    o.request_if_uncertain(self.source,self.cycle,self.tick,row)
            self.tick += 1
        return rows

    def step_round(self):
        if self.cycle >= self.rounds:
            raise RuntimeError("Experiment complete")
        self.source.connected = True
        def active(o,t):
            return o.champion["relational"][t]
        self._phase("specialization",SPECIALIZE,True,active,training=True)
        own_verify = self._phase("own_verification",OWN_VERIFY,True,active)
        own_choices = {who:o.revise(who,own_verify[who],self.cycle) for who,o in self.organisms.items()}
        self._phase("local_practice",PRACTICE,False,active,training=True,request=True)
        for o in self.organisms.values():
            o.offer(self.source,self.cycle,self.tick,self.scenario=="corrupted")
            o.send(self.source,self.cycle,self.tick,"observation",o.partner,
                   "Compartilho meu estado de atenção, afeto virtual e incerteza; não é evidência externa.")
        verify = self._phase("verification",VERIFY,False,active)
        before = {who:o.knowledge.fingerprint() for who,o in self.organisms.items()}
        choices = {}
        for who,o in self.organisms.items():
            offer = o.offers.get((self.cycle,o.partner))
            choices[who] = o.revise(o.partner,verify[who],self.cycle,offer)
            o.constructive_feedback(self.source,self.cycle,self.tick,offer,choices[who]["relational"])
        self._phase("reflection",REFLECT,False,active)
        source_cut = self.tick
        self.source.connected = False
        test = self._phase("retention_other",TEST,False,active)
        own_test = self._phase("retention_own",OWN_TEST,True,active)
        result = dict(cycle=self.cycle+1,source_cut=source_cut,end_tick=self.tick,agents={})
        for who,o in self.organisms.items():
            result["agents"][who] = dict(
                choices=choices[who],own_choices=own_choices[who],
                metrics={p:filter_records(test[who],choices[who][p]["rates"]) for p in POLICIES},
                own_metrics={p:filter_records(own_test[who],own_choices[who][p]["rates"]) for p in POLICIES},
                live_metrics=score_records(test[who],"guardian"),
                live_own_metrics=score_records(own_test[who],"guardian"),
                private_unchanged=before[who]==o.knowledge.fingerprint(),
                private_fingerprint=o.knowledge.fingerprint(),
                teaching_weight=o.teaching[who],
                training_counts=dict(o.knowledge.totals),
                state=asdict(InternalObservation.from_row(o.trace[-1])),
            )
        self.results.append(result)
        self.cycle += 1
        return result

    def run(self):
        while self.cycle < self.rounds:
            self.step_round()
        return self.summary()

    def summary(self):
        return dict(version=VERSION,seed=self.seed,scenario=self.scenario,full=self.full,
                    rounds=self.rounds,ticks=self.tick,results=self.results,source_counts=dict(self.source.count),
                    archive=[asdict(m) for m in self.source.archive.values()],
                    agents={who:dict(identity=who,feedback=o.feedback,requests=len(o.requests),
                                     observations=len(o.received_observations),versions=o.versions,
                                     neural_populations=len(o.aggregate.organism.activity),
                                     principal_states=o.aggregate.lattice.n,
                                     cord_states=sum(c.n for c in o.fields.cells),
                                     energy_residual=o.aggregate.organism.summary()["energy_ledger"]["residual"],
                                     material_residual=o.world.reserve+o.world.visible-100)
                            for who,o in self.organisms.items()},
                    external_validation=False,subjective_experience_measure=None)


def benchmark(repeats=4,seed_base=23_120_027,rounds=4):
    if type(repeats) is not int or not 1 <= repeats <= 32:
        raise ValueError("Invalid repeats")
    samples=[]
    for n in range(repeats):
        for scenario in SCENARIOS:
            run = RelationalPair(seed_base+1019*n,scenario,rounds).run()
            samples.append(dict(seed=run["seed"],scenario=scenario,results=run["results"],
                                source_counts=run["source_counts"]))
    summary={}
    for scenario in SCENARIOS:
        group=[s for s in samples if s["scenario"]==scenario]
        summary[scenario]={}
        for who in IDS:
            rows=[r["agents"][who] for s in group for r in s["results"]]
            gains=[r["metrics"]["local"]["brier"]-r["metrics"]["relational"]["brier"] for r in rows]
            summary[scenario][who]=dict(
                rounds=len(rows),accepted=sum(r["choices"]["relational"]["accepted"] for r in rows),
                brier={p:mean(r["metrics"][p]["brier"] for r in rows) for p in POLICIES},
                own_brier={p:mean(r["own_metrics"][p]["brier"] for r in rows) for p in POLICIES},
                by_cycle=[{p:mean(s["results"][c]["agents"][who]["metrics"][p]["brier"] for s in group)
                           for p in POLICIES} for c in range(rounds)],
                wins=sum(g>1e-12 for g in gains),losses=sum(g < -1e-12 for g in gains),
                private_unchanged=all(r["private_unchanged"] for r in rows))
    return dict(version=VERSION,seed_base=seed_base,repeats=repeats,rounds=rounds,pairs=len(samples),
                organism_ticks=len(samples)*rounds*ROUND_TICKS*2,summary=summary,samples=samples,
                external_validation=False,design="synthetic paired replay on identical new test rows, live relational body")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--benchmark",action="store_true")
    parser.add_argument("--repeats",type=int,default=4)
    parser.add_argument("--seed-base",type=int,default=23_120_027)
    parser.add_argument("--rounds",type=int,default=4)
    parser.add_argument("--scenario",choices=SCENARIOS,default="stable")
    parser.add_argument("--full",action="store_true")
    parser.add_argument("--output",type=Path)
    args=parser.parse_args()
    result=benchmark(args.repeats,args.seed_base,args.rounds) if args.benchmark else RelationalPair(args.seed_base,args.scenario,args.rounds,args.full).run()
    encoded=json.dumps(result,ensure_ascii=False,allow_nan=False,separators=(",",":"))
    if args.output:
        args.output.write_text(encoded+"\n",encoding="utf-8")
    else:
        print(encoded)


if __name__=="__main__":
    main()
