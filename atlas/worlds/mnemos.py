"""MNEMOS: local, append-only episodic memory and optional semantic retrieval.

SQLite is authoritative. Qdrant is a rebuildable index of explicit shared
records only. Retrieval never confers truth or authority on a record.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import sqlite3
import uuid
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import build_opener, HTTPRedirectHandler, ProxyHandler, Request

OWNERS = ("A", "B")
SCHEMA = """
CREATE TABLE IF NOT EXISTS memory(
 id TEXT PRIMARY KEY, owner TEXT NOT NULL CHECK(owner IN ('A','B')),
 scope TEXT NOT NULL CHECK(scope IN ('private','shared')),
 cycle INTEGER NOT NULL CHECK(cycle >= 0), kind TEXT NOT NULL, origin TEXT NOT NULL,
 body TEXT NOT NULL, UNIQUE(owner, scope, kind, origin, cycle, body)
);
CREATE INDEX IF NOT EXISTS memory_lookup ON memory(scope,owner,kind,cycle);
CREATE TRIGGER IF NOT EXISTS memory_no_update BEFORE UPDATE ON memory
BEGIN SELECT RAISE(ABORT, 'immutable memory'); END;
CREATE TRIGGER IF NOT EXISTS memory_no_delete BEFORE DELETE ON memory
BEGIN SELECT RAISE(ABORT, 'immutable memory'); END;
"""

def canonical(obj):
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":"), allow_nan=False)

def hash_obj(obj):
    return hashlib.sha256(canonical(obj).encode()).hexdigest()

class Memory:
    def __init__(self, path):
        self.path = str(path)
        self.db = sqlite3.connect(self.path, timeout=15)
        self.db.row_factory = sqlite3.Row
        self.db.executescript(SCHEMA)
        self.db.execute("PRAGMA journal_mode=WAL")
        self.db.execute("PRAGMA synchronous=FULL")

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.db.close()

    def append(self, owner, scope, cycle, kind, origin, body):
        with self.db:
            return self._append(owner, scope, cycle, kind, origin, body)

    def _append(self, owner, scope, cycle, kind, origin, body):
        """Internal insert participating in the caller's transaction."""
        if owner not in OWNERS or scope not in ("private", "shared"):
            raise ValueError("Invalid identity or scope")
        if type(cycle) is not int or cycle < 0 or not kind or not origin:
            raise ValueError("Missing provenance")
        raw = canonical(body)
        key = hash_obj([owner, scope, cycle, kind, origin, body])
        self.db.execute("INSERT OR IGNORE INTO memory VALUES(?,?,?,?,?,?,?)",
                        (key, owner, scope, cycle, kind, origin, raw))
        return key

    @staticmethod
    def decode(row):
        record = dict(row)
        record["body"] = json.loads(record["body"])
        if record["id"] != hash_obj([record[k] for k in ("owner","scope","cycle","kind","origin","body")]):
            raise ValueError("Memory integrity check failed")
        return record

    def read(self, reader, kind=None, *, through=None, shared=False):
        if reader not in OWNERS:
            raise ValueError("Unknown reader")
        sql = "SELECT * FROM memory WHERE (scope='shared'" if shared else "SELECT * FROM memory WHERE (owner=? AND scope='private'"
        params = [] if shared else [reader]
        sql += ")"
        if kind is not None:
            sql += " AND kind=?"
            params.append(kind)
        if through is not None:
            sql += " AND cycle<=?"
            params.append(through)
        sql += " ORDER BY cycle,rowid"
        return [self.decode(r) for r in self.db.execute(sql,params)]

    def search(self, reader, query, *, through=None, limit=10, shared=False):
        """Deterministic lexical retrieval, with explicit scope and time cutoff."""
        tokens = set(re.findall(r"\w+",query.casefold()))
        matches = []
        for record in self.read(reader, through=through, shared=shared):
            words = set(re.findall(r"\w+",canonical(record["body"]).casefold()))
            score = len(tokens & words)
            if score:
                matches.append((score,record))
        matches.sort(key=lambda x:(-x[0],-x[1]["cycle"],x[1]["id"]))
        return [row for _,row in matches[:limit]]

    def fingerprint(self, reader, *, shared=False):
        return hash_obj(self.read(reader, shared=shared))

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None

class SemanticIndex:
    """Opt-in loopback-only adapter; never indexes private organism memory.

    Uses separate collection per model and database namespace. HTTP proxies
    and redirects are disabled. Rejects cloud model names.
    """
    def __init__(self, model="embeddinggemma", namespace="nexus", *, timeout=30):
        if not re.fullmatch(r"[A-Za-z0-9_.:/-]+", model) or "cloud" in model.casefold():
            raise ValueError("Use an explicitly local embedding model")
        self.model = model
        self.collection = "mnemos_" + hash_obj([namespace,model])[:24]
        self.timeout = timeout
        self.http = build_opener(ProxyHandler({}),NoRedirect())

    def call(self, service, method, path, body=None):
        base = {"ollama":"http://127.0.0.1:11434","qdrant":"http://127.0.0.1:6333"}[service]
        data = None if body is None else canonical(body).encode()
        req = Request(base+path,data=data,method=method,headers={"Content-Type":"application/json"})
        with self.http.open(req,timeout=self.timeout) as response:
            return json.load(response)

    def embed(self, text):
        vectors = self.call("ollama","POST","/api/embed",{"model":self.model,"input":text})["embeddings"]
        vector = vectors[0]
        if not vector or any(type(x) not in (int,float) or not math.isfinite(x) for x in vector):
            raise ValueError("Invalid embedding")
        return vector

    def ensure(self, size):
        path = "/collections/"+self.collection
        try:
            info = self.call("qdrant","GET",path)
        except HTTPError as err:
            if err.code != 404:
                raise
            self.call("qdrant","PUT",path,{"vectors":{"size":size,"distance":"Cosine"}})
        else:
            cfg = info["result"]["config"]["params"]["vectors"]
            if cfg["size"] != size or cfg["distance"].casefold() != "cosine":
                raise ValueError("Index incompatible with embedding model")

    def index(self, memory):
        records = memory.read("A",shared=True)
        for r in records:
            vec = self.embed(canonical(r["body"]))
            self.ensure(len(vec))
            point = {"id":str(uuid.uuid5(uuid.NAMESPACE_URL,r["id"])),"vector":vec,
                     "payload":{"memory_id":r["id"],"scope":"shared"}}
            self.call("qdrant","PUT",f"/collections/{self.collection}/points?wait=true",{"points":[point]})
        return len(records)

    def query(self, memory, reader, question, *, through=None, limit=10):
        # Never trust payload text or even scope from the secondary index.
        # Rehydrate only from records the caller may read in SQLite.
        allowed = {r["id"]:r for r in memory.read(reader,shared=True,through=through)}
        if not allowed:
            return []
        vec = self.embed(question)
        self.ensure(len(vec))
        result = self.call("qdrant","POST",f"/collections/{self.collection}/points/query",
            {"query":vec,"limit":max(1,min(100,limit*4)),"with_payload":True,
             "filter":{"must":[{"key":"scope","match":{"value":"shared"}}]}})
        return [allowed[p["payload"]["memory_id"]] for p in result["result"]["points"]
                if p.get("payload",{}).get("memory_id") in allowed][:limit]

def health():
    s=SemanticIndex()
    out={}
    for name,path in (("ollama","/api/tags"),("qdrant","/collections")):
        try:
            s.call(name,"GET",path)
            out[name]="reachable"
        except (OSError,ValueError) as e:
            out[name]=f"unavailable: {e}"
    return out

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--db", default="mnemos.sqlite3")
    p.add_argument("--health",action="store_true")
    p.add_argument("--index",action="store_true")
    p.add_argument("--query")
    p.add_argument("--model",default="embeddinggemma")
    p.add_argument("--reader",choices=OWNERS,default="A")
    p.add_argument("--semantic",action="store_true")
    a=p.parse_args()
    if a.health:
        print(json.dumps(health(),indent=2))
        return
    with Memory(a.db) as m:
        idx=SemanticIndex(a.model,namespace=str(Path(a.db).resolve()))
        if a.index:
            print(f"Shared records indexed: {idx.index(m)}")
        if a.query is not None:
            rows=idx.query(m,a.reader,a.query) if a.semantic else m.search(a.reader,a.query,shared=True)
            print(json.dumps(rows,ensure_ascii=False,indent=2))

if __name__=="__main__":
    main()
