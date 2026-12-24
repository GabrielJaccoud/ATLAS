"""Controlled transfer of learned virtual-state patterns between cord lattices.

This is an isolated computational intervention, not a transpersonal/physical
measurement. The source transports a classifier prototype; no test labels.
"""
from __future__ import annotations

import argparse
import json
import math
import random
from dataclasses import dataclass
from pathlib import Path
from statistics import mean

from atlas.worlds.guardian import CordNetwork
from atlas.worlds.learning import digest

VERSION="0.8.0"
TASKS={"A":(0,3),"B":(2,5)}


@dataclass(frozen=True)
class Prototype:
    task: str
    origin: str
    counts: tuple[int,int]
    centers: tuple[tuple[float,...],tuple[float,...]]
    lineage: str

    def validate(self):
        if self.task not in TASKS or self.origin not in ("A","B") or len(self.counts)!=2 or any(c<1 for c in self.counts):
            raise ValueError("Invalid prototype")
        if len(self.centers)!=2 or any(len(v)!=7 or any(not math.isfinite(x) for x in v) for v in self.centers):
            raise ValueError("Invalid latent coordinates")


class PrototypeSource:
    """Capacity-one source for the isolated intervention; addressed, delayed."""
    def __init__(self,delay=2):
        if type(delay) is not int or delay<1:
            raise ValueError("Invalid source delay")
        self.delay=delay
        self.connected=True
        self.pending=None

    def publish(self,prototype,recipient,now):
        prototype.validate()
        if not self.connected or self.pending is not None or recipient==prototype.origin or recipient not in ("A","B"):
            return False
        self.pending=(now+self.delay,recipient,prototype)
        return True

    def receive(self,recipient,now):
        if not self.connected or self.pending is None:
            return None
        due,who,prototype=self.pending
        if recipient!=who or now<due:
            return None
        self.pending=None
        return prototype


def sample(rng,task,label,shifted=False):
    """Known intervention label, never read by the decoder on evaluation."""
    network=CordNetwork()
    roots=network.roots
    ix=TASKS[task][1-label if shifted else label]
    for _ in range(3):
        drive=[0.]*network.n
        # Sparse, ordinary synthetic perturbation; noise on all seven gateways.
        for root in roots:
            drive[root]=rng.uniform(-.18,.18)
        drive[roots[ix]]+=.5
        network.step(drive)
    # Independent synthetic measurement noise, distinct from latent state.
    return tuple(network.state[root]+rng.gauss(0,.075) for root in roots)


def episodes(seed,task,n,shifted=False):
    rng=random.Random(seed)
    labels=[i%2 for i in range(n)]
    rng.shuffle(labels)
    return [(sample(rng,task,y,shifted),y) for y in labels]


def train(data,task,origin,seed):
    centers=[]
    counts=[]
    for y in (0,1):
        values=[x for x,label in data if label==y]
        counts.append(len(values))
        centers.append(tuple(mean(v[j] for v in values) for j in range(7)))
    return Prototype(task,origin,tuple(counts),tuple(centers),digest([task,origin,seed,counts,centers]))


def merge(local,donor):
    local.validate()
    donor.validate()
    if local.task!=donor.task or local.origin==donor.origin:
        raise ValueError("Invalid prototype provenance")
    centers=[]
    for y in (0,1):
        n,m=local.counts[y],donor.counts[y]
        centers.append(tuple((n*a+m*b)/(n+m) for a,b in zip(local.centers[y],donor.centers[y],strict=True)))
    return tuple(centers)


def forecast(centers,x):
    d=[sum((a-b)**2 for a,b in zip(x,c,strict=True)) for c in centers]
    score=max(-35,min(35,(d[0]-d[1])/(2*.075**2)))
    return 1/(1+math.exp(-score))


def score(data,centers):
    probabilities=[forecast(centers,x) for x,_ in data]
    return dict(brier=mean((p-y)**2 for p,(_,y) in zip(probabilities,data,strict=True)),
                accuracy=mean((p>=.5)==bool(y) for p,(_,y) in zip(probabilities,data,strict=True)))


def experiment(seed,donor,shifted=False):
    receiver="B" if donor=="A" else "A"
    task=donor
    train_data=episodes(seed+1101,task,96)
    local_data=episodes(seed+2101,task,8,shifted)
    validation=episodes(seed+3101,task,32,shifted)
    donor_skill=train(train_data,task,donor,seed+1101)
    local_skill=train(local_data,task,receiver,seed+2101)
    # A prototype is exported at tick 0 and becomes available at tick 2.
    # Test is independent and occurs after this synthetic channel is closed.
    channel=PrototypeSource()
    if not channel.publish(donor_skill,receiver,0) or channel.receive(receiver,1) is not None:
        raise AssertionError("Causal transfer violated")
    delivery_tick=2
    received=channel.receive(receiver,delivery_tick)
    if received is None:
        raise AssertionError("Expected prototype")
    candidate=merge(local_skill,received)
    before,after=score(validation,local_skill.centers),score(validation,candidate)
    accept=after["brier"]<before["brier"]-.001
    retained=candidate if accept else local_skill.centers
    channel.connected=False
    test=episodes(seed+4101,task,64,shifted)
    return dict(seed=seed,donor=donor,receiver=receiver,shifted=shifted,accepted=accept,
                delivery_tick=delivery_tick,source_connected_during_test=channel.connected,lineage=received.lineage,
                validation=dict(local=before,candidate=after),
                test=dict(local=score(test,local_skill.centers),blind=score(test,candidate),validated=score(test,retained)))


def benchmark(repeats=8):
    if type(repeats) is not int or not 1<=repeats<=32:
        raise ValueError("Invalid repeats")
    runs=[experiment(16_250_019+1031*i+50021*j,donor,shifted)
          for i in range(repeats) for j,donor in enumerate(("A","B")) for shifted in (False,True)]
    result={}
    for name,shifted in (("compatible",False),("swapped",True)):
        rows=[r for r in runs if r["shifted"]==shifted]
        result[name]=dict(accepted=sum(r["accepted"] for r in rows),proposals=len(rows),
                          brier={p:mean(r["test"][p]["brier"] for r in rows) for p in ("local","blind","validated")},
                          accuracy={p:mean(r["test"][p]["accuracy"] for r in rows) for p in ("local","blind","validated")})
    return dict(version=VERSION,summary=result,runs=runs,external_validation=False,
                interpretation="controlled synthetic perturbations and gateway observations, not consciousness or physical dimensions")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repeats",type=int,default=8)
    parser.add_argument("--output",type=Path)
    args=parser.parse_args()
    data=json.dumps(benchmark(args.repeats),ensure_ascii=False,separators=(",",":"))
    if args.output:
        args.output.write_text(data+"\n",encoding="utf-8")
    else:
        print(data)


if __name__=="__main__":
    main()
