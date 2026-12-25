import unittest

from atlas.worlds.alexandria import initialize
from atlas.worlds.mnemos import Memory, SemanticIndex, hash_obj
from atlas.worlds.nexus_local import LocalSemanticBridge


class FakeIndex:
    def __init__(self,model,namespace,timeout):
        self.model=model
        self.collection="test_"+hash_obj([namespace,model])[:20]
        self.state=FakeIndex.state

    def call(self,service,method,path,body=None):
        if not self.state["online"]:
            raise OSError("connection refused")
        if service=="ollama" and path=="/api/tags":
            return {"models":[{"name":"embeddinggemma:latest","size":100,
                               "digest":"a"*64,"remote_host":self.state["remote"]}]}
        if path=="/collections":
            return {"result":{"collections":[]}}
        if path.endswith("?wait=true"):
            self.state["points"][self.collection]=body["points"]
            return {"status":"ok","result":{"status":"completed"}}
        if path.endswith("/points/query"):
            return {"result":{"points":self.state["points"][self.collection]}}
        if path=="/collections/"+self.collection:
            return {"result":{"config":{"params":{"vectors":{"size":3,"distance":"Cosine"}}}}}
        raise AssertionError(path)

    def ensure(self,size):
        assert size==3

    def embed(self,text):
        self.state["texts"].append(text)
        return [1.,0.,.5]


class LocalBridgeTests(unittest.TestCase):
    def setUp(self):
        FakeIndex.state={"online":True,"remote":"","points":{},"texts":[]}

    def test_sync_query_and_privacy(self):
        with Memory(":memory:") as m:
            lib=initialize(m)
            m.append("A","private",0,"secret","test",{"text":"private-secret-123"})
            lib.search("A","hidden-query-456")
            bridge=LocalSemanticBridge(lib,index_factory=FakeIndex)
            self.assertTrue(bridge.health()["ready"])
            report=bridge.sync()
            self.assertEqual(report["indexed"],len(lib.records()))
            self.assertEqual(report["status"],"indexed_and_query_verified")
            pts=FakeIndex.state["points"][report["collection"]]
            self.assertEqual(set(p["payload"]["record_id"] for p in pts),{r["id"] for r in lib.records()})
            self.assertFalse(any("private-secret-123" in t or "hidden-query-456" in t for t in FakeIndex.state["texts"]))
            pts.insert(0,{"payload":{"catalog_digest":"stale","record_id":pts[0]["payload"]["record_id"]}})
            pts.insert(0,{"payload":{"catalog_digest":report["catalog_digest"],"record_id":"invalid"}})
            rows=bridge.query("B","fotônica",limit=3)
            self.assertEqual(len(rows),3)
            self.assertEqual(len(lib.private_history("B")),1)
            self.assertNotIn("query",m.read("B","alexandria_local_sync",shared=True)[0]["body"])

    def test_unavailable_or_remote_no_writes(self):
        with Memory(":memory:") as m:
            bridge=LocalSemanticBridge(initialize(m),index_factory=FakeIndex)
            FakeIndex.state["remote"]="https://remote.example"
            self.assertFalse(bridge.health()["ready"])
            with self.assertRaises(RuntimeError):
                bridge.sync()
            FakeIndex.state["online"]=False
            self.assertFalse(bridge.health()["ready"])
            self.assertEqual(FakeIndex.state["points"],{})
            self.assertEqual(m.read("A","alexandria_local_sync",shared=True),[])
        with self.assertRaises(ValueError):
            SemanticIndex("embeddinggemma:cloud")
