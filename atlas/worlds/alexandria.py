"""ALEXANDRIA v0.18: persistent, provenance-aware NEXUS knowledge library.

Records are untrusted data; this module never executes document text or installs
software. SQLite is authoritative, optional semantic index remains read-only
during retrieval. Shared metadata is mirrored into MNEMOS when explicitly curated.
"""
from __future__ import annotations

import argparse
import json
import re
from collections import Counter
from pathlib import Path
from urllib.parse import urlsplit

from atlas.worlds.forge import ACTORS
from atlas.worlds.mnemos import Memory, canonical, hash_obj
from atlas.worlds.research_portal import queue

VERSION = "0.18.0"
DOMAINS = (
    "universo", "materia_energia", "vida", "organismo", "consciencia",
    "espiritualidade", "medicinas_tradicionais", "engenharia", "arquitetura",
    "tecnologias_avancadas", "robotica", "computacao", "matematica",
    "humanidades", "criatividade", "fronteiras",
)
TYPES = ("catalogue", "historical", "reference", "tool", "research_candidate")
STATES = ("catalogued", "pending_review", "quarantine_conflict")
MAX_QUERY = 1000
MAX_RESULTS = 20
SEED_PATH = Path(__file__).with_name("alexandria_catalog.json")
HABITAT_QUERIES = {
    "gravity":"física mecânica cosmologia", "electricity":"física eletricidade eletromagnetismo",
    "elasticity":"engenharia mecânica materiais", "thermal":"termodinâmica física engenharia",
    "optics":"fotônica biofótons sensores", "magnetism":"magnetismo física sensores",
    "kinetic":"mecânica matemática simulação", "wave":"física ondas fotônica",
}
SCHEMA = """
CREATE TABLE IF NOT EXISTS alex_record(
 id TEXT PRIMARY KEY, origin TEXT NOT NULL, revision INTEGER NOT NULL,
 body TEXT NOT NULL, UNIQUE(origin,revision,id));
CREATE INDEX IF NOT EXISTS alex_origin ON alex_record(origin,revision);
CREATE TABLE IF NOT EXISTS alex_edge(
 id TEXT PRIMARY KEY, subject TEXT NOT NULL, relation TEXT NOT NULL,
 object TEXT NOT NULL, evidence TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS alex_private(
 id TEXT PRIMARY KEY, actor TEXT NOT NULL, cycle INTEGER NOT NULL, body TEXT NOT NULL);
CREATE INDEX IF NOT EXISTS alex_actor ON alex_private(actor,cycle);
CREATE TABLE IF NOT EXISTS alex_batch(
 id TEXT PRIMARY KEY,digest TEXT NOT NULL, count INTEGER NOT NULL);
"""
TABLES = ("alex_record", "alex_edge", "alex_private", "alex_batch")
RELATIONS = ("covers", "related_topic", "tool_for", "research_topic", "source_of")
RECORD_KEYS = {"origin","revision","title","domain","topics","kind","url","summary","license","status","provenance"}


def tokens(value):
    import unicodedata
    value = unicodedata.normalize("NFKD",value).encode("ascii","ignore").decode().casefold()
    return set(re.findall(r"[a-z0-9_]+",value))


def rank_text(rows,question,*,fields):
    """Shared deterministic lexical retrieval over bounded metadata."""
    q=tokens(question)
    ranked=[]
    for r in rows:
        title,body=fields(r)
        score=3*len(q&tokens(title))+len(q&tokens(body))
        if score:
            ranked.append((score,r))
    ranked.sort(key=lambda x:(-x[0],x[1]["id"]))
    return [r for _,r in ranked]


def latest_records(rows):
    """Ignore repeated payloads and quarantine same-origin latest conflicts."""
    groups={}
    for r in rows:
        groups.setdefault(r["origin"],{}).setdefault(r["revision"],{})[r["id"]]=r
    active=[]
    conflicts=[]
    for versions in groups.values():
        current=list(versions[max(versions)].values())
        if len(current)==1:
            active.extend(current)
        else:
            conflicts.extend(current)
    return active,conflicts


def bounded_paths(edges,start,end,*,max_depth=3,max_paths=4,max_visits=2000):
    """Typed graph search over public metadata; never reads or executes code."""
    if not 1<=max_depth<=6 or not 1<=max_paths<=20 or not 1<=max_visits<=10000:
        raise ValueError("Invalid graph budget")
    from collections import deque
    adjacency={}
    for u,v in sorted(set(edges)):
        adjacency.setdefault(u,[]).append(v)
    todo=deque([(start,)])
    found=[]
    visits=0
    while todo and visits<max_visits and len(found)<max_paths:
        path=todo.popleft()
        visits+=1
        if path[-1]==end and len(path)>1:
            found.append(path)
            continue
        if len(path)-1<max_depth:
            for nxt in adjacency.get(path[-1],[]):
                if nxt not in path:
                    todo.append(path+(nxt,))
    return found,visits


def validate_record(r):
    if not isinstance(r,dict) or set(r)!=RECORD_KEYS:
        raise ValueError("Invalid catalog schema")
    for key in ("origin","title","summary","license","provenance"):
        if not isinstance(r[key],str) or not r[key].strip() or len(r[key])>4000:
            raise ValueError("Invalid record field")
    if type(r["revision"]) is not int or r["revision"]<1:
        raise ValueError("Invalid revision")
    if r["domain"] not in DOMAINS or r["kind"] not in TYPES or r["status"] not in STATES:
        raise ValueError("Invalid classification")
    if r["kind"]=="research_candidate" and r["status"]=="catalogued":
        raise ValueError("Research candidate cannot self-promote")
    if not isinstance(r["topics"],list) or not r["topics"] or len(r["topics"])>24 or any(
        not isinstance(t,str) or not t.strip() or len(t)>100 for t in r["topics"]
    ):
        raise ValueError("Invalid topics")
    if not isinstance(r["url"],str) or len(r["url"])>1000:
        raise ValueError("Invalid source")
    u=urlsplit(r["url"])
    if u.scheme!="https" or not u.hostname or u.username or u.password:
        raise ValueError("Only public HTTPS reference links")
    return r


def read_seed():
    return json.loads(SEED_PATH.read_text(encoding="utf-8"))


class Alexandria:
    def __init__(self,memory:Memory):
        self.memory=memory
        self.db=memory.db
        self.db.executescript(SCHEMA)
        for table in TABLES:
            # Constant allowlist, not user-supplied identifiers.
            for action in ("UPDATE","DELETE"):
                self.db.execute(f"CREATE TRIGGER IF NOT EXISTS {table}_no_{action.lower()} BEFORE {action} ON {table} BEGIN SELECT RAISE(ABORT,'immutable Alexandria'); END")

    def _edge(self,subject,relation,object_,evidence):
        if relation not in RELATIONS:
            raise ValueError("Invalid edge")
        data=[subject,relation,object_,evidence]
        self.db.execute("INSERT OR IGNORE INTO alex_edge VALUES(?,?,?,?,?)",(hash_obj(data),*data))

    def _record(self,r):
        key=hash_obj(r)
        self.db.execute("INSERT OR IGNORE INTO alex_record VALUES(?,?,?,?)",
                        (key,r["origin"],r["revision"],canonical(r)))
        node="record:"+key
        self._edge(node,"covers","domain:"+r["domain"],key)
        self._edge(node,"source_of","origin:"+r["origin"],key)
        for topic in sorted(set(r["topics"])):
            self._edge(node,"tool_for" if r["kind"]=="tool" else "related_topic","topic:"+topic,key)
        if r["origin"].startswith("card:") and "referência de descoberta: " in r["provenance"]:
            origin=r["provenance"].split("referência de descoberta: ",1)[1].split(";",1)[0]
            self._edge(node,"source_of","origin:"+origin,key)
        # Mirror only canonical curated metadata; a stale/conflicting mirror is
        # never authority. Retrieval rehydrates against the current ledger.
        if r["status"]=="catalogued":
            self.memory._append("A","shared",0,"alexandria_catalogue",key,{"id":key,**r})
        return key

    def ingest(self,batch,records):
        if not isinstance(batch,str) or not batch or len(batch)>256 or not isinstance(records,list) or len(records)>1000:
            raise ValueError("Invalid batch")
        records=[validate_record(r) for r in records]
        digest=hash_obj(records)
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            previous=self.db.execute("SELECT digest FROM alex_batch WHERE id=?",(batch,)).fetchone()
            if previous and previous[0]!=digest:
                raise ValueError("Batch identifier reused with different contents")
            if not previous:
                for r in records:
                    self._record(r)
                self.db.execute("INSERT INTO alex_batch VALUES(?,?,?)",(batch,digest,len(records)))
        return self.status()

    def bootstrap(self):
        seed=read_seed()
        if seed["version"]!=VERSION or tuple(seed["domains"])!=DOMAINS:
            raise ValueError("Incompatible seed catalog")
        return self.ingest("alexandria-seed-"+VERSION,seed["records"])

    def records(self,*,include_pending=False):
        rows=[]
        for row in self.db.execute("SELECT * FROM alex_record ORDER BY origin,revision,id"):
            raw=json.loads(row["body"])
            if hash_obj(raw)!=row["id"] or raw["origin"]!=row["origin"] or raw["revision"]!=row["revision"]:
                raise ValueError("Catalog integrity failure")
            validate_record(raw)
            rows.append({"id":row["id"],**raw})
        active,conflicts=latest_records(rows)
        out=[r for r in active if r["status"]=="catalogued" or include_pending]
        if include_pending:
            out.extend({**r,"status":"quarantine_conflict"} for r in conflicts)
        return sorted(out,key=lambda r:(r["origin"],r["id"]))

    def import_research(self):
        # Queue tracks origin, contradictory contributions and routines.
        # Summaries become review candidates, never trusted facts.
        records=[]
        skipped=0
        entries=queue(self.memory)
        for entry in entries:
            state=entry["status"]
            for raw in entry["records"]:
                url=raw["source"]
                if url.startswith("doi:"):
                    url="https://doi.org/"+url[4:]
                if not url.startswith("https://"):
                    skipped+=1
                    continue
                # Different contradictory hypotheses retain separate provenance.
                domain="fronteiras" if raw["topic"]!="technology" else "computacao"
                # Include claim and method so replicated routine summaries do not
                # inflate counts or collide with different methods.
                key=hash_obj([entry["lineage"],raw["source"],raw["claim"],raw["method"]])
                records.append({"origin":"atlas:"+key,"revision":1,"title":"Pesquisa ATLAS: "+raw["topic"],
                    "domain":domain,"topics":[raw["topic"]],"kind":"research_candidate","url":url,
                    "summary":raw["claim"],"license":"review_required","status":state,
                    "provenance":entry["lineage"]+" | "+raw["method"][:250]})
        # Exact duplicate reports in multiple routines count only once.
        records=list({hash_obj(r):r for r in records}.values())
        records.sort(key=hash_obj)
        return {**self.ingest("atlas-intake:"+hash_obj(records),records),"intake_lineages":len(entries),"skipped_non_https":skipped}

    @staticmethod
    def _actor(actor):
        if actor not in ACTORS:
            raise ValueError("Unknown identity")

    def _private(self,actor,cycle,body):
        key=hash_obj([actor,cycle,body])
        self.db.execute("INSERT OR IGNORE INTO alex_private VALUES(?,?,?,?)",(key,actor,cycle,canonical(body)))
        return key

    def private_history(self,actor):
        self._actor(actor)
        out=[]
        for row in self.db.execute("SELECT * FROM alex_private WHERE actor=? ORDER BY cycle,id",(actor,)):
            body=json.loads(row["body"])
            if hash_obj([actor,row["cycle"],body])!=row["id"]:
                raise ValueError("Private ledger integrity failure")
            out.append({"id":row["id"],"cycle":row["cycle"],**body})
        return out

    def graph(self,*,include_pending=False):
        active={r["id"] for r in self.records(include_pending=include_pending)}
        out=[]
        for row in self.db.execute("SELECT * FROM alex_edge ORDER BY id"):
            data=[row[k] for k in ("subject","relation","object","evidence")]
            if hash_obj(data)!=row["id"]:
                raise ValueError("Graph integrity failure")
            if row["evidence"] in active:
                out.append(dict(row))
        return out

    def search(self,actor,question,*,cycle=0,limit=8,graph=True,include_pending=False,record=True):
        self._actor(actor)
        if not isinstance(question,str) or not question.strip() or len(question)>MAX_QUERY or type(cycle) is not int or cycle<0:
            raise ValueError("Invalid query")
        if type(limit) is not int or not 1<=limit<=MAX_RESULTS:
            raise ValueError("Invalid result limit")
        rows=self.records(include_pending=include_pending)
        ranked=rank_text(rows,question,fields=lambda r:(
            r["title"]+" "+r["domain"]+" "+" ".join(r["topics"]),r["summary"]))
        selected=ranked[:limit]
        if graph and selected:
            # One bounded hop via shared topic, with direct seeds preserved.
            seed_topics=set(t for r in selected[:max(1,limit//2)] for t in r["topics"])
            adjacent=[r for r in rows if r not in selected and seed_topics.intersection(r["topics"])]
            adjacent.sort(key=lambda r:(-len(seed_topics.intersection(r["topics"])),r["id"]))
            direct=selected[:max(1,limit//2)]
            selected=(direct+adjacent+selected[max(1,limit//2):])[:limit]
        if record:
            with self.db:
                self._private(actor,cycle,{"kind":"retrieval","query":question,
                    "sources":[r["id"] for r in selected],"method":"graph" if graph else "lexical"})
        return selected

    def connect(self,actor,first,last,*,cycle=0):
        self._actor(actor)
        if type(cycle) is not int or cycle<0 or not all(isinstance(t,str) and 0<len(t)<=100 for t in (first,last)):
            raise ValueError("Invalid connection request")
        edges=self.graph()
        pairs=[(r["subject"],r["object"]) for r in edges]
        paths,visits=bounded_paths(pairs+[(v,u) for u,v in pairs],"topic:"+first,"topic:"+last,max_depth=4)
        supporting={r["evidence"] for r in edges for path in paths
                    if (r["subject"],r["object"]) in list(zip(path,path[1:],strict=False))
                    or (r["object"],r["subject"]) in list(zip(path,path[1:],strict=False))}
        result={"paths":[list(p) for p in paths],"sources":sorted(supporting),"visits":visits,
                "status":"association_not_causal_evidence"}
        with self.db:
            self._private(actor,cycle,{"kind":"connection","topics":[first,last],**result})
        return result

    def rehydrate(self,records):
        """Optional MNEMOS/Qdrant results can never override current SQLite."""
        active={r["id"]:r for r in self.records()}
        out=[]
        for row in records:
            if row.get("kind")=="alexandria_catalogue":
                key=row.get("body",{}).get("id")
                if key in active and active[key] not in out:
                    out.append(active[key])
        return out

    def attach_trial(self,event):
        """Called inside META's atomic checkpoint transaction; citations only."""
        actor=event["actor"]
        cycle=event["cycle"]
        question=HABITAT_QUERIES[event["domain"]]
        rows=self.search(actor,question,cycle=cycle,limit=4,record=False)
        return self._private(actor,cycle,{"kind":"trial_sources","trial":event["origin"],"domain":event["domain"],
                    "sources":[r["id"] for r in rows],"status":"reading_candidates_not_model_evidence"})

    def feedback(self,actor,cycle,source_ids,assessment,*,share=False):
        self._actor(actor)
        if type(cycle) is not int or cycle<0 or assessment not in ("useful","uncertain","contradicted"):
            raise ValueError("Invalid feedback")
        if not isinstance(source_ids,list) or not source_ids or len(source_ids)>MAX_RESULTS:
            raise ValueError("Invalid source selection")
        active={r["id"] for r in self.records()}
        if len(set(source_ids))!=len(source_ids) or not set(source_ids)<=active:
            raise ValueError("Unknown or unavailable evidence")
        data={"kind":"feedback","sources":sorted(source_ids),"assessment":assessment,
              "status":"actor_report_not_independent_validation"}
        with self.db:
            key=self._private(actor,cycle,data)
            if share:
                self.memory._append(actor[0],"shared",cycle,"alexandria_feedback",key,{"actor":actor,**data})
        return key

    def status(self):
        rows=self.records(include_pending=True)
        usable=self.records()
        return {"version":VERSION,"identities":len(ACTORS),"domains":len(DOMAINS),
            "covered_domains":len({r["domain"] for r in usable}),
            "records":len(rows),"available":len(usable),"kinds":dict(Counter(r["kind"] for r in rows)),
            "statuses":dict(Counter(r["status"] for r in rows)),"edges":len(self.graph()),
            "batches":self.db.execute("SELECT COUNT(*) FROM alex_batch").fetchone()[0],
            "private_events":self.db.execute("SELECT COUNT(*) FROM alex_private").fetchone()[0],
            "catalog_digest":hash_obj(usable)}


def initialize(memory):
    lib=Alexandria(memory)
    lib.bootstrap()
    return lib


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--db",default="nexus-alexandria.sqlite3")
    p.add_argument("--query")
    p.add_argument("--actor",choices=ACTORS,default="A")
    p.add_argument("--cycle",type=int,default=0)
    p.add_argument("--limit",type=int,default=8)
    p.add_argument("--lexical",action="store_true")
    p.add_argument("--import-atlas",action="store_true")
    p.add_argument("--history",action="store_true")
    p.add_argument("--graph",action="store_true")
    p.add_argument("--connect",nargs=2,metavar=("TOPIC","TOPIC"))
    p.add_argument("--semantic",action="store_true")
    p.add_argument("--feedback-source",action="append")
    p.add_argument("--assessment",choices=("useful","uncertain","contradicted"))
    p.add_argument("--share",action="store_true")
    p.add_argument("--import-catalog",type=Path,help="Explicit curator-reviewed JSON batch")
    a=p.parse_args()
    with Memory(a.db) as m:
        lib=initialize(m)
        intake=lib.import_research() if a.import_atlas else None
        if a.import_catalog:
            raw=json.loads(a.import_catalog.read_text(encoding="utf-8"))
            lib.ingest(raw["batch_id"],raw["records"])
        if a.query and a.semantic:
            if not a.query.strip() or len(a.query)>MAX_QUERY or a.cycle<0 or not 1<=a.limit<=MAX_RESULTS:
                raise ValueError("Invalid semantic query")
            from atlas.worlds.mnemos import SemanticIndex
            idx=SemanticIndex(namespace=str(Path(a.db).resolve()))
            result=lib.rehydrate(idx.query(m,a.actor[0],a.query,limit=a.limit))
            # No external calls except explicitly requested loopback query.
            with lib.db:
                lib._private(a.actor,a.cycle,{"kind":"retrieval","query":a.query,"sources":[r["id"] for r in result],"method":"semantic"})
        elif a.query:
            result=lib.search(a.actor,a.query,cycle=a.cycle,limit=a.limit,graph=not a.lexical)
        elif a.connect:
            result=lib.connect(a.actor,*a.connect,cycle=a.cycle)
        elif a.feedback_source:
            if not a.assessment:
                p.error("--assessment is required with --feedback-source")
            result={"feedback_id":lib.feedback(a.actor,a.cycle,a.feedback_source,a.assessment,share=a.share)}
        elif a.history:
            result=lib.private_history(a.actor)
        elif a.graph:
            result=lib.graph()
        else:
            result=intake if intake is not None else lib.status()
        print(json.dumps(result,ensure_ascii=False,indent=2))

if __name__=="__main__":
    main()
