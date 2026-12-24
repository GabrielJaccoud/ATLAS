"""NEXUS v0.8 — reciprocal learning, validated skills and individuality.

Two complete virtual organisms learn from local outcome feedback, exchange
proposals through a delayed source, and can retain a validated skill after
disconnection. Spiritual terms are conceptual labels for the architecture.
"""
from __future__ import annotations

import argparse
import hashlib
import heapq
import json
import random
from collections import Counter, deque
from dataclasses import asdict, dataclass, replace
from pathlib import Path
from statistics import mean

from atlas.worlds.dyad import IDS, SocialOrganism
from atlas.worlds.guardian import GuardianFilter, SourceBus
from atlas.worlds.integration import CHANNELS, MODES, FusionMemory, IntegrationConfig, bit, score_records

VERSION = "0.8.0"
TASKS = ("A", "B")
SENSORS = CHANNELS[:3]
# Unknown to the learners: parameters of a synthetic sensor family, not
# measurements of brain physiology or a physically existing hidden dimension.
TASK_RATES = {"A": (.91,.57,.25), "B": (.58,.90,.76)}
GENERIC = (.65,.65,.65)
SCENARIOS = ("compatible", "shifted", "corrupted")
POLICIES = ("local", "blind", "validated")
TRAIN, LOCAL, VERIFY, TEST = 120, 16, 40, 60
TOTAL = TRAIN+LOCAL+VERIFY+2*TEST
COMMON_SCHEMA = ("perceive","remember","learn","request","offer","verify","reject","cooperate")


def digest(obj):
    return hashlib.sha256(json.dumps(obj,sort_keys=True,separators=(",",":")).encode()).hexdigest()


@dataclass(frozen=True)
class Skill:
    author: str
    task: str
    correct: tuple[int,int,int]
    total: int
    lineage: str

    def validate(self):
        if self.author not in IDS or self.task not in TASKS or type(self.total) is not int or not 1<=self.total<=10000:
            raise ValueError("Invalid skill identity")
        if len(self.correct)!=3 or any(type(v) is not int or not 0<=v<=self.total for v in self.correct):
            raise ValueError("Invalid sufficient statistics")
        if len(self.lineage)!=64 or any(c not in "0123456789abcdef" for c in self.lineage):
            raise ValueError("Invalid lineage")

    @property
    def identity(self):
        return self.author,self.task,self.lineage

    @property
    def rates(self):
        return tuple((v+2)/(self.total+4) for v in self.correct)


class ExperienceMemory:
    """Local episode counts and private, bounded records. No shared mutation."""
    def __init__(self,identity):
        self.identity=identity
        self.records=deque(maxlen=512)
        self.counts={task:[0,0,0] for task in TASKS}
        self.totals=Counter()
        self.lineage_tokens={task:[] for task in TASKS}

    def learn(self,task,observation,outcome,episode_id):
        if task not in TASKS or type(outcome) is not int or outcome not in (0,1):
            raise ValueError("Invalid outcome")
        token=digest([self.identity,task,episode_id,observation,outcome])
        if episode_id in self.lineage_tokens[task]:
            raise ValueError("Repeated training episode")
        self.lineage_tokens[task].append(episode_id)
        self.records.append((task,episode_id,tuple(observation[k] for k in SENSORS),outcome,token))
        self.totals[task]+=1
        for i,k in enumerate(SENSORS):
            self.counts[task][i]+=observation[k]==outcome

    def skill(self,task):
        n=self.totals[task]
        if not n:
            return None
        lineage=digest([self.identity,task,self.lineage_tokens[task],self.counts[task]])
        return Skill(self.identity,task,tuple(self.counts[task]),n,lineage)

    def rates(self,task):
        skill=self.skill(task)
        return skill.rates if skill else GENERIC

    def fingerprint(self):
        return digest([self.identity,list(self.records),self.counts,dict(self.totals)])


def combine(local,remote):
    """One independently authored proposal; repeated copies never add counts."""
    local.validate()
    remote.validate()
    if local.task!=remote.task or local.author==remote.author:
        raise ValueError("Incompatible knowledge provenance")
    return tuple((a+b+2)/(local.total+remote.total+4) for a,b in zip(local.correct,remote.correct,strict=True))


@dataclass(frozen=True)
class Dialogue:
    sender: str
    receiver: str
    tick: int
    kind: str
    task: str
    text: str
    skill: Skill | None = None

    def validate(self):
        if self.sender not in IDS or self.receiver not in IDS or self.sender==self.receiver:
            raise ValueError("Invalid dialogue address")
        if type(self.tick) is not int or self.tick<0 or self.task not in TASKS:
            raise ValueError("Invalid context")
        if self.kind not in ("offer","request","experience","accept","reject","response") or not self.text:
            raise ValueError("Invalid dialogue")
        if self.kind in ("offer","response"):
            if self.skill is None:
                raise ValueError("Missing proposal")
            self.skill.validate()
            if self.skill.author!=self.sender or self.skill.task!=self.task:
                raise ValueError("Relabelled knowledge")
        elif self.skill is not None:
            raise ValueError("Unsolicited model payload")


class CollectiveSource:
    """A shared, addressed, bounded knowledge archive. No ownership fusion."""
    def __init__(self,delay=2):
        if type(delay) is not int or delay<1:
            raise ValueError("Source requires causal delay")
        self.delay=delay
        self.pending={who:[] for who in IDS}
        self.archive=deque(maxlen=512)
        self.skills={}
        self.seq=0
        self.count=Counter()
        self.connected=True
        self.schema=COMMON_SCHEMA

    def send(self,message,now):
        message.validate()
        if message.tick!=now:
            raise ValueError("Noncausal dialogue")
        if not self.connected:
            self.count["disconnected"]+=1
            return False
        if message.skill:
            old=self.skills.get(message.skill.identity)
            if old is not None and old!=message.skill:
                self.count["conflicting_lineage"]+=1
                return False
            if old is None:
                if len(self.skills)>=128:
                    self.skills.pop(next(iter(self.skills)))
                self.skills[message.skill.identity]=message.skill
                self.count["new_skills"]+=1
            else:
                self.count["duplicate_skill"]+=1
        self.seq+=1
        self.archive.append(message)
        heapq.heappush(self.pending[message.receiver],(now+self.delay,self.seq,message))
        if len(self.pending[message.receiver])>512:
            heapq.heappop(self.pending[message.receiver])
            self.count["overflow"]+=1
        self.count["sent"]+=1
        self.count[message.kind]+=1
        return True

    def receive(self,identity,now):
        if not self.connected:
            return ()
        queue=self.pending[identity]
        result=[]
        while queue and queue[0][0]<=now:
            result.append(heapq.heappop(queue)[2])
        self.count["delivered"]+=len(result)
        return tuple(result)


class ContextSensors:
    """Independent noisy observation generators with a context-specific transfer task."""
    def __init__(self,seed,reliability):
        self.rng=[random.Random(seed+1997*i) for i in range(3)]
        self.rates=reliability

    def observe(self,truth):
        return {**{name:bit(rng,truth,q) for name,rng,q in zip(SENSORS,self.rng,self.rates,strict=True)},"latent":None}


def filter_records(rows,reliability):
    """Predict first. Labels only enter score_records, never filter.update."""
    model=GuardianFilter(peers=0)
    rel=dict(zip(SENSORS,reliability,strict=True))
    scored=[]
    for row in rows:
        p=model.update(row["observations"],rel)
        scored.append(dict(target=row["target"],forecasts={"skill":p}))
    return score_records(scored,"skill")


class LearningOrganism(SocialOrganism):
    """Individual v0.7 organism plus a private skill memory and social agency."""
    def __init__(self,seed,identity,full=False):
        c=IntegrationConfig(seed=seed,regime="medium",steps=TOTAL)
        super().__init__(c,identity,"learning",6 if full else 0,False,True)
        self.full=full
        self.schema=COMMON_SCHEMA
        self.knowledge=ExperienceMemory(identity)
        self.proposals={}
        self.received=set()
        self.acquired={}
        self.dialogue=deque(maxlen=128)
        self.validation={}
        self.internal_experiences=deque(maxlen=128)
        self.peer_reviews=deque(maxlen=128)
        self.last_spontaneous=-20
        self.current_task=identity
        self.current_rates=GENERIC
        self.phase_name="initial"

    @property
    def target_task(self):
        return self.partner

    def activate(self,task,episode_seed,actual_rates,model_rates,phase_name):
        """New independent task environment; retain physiology, private memories and ledger."""
        self.current_task=task
        self.phase_name=phase_name
        self.current_rates=tuple(model_rates)
        self.reliability=dict(zip(SENSORS,self.current_rates,strict=True))
        self.sensors=ContextSensors(episode_seed+35011,actual_rates)
        self.world.rng=random.Random(episode_seed+8213)
        self.world.target=self.world.rng.randrange(2)
        # Independent hidden-target episode: reset filter's transient prior only.
        self.guardian=GuardianFilter(peers=self.peer_count,common_fault=self.peer_count==6)
        self.guardian.tick=len(self.trace)-1
        self.estimators={mode:FusionMemory(mode,self.reliability,"medium") for mode in MODES}
        self.bus=SourceBus()
        self.inbox=()
        self.raw_anchor.clear()

    def set_rates(self,rates):
        self.current_rates=tuple(rates)
        self.reliability=dict(zip(SENSORS,self.current_rates,strict=True))
        for model in self.estimators.values():
            model.reliability=self.reliability

    def observe_outcome(self,row):
        if self.phase_name not in ("specialization","local_practice"):
            raise RuntimeError("No learning labels in validation/retention")
        self.knowledge.learn(self.current_task,row["observations"],row["target"],len(self.trace)-1)
        self.set_rates(self.knowledge.rates(self.current_task))

    def process(self,messages,source,now,corrupt=False):
        for message in messages:
            self.dialogue.append(message)
            if message.kind in ("offer","response"):
                skill=message.skill
                if skill.identity not in self.received:
                    self.proposals[skill.task]=skill
                    self.received.add(skill.identity)
            elif message.kind=="request":
                skill=self.knowledge.skill(message.task)
                if skill is not None:
                    self.tell_skill(source,now,"response",skill,corrupt)
            elif message.kind=="experience":
                self.internal_experiences.append(message.text)
            elif message.kind in ("accept","reject"):
                # Social feedback guides a future experiment; no retroactive
                # assimilation of the other agent's evaluation labels.
                self.peer_reviews.append((message.sender,message.task,message.kind,message.text))

    def tell_skill(self,source,now,kind,skill,corrupt=False):
        if corrupt:
            skill=replace(skill,correct=tuple(skill.total-v for v in skill.correct))
        source.send(Dialogue(self.identity,self.partner,now,kind,skill.task,
                    f"Aprendi um modelo perceptivo no contexto {skill.task} com {skill.total} experiências; você pode verificá-lo.",skill),now)

    def initiate(self,source,now,corrupt=False):
        skill=self.knowledge.skill(self.identity)
        self.tell_skill(source,now,"offer",skill,corrupt)
        if self.knowledge.totals[self.target_task]<20:
            source.send(Dialogue(self.identity,self.partner,now,"request",self.target_task,
                        f"Minha experiência no contexto {self.target_task} é limitada. Você dispõe de um modelo?"),now)
        # Internal (anímic/conceptual) experience is a descriptive record, not
        # evidence about a remote external state or a physically measured spirit.
        state=self.trace[-1]
        source.send(Dialogue(self.identity,self.partner,now,"experience",self.identity,
                   f"Estado próprio registrado: atenção {state['attention']:.3f}, afeto virtual {state['affect']:.3f}, fonte interna {state['source_state']:.3f}. Registro descritivo, não medição externa."),now)

    def communicate_if_needed(self,row,source,now):
        """Autonomous, rate-limited initiative under uncertainty, not turn-taking.

        State narratives are descriptive and never change a receiver's likelihood.
        The source can carry them continuously while the connection is active.
        """
        if not source.connected or now-self.last_spontaneous<12:
            return
        p=row["forecasts"]["guardian"]
        if abs(p-.5) >= .14 or self.phase_name not in ("specialization","local_practice","verification","retention_own"):
            return
        self.last_spontaneous=now
        task=self.current_task
        if task!=self.identity and task not in self.proposals:
            source.send(Dialogue(self.identity,self.partner,now,"request",task,
                                f"Estou incerto no contexto {task}. Você tem experiência relevante para compartilhar?"),now)
        else:
            source.send(Dialogue(self.identity,self.partner,now,"experience",task,
                                f"Registro espontâneo: probabilidade {p:.3f}, atenção {row['attention']:.3f}. Estou incerto; registro interno, não evidência externa."),now)

    def evaluate_proposal(self,rows,source,now):
        task=self.target_task
        local=self.knowledge.skill(task)
        other=self.proposals.get(task)
        base=local.rates
        if other is None:
            result=dict(local=list(base),candidate=list(base),validated=list(base),accepted=False,reason="no_proposal",
                        local_brier=None,candidate_brier=None,local_log_loss=None,candidate_log_loss=None)
        else:
            candidate=combine(local,other)
            a,b=filter_records(rows,base),filter_records(rows,candidate)
            accepted=b["brier"]<a["brier"]-.001 and b["log_loss"]<=a["log_loss"]+.005
            result=dict(local=list(base),candidate=list(candidate),validated=list(candidate if accepted else base),
                        accepted=accepted,reason="validation_improved" if accepted else "validation_not_improved",
                        local_brier=a["brier"],candidate_brier=b["brier"],
                        local_log_loss=a["log_loss"],candidate_log_loss=b["log_loss"],lineage=other.lineage)
            if accepted:
                self.acquired[task]={"rates":tuple(candidate),"lineage":other.lineage,"author":other.author}
        self.validation[task]=result
        review=("Incorporei o modelo na minha memória de habilidades após verificação." if result["accepted"] else
                "Mantive meu modelo local; a proposta não superou meu critério de validação.")
        if result["local_brier"] is not None:
            review+=f" Brier local {result['local_brier']:.5f}; candidato {result['candidate_brier']:.5f}; {len(rows)} experiências de verificação."
        source.send(Dialogue(self.identity,self.partner,now,"accept" if result["accepted"] else "reject",task,review),now)
        return result


class LearningPair:
    def __init__(self,seed=12_210_011,scenario="compatible",policy="validated",full=False,connected=True):
        if type(seed) is not int or not 0<=seed<2**31-5_000_000 or scenario not in SCENARIOS or policy not in POLICIES:
            raise ValueError("Invalid learning experiment")
        self.seed,self.scenario,self.policy,self.full=seed,scenario,policy,full
        self.organisms={who:LearningOrganism(seed+1_700_021*i,who,full) for i,who in enumerate(IDS)}
        self.source=CollectiveSource()
        self.source.connected=connected
        self.tick=0
        self.phase=0
        self.timeline=[]
        self.validation_rows={}
        self.retention={}
        self.private_before={}
        self.private_after={}
        self.source_cut_tick=None

    def _actual(self,who,task):
        r=TASK_RATES[task]
        # A semantic task may have a different instrument orientation in the
        # recipient's world. Prior donor skill is then unsafe to assimilate.
        if self.scenario=="shifted" and task!=who:
            return tuple(1-q for q in r)
        return r

    def _communicate(self):
        for who,o in self.organisms.items():
            o.process(self.source.receive(who,self.tick),self.source,self.tick,self.scenario=="corrupted")

    def _episode(self,title,count,select_task,select_rates,feedback=False,collect_dialogue=True,episode_seed_slot=None):
        self.phase+=1
        for i,(who,o) in enumerate(self.organisms.items()):
            task=select_task(who)
            slot=self.phase if episode_seed_slot is None else episode_seed_slot
            ep_seed=self.seed+3_000_001+i*1_100_003+slot*31_013
            o.activate(task,ep_seed,self._actual(who,task),select_rates(o,task),title)
        rows={who:[] for who in IDS}
        for _ in range(count):
            if collect_dialogue:
                self._communicate()
            # Shared scalar source is distinct from model/evidence payloads.
            # Previous-tick internal source states only; no target enters it.
            shared=mean(o.fields.source for o in self.organisms.values()) if self.source.connected else None
            for o in self.organisms.values():
                o.external_source=shared
            current={who:o.step() for who,o in self.organisms.items()}
            for who,o in self.organisms.items():
                row=current[who]
                rows[who].append(row)
                if feedback:
                    o.observe_outcome(row)
                if collect_dialogue:
                    o.communicate_if_needed(row,self.source,self.tick)
            self.timeline.append(dict(tick=self.tick,phase=title,source_connected=self.source.connected,
                 source_state=shared,source_messages=self.source.count["delivered"],
                 a=dict(p=current["A"]["forecasts"]["guardian"],target=current["A"]["target"],
                        task=self.organisms["A"].current_task,neural=current["A"]["neural"],attention=current["A"]["attention"],
                        memory=current["A"]["implicit_memory"]),
                 b=dict(p=current["B"]["forecasts"]["guardian"],target=current["B"]["target"],
                        task=self.organisms["B"].current_task,neural=current["B"]["neural"],attention=current["B"]["attention"],
                        memory=current["B"]["implicit_memory"])))
            self.tick+=1
        return rows

    def run(self):
        if self.tick:
            raise RuntimeError("Use a fresh learning pair")
        self._episode("specialization",TRAIN,lambda who:who,lambda o,t:o.knowledge.rates(t),feedback=True)
        for o in self.organisms.values():
            o.initiate(self.source,self.tick,self.scenario=="corrupted")
        self._episode("local_practice",LOCAL,lambda who:self.organisms[who].target_task,
                      lambda o,t:o.knowledge.rates(t),feedback=True)
        self.validation_rows=self._episode("verification",VERIFY,lambda who:self.organisms[who].target_task,
                      lambda o,t:o.knowledge.rates(t),feedback=False)
        self.private_before={who:o.knowledge.fingerprint() for who,o in self.organisms.items()}
        for who,o in self.organisms.items():
            o.evaluate_proposal(self.validation_rows[who],self.source,self.tick)
        # Keep the master clock continuous. Acceptance/rejection replies can
        # arrive during own-context retention; they do not become evidence.
        own=self._episode("retention_own",TEST,lambda who:who,lambda o,t:o.knowledge.rates(t),
                          collect_dialogue=True,episode_seed_slot=5)
        self.source.connected=False
        self.source_cut_tick=self.tick
        # Disconnect only for the controlled target-context retention test.
        target=self._episode("retention_other",TEST,lambda who:self.organisms[who].target_task,
                             lambda o,t:o.validation[t][{"local":"local","blind":"candidate","validated":"validated"}[self.policy]],
                             collect_dialogue=False,episode_seed_slot=4)
        self.private_after={who:o.knowledge.fingerprint() for who,o in self.organisms.items()}
        for who,o in self.organisms.items():
            v=o.validation[o.target_task]
            self.retention[who]=dict(other={p:filter_records(target[who],v[key]) for p,key in
                                  (("local","local"),("blind","candidate"),("validated","validated"))},
                                  live=score_records(target[who],"guardian"),
                                  own=score_records(own[who],"guardian"),
                                  own_model=list(o.knowledge.rates(who)))
        return self.summary()

    def summary(self):
        return dict(version=VERSION,seed=self.seed,scenario=self.scenario,active_policy=self.policy,full=self.full,
                    common_schema=COMMON_SCHEMA,source_connected=self.source.connected,source_cut_tick=self.source_cut_tick,
                    source_counts=dict(self.source.count),dialogue=[asdict(m) for m in self.source.archive],
                    agents={who:dict(identity=who,training_counts=dict(o.knowledge.totals),
                                    private_before=self.private_before.get(who),private_after=self.private_after.get(who),
                                    received_proposals=len(o.received),acquired=o.acquired,validation=o.validation,
                                    internal_experiences=len(o.internal_experiences),peer_reviews=len(o.peer_reviews),
                                    principal_states=o.aggregate.lattice.n,cord_states=sum(c.n for c in o.fields.cells),
                                    neural_populations=len(o.aggregate.organism.activity),
                                    energy_residual=o.aggregate.organism.summary()["energy_ledger"]["residual"],
                                    material_residual=o.world.reserve+o.world.visible-100)
                            for who,o in self.organisms.items()},retention=self.retention,timeline=self.timeline,
                    external_validation=False,subjective_experience_measure=None)


def benchmark(repeats=8,seed_base=12_210_011):
    if type(repeats) is not int or not 1<=repeats<=32 or type(seed_base) is not int or not 0<=seed_base<2**31-6_000_000:
        raise ValueError("Invalid repeat count")
    samples=[]
    for i in range(repeats):
        seed=seed_base+i*1019
        for scenario in SCENARIOS:
            run=LearningPair(seed,scenario).run()
            samples.append(dict(seed=seed,scenario=scenario,agents=run["agents"],retention=run["retention"],
                                source_counts=run["source_counts"]))
    summary={}
    for scenario in SCENARIOS:
        group=[r for r in samples if r["scenario"]==scenario]
        summary[scenario]={}
        for who in IDS:
            accepted=sum(r["agents"][who]["validation"][("B" if who=="A" else "A")]["accepted"] for r in group)
            brier={p:mean(r["retention"][who]["other"][p]["brier"] for r in group) for p in POLICIES}
            log_loss={p:mean(r["retention"][who]["other"][p]["log_loss"] for r in group) for p in POLICIES}
            paired=[r["retention"][who]["other"]["local"]["brier"]-r["retention"][who]["other"]["validated"]["brier"] for r in group]
            summary[scenario][who]=dict(accepted=accepted,seeds=len(group),brier=brier,log_loss=log_loss,
                                      wins=sum(d>0 for d in paired),losses=sum(d<0 for d in paired),
                                      mean_gain=mean(paired),own_brier=mean(r["retention"][who]["own"]["brier"] for r in group),
                                      private_memory_unchanged=all(r["agents"][who]["private_before"]==r["agents"][who]["private_after"] for r in group))
    return dict(version=VERSION,repeats=repeats,seed_base=seed_base,pairs=len(samples),organism_ticks=len(samples)*TOTAL*2,
                summary=summary,samples=samples,external_validation=False,
                design="same local specialization/practice/verification, same held-out observations, candidate vs local vs validated causal filter; validated is embodied in live run")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--benchmark",action="store_true")
    parser.add_argument("--repeats",type=int,default=8)
    parser.add_argument("--seed-base",type=int,default=12_210_011)
    parser.add_argument("--scenario",choices=SCENARIOS,default="compatible")
    parser.add_argument("--policy",choices=POLICIES,default="validated")
    parser.add_argument("--full",action="store_true")
    parser.add_argument("--output",type=Path)
    args=parser.parse_args()
    result=benchmark(args.repeats,args.seed_base) if args.benchmark else LearningPair(scenario=args.scenario,policy=args.policy,full=args.full).run()
    encoded=json.dumps(result,ensure_ascii=False,allow_nan=False,separators=(",",":"))
    if args.output:
        args.output.write_text(encoded+"\n",encoding="utf-8")
    else:
        print(encoded)


if __name__=="__main__":
    main()
