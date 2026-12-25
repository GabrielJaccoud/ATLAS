"""Run the original two complete NEXUS organisms beside the v0.12 fractals.
The exchange is explicit, classical and journaled. Parent calibration is
not overwritten with evidence from a different simulated environment.
Two independent databases; catch up the parent first after interruption.
"""
from __future__ import annotations
import argparse
import json
from pathlib import Path

from atlas.worlds.fractal import (
    Config, PersistentNetwork, CYCLES, TRAIN, VERIFY, calibration_data,
    test_cases, tension,
)
from atlas.worlds.mnemos_bridge import PersistentPair


def run(parent_db, fractal_db, *, seed=12122501, steps=1, full=True,
        config=Config(detailed=True,focus=True)):
    if Path(parent_db).resolve()==Path(fractal_db).resolve():
        raise ValueError("Use separate parent and fractal databases")
    experiment={"seed":seed,"regime":"ramp","scenario":"stable","coupled":True}
    with PersistentPair(parent_db,seed=seed,regime="ramp",rounds=CYCLES,full=full) as parent, \
         PersistentNetwork(fractal_db,config) as child:
        n=child.net
        if n.experiment is not None and n.experiment!=experiment:
            raise ValueError("Fractal database belongs to a different experiment")
        if n.cycle+1>parent.pair.cycle:
            raise ValueError("Parent checkpoint is behind the fractal checkpoint")
        n.experiment=experiment
        for c in range(n.cycle+1,min(CYCLES,n.cycle+1+steps)):
            while parent.pair.cycle<c+1:
                parent.step()
            child.inherit(parent.memory)
            # The two central organisms explicitly publish readiness summaries;
            # private traces, raw measurements and evaluation labels stay local.
            task=parent.pair.task_results[c]
            for who,r in task["readiness"].items():
                parent.memory.append(who,"shared",c,"fractal_parent_context",
                                     f"parent-readiness:{who}:{c}",{"readiness":r})
                for node in n.nodes.values():
                    if node.identifier.startswith(who):
                        node.tick(t=1-r,sent=True)
            t=tension("ramp",c)
            base=seed+100_003+c*1009  # separate from the parents' lab
            priority=n.focus_routes()
            n.teach(calibration_data(base+11,config,TRAIN[c],t,"stable",c,priority),
                    calibration_data(base+301,config,VERIFY,t,"stable",c,priority),
                    c,t,"stable")
            for j,case in enumerate(test_cases(base+601,32,t,"stable",c)):
                n.decide(case.goal,case.tape,"AB"[j%2])
            child.persist()
        # Publish explicit constructive feedback to the corresponding parent,
        # idempotently, even when resuming after a crash between DB writes.
        for f in child.memory.read("A","fractal_feedback",shared=True):
            body=f["body"]
            parent.memory.append(f["owner"],"shared",f["cycle"],"fractal_child_feedback",
                                 f["id"],body)
        return {"parent":parent.status(),"fractals":n.report(),
                "inherited_shared_records":len(n.ancestral),
                "parent_public_feedback":len(parent.memory.read("A","fractal_child_feedback",shared=True)),
                "parent_full":full,"parent_weights_changed_by_children":False,
                "same_physical_system":False}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--parent-db",default="nexus-parents-v12.sqlite3")
    p.add_argument("--fractal-db",default="nexus-fractals-v12.sqlite3")
    p.add_argument("--seed",type=int,default=12122501)
    p.add_argument("--steps",type=int,default=1)
    p.add_argument("--compact",action="store_true")
    a=p.parse_args()
    if a.steps<1:
        p.error("steps must be positive")
    print(json.dumps(run(a.parent_db,a.fractal_db,seed=a.seed,steps=a.steps,full=not a.compact,
                         config=Config(detailed=not a.compact,focus=True)),indent=2,ensure_ascii=False))

if __name__=="__main__":
    main()
