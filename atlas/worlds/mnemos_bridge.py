"""Connect the full v0.10 dyad to a durable MNEMOS research ledger.

A separate database per dyad. Checkpoints and exported records commit in
one transaction. Restore by the established deterministic replay, not by
loading arbitrary objects. No semantic retrieval is injected into decisions.
"""
from __future__ import annotations
import argparse
import json
import tempfile
from pathlib import Path
from atlas.worlds.evolution import EvolutionPair, checkpoint, restore, state_digest
from atlas.worlds.mnemos import Memory, canonical

SCHEMA = """
CREATE TABLE IF NOT EXISTS pair_state(
 completed INTEGER PRIMARY KEY, checkpoint TEXT NOT NULL
);
CREATE TRIGGER IF NOT EXISTS state_no_update BEFORE UPDATE ON pair_state
BEGIN SELECT RAISE(ABORT, 'immutable checkpoint'); END;
CREATE TRIGGER IF NOT EXISTS state_no_delete BEFORE DELETE ON pair_state
BEGIN SELECT RAISE(ABORT, 'immutable checkpoint'); END;
"""

class PersistentPair:
    def __init__(self, path, *, seed=33120117, regime="ramp", rounds=3, full=True):
        self.memory=Memory(path)
        self.memory.db.executescript(SCHEMA)
        row=self.memory.db.execute("SELECT checkpoint FROM pair_state ORDER BY completed DESC LIMIT 1").fetchone()
        if row:
            with tempfile.TemporaryDirectory() as tmp:
                p=Path(tmp)/"state.json"
                p.write_text(row[0],encoding="utf-8")
                self.pair=restore(p)
            if (self.pair.seed,self.pair.regime,self.pair.rounds,self.pair.full)!=(seed,regime,rounds,full):
                self.memory.db.close()
                raise ValueError("Database belongs to a different experiment")
        else:
            self.pair=EvolutionPair(seed,regime,rounds,full)
            self.persist()

    def __enter__(self):
        return self
    def __exit__(self,*exc):
        self.memory.db.close()

    def persist(self):
        pair=self.pair
        with tempfile.TemporaryDirectory() as tmp:
            payload=checkpoint(pair,Path(tmp)/"checkpoint.json")
        raw=canonical(payload)
        completed=pair.cycle
        with self.memory.db:
            self.memory.db.execute("BEGIN IMMEDIATE")
            row=self.memory.db.execute("SELECT checkpoint FROM pair_state WHERE completed=?",(completed,)).fetchone()
            if row and row[0]!=raw:
                raise ValueError("Conflicting checkpoint for same cycle")
            for who,mind in pair.lab.minds.items():
                for version in mind.versions:
                    self.memory._append(who,"private",version["cycle"],"metacognition",version["hash"],version)
                for versions in pair.organisms[who].versions.values():
                    for v in versions:
                        self.memory._append(who,"private",v["cycle"],"skill_revision",v["version"],v)
            # Published offers and constructive feedback are already addressed
            # messages. Export only their explicit content, no raw sensor data,
            # private fingerprints, attention or physiological states.
            for message in pair.source.archive.values():
                if message.kind=="offer":
                    content={"recipient":message.receiver,"task":message.task,
                             "rates":message.skill.rates,"support":message.skill.total,
                             "status":"candidate"}
                elif message.kind=="feedback":
                    content={"recipient":message.receiver,"task":message.task,
                             "proposal":message.proposal,"accepted":message.accepted,
                             "gain":message.gain,"status":"local_verification"}
                else:
                    continue
                self.memory._append(message.sender,"shared",message.cycle,message.kind,
                                    message.identifier,content)
            self.memory.db.execute("INSERT OR IGNORE INTO pair_state VALUES(?,?)",(completed,raw))
        return payload["body"]["state_hash"]

    def step(self):
        result=self.pair.step_round()
        self.persist()
        return result

    def status(self):
        return {"completed":self.pair.cycle,"rounds":self.pair.rounds,
                "state_hash":state_digest(self.pair),
                "private_counts":{w:len(self.memory.read(w)) for w in "AB"},
                "shared_count":len(self.memory.read("A",shared=True)),
                "full":self.pair.full}

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--db",default="nexus-pair.sqlite3")
    p.add_argument("--seed",type=int,default=33120117)
    p.add_argument("--regime",default="ramp")
    p.add_argument("--rounds",type=int,default=3)
    p.add_argument("--compact",action="store_true")
    p.add_argument("--steps",type=int,default=1)
    a=p.parse_args()
    if a.steps<0:
        p.error("steps must be nonnegative")
    with PersistentPair(a.db,seed=a.seed,regime=a.regime,rounds=a.rounds,full=not a.compact) as runner:
        before=runner.status()
        for _ in range(min(a.steps,runner.pair.rounds-runner.pair.cycle)):
            runner.step()
        print(json.dumps({"before":before,"after":runner.status()},indent=2))
if __name__=="__main__":
    main()
