"""Explicit, loopback-only Ollama/Qdrant bridge for the active Alexandria catalog.

No downloads, external providers, private memories, or automatic network calls.
A successful health probe is not an embedding/indexing verification.
"""
from __future__ import annotations

import argparse
import json
import math
import re
import uuid
from pathlib import Path

from atlas.worlds.alexandria import MAX_QUERY, MAX_RESULTS, initialize
from atlas.worlds.forge import ACTORS
from atlas.worlds.mnemos import Memory, SemanticIndex, canonical, hash_obj

VERSION="0.19.0"
DEFAULT_MODEL="embeddinggemma"
MAX_INDEX=2000


class LocalSemanticBridge:
    def __init__(self,library,model=DEFAULT_MODEL,*,timeout=10,index_factory=SemanticIndex):
        self.library=library
        self.model=model
        self.namespace="alexandria:"+str(Path(library.memory.path).resolve())
        self._factory=index_factory
        self._timeout=timeout
        self.probe=index_factory(model,namespace=self.namespace,timeout=timeout)

    def health(self):
        report={"ollama":{"status":"unavailable"},"qdrant":{"status":"unavailable"},
                "model":{"name":self.model,"status":"unverified"},"ready":False}
        try:
            data=self.probe.call("ollama","GET","/api/tags")
            if not isinstance(data.get("models"),list):
                raise ValueError("Invalid Ollama tags response")
            report["ollama"]["status"]="reachable"
            names={self.model,self.model+":latest"} if ":" not in self.model else {self.model}
            matches=[r for r in data["models"] if isinstance(r,dict) and
                     (r.get("name") in names or r.get("model") in names)]
            # Refuse cloud aliases, remote metadata and absent local weights.
            local=[r for r in matches if not r.get("remote_model") and not r.get("remote_host")
                   and type(r.get("size")) is int and r["size"]>0 and
                   isinstance(r.get("digest"),str) and re.fullmatch(r"[a-fA-F0-9]{64}",r["digest"])]
            if local:
                report["model"]={"name":local[0].get("name") or local[0]["model"],
                                 "digest":local[0]["digest"],"status":"local_available"}
            else:
                report["model"]["status"]="not_installed_or_not_local"
        except (OSError,ValueError,KeyError,TypeError) as e:
            report["ollama"]["error"]=str(e)[:200]
        try:
            data=self.probe.call("qdrant","GET","/collections")
            if not isinstance(data.get("result",{}).get("collections"),list):
                raise ValueError("Invalid Qdrant collections response")
            report["qdrant"]["status"]="reachable"
        except (OSError,ValueError,KeyError,TypeError) as e:
            report["qdrant"]["error"]=str(e)[:200]
        report["ready"]=report["ollama"]["status"]=="reachable" and report["qdrant"]["status"]=="reachable" and report["model"]["status"]=="local_available"
        return report

    def _context(self):
        state=self.health()
        if not state["ready"]:
            raise RuntimeError("Local bridge not ready: "+canonical(state))
        rows=self.library.records()
        if not rows or len(rows)>MAX_INDEX:
            raise ValueError("Catalog outside current indexing budget")
        digest=hash_obj(rows)
        # Separate collections when catalog or model weights change; do not
        # overwrite existing collections or delete unrelated user data.
        namespace=self.namespace+":"+digest+":"+state["model"]["digest"]
        index=self._factory(state["model"]["name"],namespace=namespace,timeout=self._timeout)
        return state,index,rows,digest

    @staticmethod
    def content(row):
        # No query trail, personal data, pending research, or other MNEMOS kinds.
        return canonical({k:row[k] for k in ("title","summary","topics","domain","kind")})

    @staticmethod
    def vector(index,text):
        v=index.embed(text)
        if not isinstance(v,list) or not v or not any(v) or len(v)>8192 or any(
            type(x) not in (int,float) or not math.isfinite(x) for x in v
        ):
            raise ValueError("Invalid embedding")
        return v

    def sync(self):
        state,index,rows,digest=self._context()
        points=[]
        size=None
        for r in rows:
            v=self.vector(index,self.content(r))
            if size is None:
                size=len(v)
                index.ensure(size)
            if len(v)!=size:
                raise ValueError("Embedding dimension changed")
            points.append({"id":str(uuid.uuid5(uuid.NAMESPACE_URL,r["id"])),"vector":v,
                           "payload":{"record_id":r["id"],"catalog_digest":digest}})
        # Explicit sync; response must confirm completed operation.
        for i in range(0,len(points),64):
            response=index.call("qdrant","PUT",f"/collections/{index.collection}/points?wait=true",
                                {"points":points[i:i+64]})
            if response.get("status")!="ok" or response.get("result",{}).get("status")!="completed":
                raise RuntimeError("Qdrant did not confirm completed upsert")
        # Verify that a real vector retrieval can recover a current record.
        probe=index.call("qdrant","POST",f"/collections/{index.collection}/points/query",
                         {"query":points[0]["vector"],"limit":5,"with_payload":True})
        valid={r["id"] for r in rows}
        if not any(p.get("payload",{}).get("record_id") in valid and
                   p.get("payload",{}).get("catalog_digest")==digest
                   for p in probe.get("result",{}).get("points",[])):
            raise RuntimeError("Indexed collection did not return current catalog")
        report={"version":VERSION,"status":"indexed_and_query_verified","model":state["model"]["name"],
                "model_digest":state["model"]["digest"],"collection":index.collection,
                "catalog_digest":digest,"indexed":len(points),"dimensions":size}
        # A successful receipt contains only public catalog metadata.
        self.library.memory.append("A","shared",0,"alexandria_local_sync",hash_obj(report),report)
        return report

    def query(self,actor,question,*,limit=8,cycle=0):
        if actor not in ACTORS or not isinstance(question,str) or not question.strip() or len(question)>MAX_QUERY:
            raise ValueError("Invalid query")
        if type(limit) is not int or not 1<=limit<=MAX_RESULTS or type(cycle) is not int or cycle<0:
            raise ValueError("Invalid query budget")
        _,index,rows,digest=self._context()
        # Read only; do not create collection or silently reindex.
        info=index.call("qdrant","GET",f"/collections/{index.collection}")
        v=self.vector(index,question)
        cfg=info["result"]["config"]["params"]["vectors"]
        if cfg["size"]!=len(v) or cfg["distance"].casefold()!="cosine":
            raise ValueError("Collection incompatible with local model")
        response=index.call("qdrant","POST",f"/collections/{index.collection}/points/query",
                            {"query":v,"limit":min(100,limit*4),"with_payload":True})
        active={r["id"]:r for r in rows}
        output=[]
        seen=set()
        for p in response["result"]["points"]:
            payload=p.get("payload",{})
            key=payload.get("record_id")
            if payload.get("catalog_digest")==digest and key in active and key not in seen:
                output.append(active[key])
                seen.add(key)
            if len(output)>=limit:
                break
        with self.library.db:
            self.library._private(actor,cycle,{"kind":"retrieval","query":question,
                "sources":[r["id"] for r in output],"method":"local_semantic","catalog_digest":digest})
        return output


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--db",default="nexus-meta.sqlite3")
    p.add_argument("--model",default=DEFAULT_MODEL)
    p.add_argument("--actor",choices=ACTORS,default="A")
    p.add_argument("--limit",type=int,default=8)
    group=p.add_mutually_exclusive_group()
    group.add_argument("--health",action="store_true")
    group.add_argument("--sync",action="store_true")
    group.add_argument("--query")
    a=p.parse_args()
    with Memory(a.db) as memory:
        lib=initialize(memory)
        bridge=LocalSemanticBridge(lib,a.model)
        if a.sync:
            result=bridge.sync()
        elif a.query:
            result=bridge.query(a.actor,a.query,limit=a.limit)
        else:
            result=bridge.health()
        print(json.dumps(result,indent=2,ensure_ascii=False))
        if not (a.sync or a.query) and not result["ready"]:
            raise SystemExit(2)


if __name__=="__main__":
    main()
