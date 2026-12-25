"""Explicit research intake and preregistered measurement agenda.

Documents are data, never instructions or executable code. No clinical,
physical, or metaphysical finding is inferred from this queue.
"""
from __future__ import annotations

import argparse
import json
import math
import unicodedata
from collections import defaultdict
from dataclasses import asdict, dataclass
from pathlib import Path
from statistics import mean

from atlas.worlds.mnemos import Memory, canonical, hash_obj

ROUTINES=("ATLAS Inteligência Estratégica","ATLAS Vigilância Crítica","ATLAS Fronteira do Conhecimento",
          "ATLAS Technology Lab","Ciência Interna","RIA","Engenharia Reversa","Gabriel")
KINDS=("proposal","simulation","instrumental","literature","engineering")
AGENDA={
    "consciousness":("Autorreconhecimento, metacognição e comportamento","calibração de incerteza e tarefa inédita",
                      "controle sem metacognição; nenhum indicador isolado prova experiência subjetiva"),
    "projections_dimensions":("Projeções e níveis de estado","transferência de estado e informação observável",
                              "controle isolado, cronologia e separação entre variáveis computacionais e dimensões físicas"),
    "telepathy":("Comunicação alegadamente sem canal conhecido","taxa de identificação de alvos aleatórios",
                  "alvos ocultos, cegamento, sham, controle de vazamento e registro independente"),
    "telekinesis":("Alteração de movimento sem contato","deslocamento ou força em aparato inerte",
                   "vibração, vento, eletricidade estática, controles cegos"),
    "teleportation":("Transferência de estado versus transporte material","integridade dos estados e balanço material",
                      "comparar canal clássico, controle sem canal; não confundir estado copiado com matéria transportada"),
    "materialization":("Materialização","balanço de massa e energia em sistema instrumental",
                       "calibração, deriva térmica e balanço de entradas e saídas"),
    "energy_healing":("Energia e interações biológicas","resposta de sistema inerte ou amostra não clínica",
                       "sham, temperatura e controles instrumentais; nenhuma recomendação terapêutica ou teste em pessoas"),
    "aura_magnetism":("Aura, magnetismo animal e campos","campo magnético e sinais ópticos",
                      "ruído de fundo, cegamento, fontes ambientais e sensores calibrados"),
    "biophotons":("Emissão óptica e comunicação","contagem de fótons e informação acima de controles",
                   "ruído escuro, bloqueio óptico, temperatura, embaralhamento e fontes comuns"),
}
INTAKE_TOPICS=tuple(AGENDA)+("technology",)
SCHEMA="""
CREATE TABLE IF NOT EXISTS research_batches(batch_id TEXT PRIMARY KEY,digest TEXT NOT NULL,producer TEXT NOT NULL,
 generated_at TEXT NOT NULL,findings INTEGER NOT NULL);
CREATE TRIGGER IF NOT EXISTS batches_no_update BEFORE UPDATE ON research_batches
BEGIN SELECT RAISE(ABORT,'immutable batch receipt'); END;
CREATE TRIGGER IF NOT EXISTS batches_no_delete BEFORE DELETE ON research_batches
BEGIN SELECT RAISE(ABORT,'immutable batch receipt'); END;
CREATE TABLE IF NOT EXISTS research_inbox(id TEXT PRIMARY KEY,lineage TEXT NOT NULL,payload TEXT NOT NULL);
CREATE TRIGGER IF NOT EXISTS inbox_no_update BEFORE UPDATE ON research_inbox
BEGIN SELECT RAISE(ABORT,'immutable intake'); END;
CREATE TRIGGER IF NOT EXISTS inbox_no_delete BEFORE DELETE ON research_inbox
BEGIN SELECT RAISE(ABORT,'immutable intake'); END;
"""


@dataclass(frozen=True)
class Contribution:
    routine: str
    lineage: str
    source: str
    kind: str
    topic: str
    claim: str
    method: str

    def __post_init__(self):
        if self.routine not in ROUTINES or self.kind not in KINDS or self.topic not in INTAKE_TOPICS:
            raise ValueError("Unknown routine, kind or topic")
        for value in (self.lineage,self.source,self.claim,self.method):
            if not isinstance(value,str) or not value.strip() or len(value)>4000:
                raise ValueError("Invalid intake field")

    @property
    def evidence_key(self):
        # Same original observation/report across routines is not new evidence.
        return hash_obj([self.lineage,self.source,self.kind,self.topic,self.claim,self.method])


def _insert(memory, records):
    for record in records:
        payload=asdict(record)
        key=hash_obj(payload)
        memory.db.execute("INSERT OR IGNORE INTO research_inbox VALUES(?,?,?)",(key,record.lineage,canonical(payload)))


def ingest(memory, raw):
    if not isinstance(raw,list) or len(raw)>1000:
        raise ValueError("Expected bounded contribution list")
    records=[Contribution(**r) for r in raw]
    memory.db.executescript(SCHEMA)
    with memory.db:
        _insert(memory,records)
    return queue(memory)


def normalize(value):
    return unicodedata.normalize("NFKD",value).encode("ascii","ignore").decode().casefold().strip()


def producer_name(value):
    slug=normalize(value)
    if slug in ("ria","engenharia reversa","ciencia interna","gabriel"):
        return {"ria":"RIA","engenharia reversa":"Engenharia Reversa","ciencia interna":"Ciência Interna","gabriel":"Gabriel"}[slug]
    for keys,routine in (
        (("fronteira",),"ATLAS Fronteira do Conhecimento"),
        (("vigilancia",),"ATLAS Vigilância Crítica"),
        (("technology","ciencia-interna","science"),"ATLAS Technology Lab"),
        (("estrategica","inteligencia","radar","fechamento"),"ATLAS Inteligência Estratégica"),
    ):
        if any(key in slug for key in keys):
            return routine
    raise ValueError("Unknown ATLAS producer")


def normalized_origin(value):
    key=value.strip()
    lower=key.casefold()
    for prefix in ("https://doi.org/","http://doi.org/","https://dx.doi.org/","doi:"):
        if lower.startswith(prefix):
            return "doi:"+key[len(prefix):].strip().casefold()
    if lower.startswith("10.") and "/" in key:
        return "doi:"+lower
    return key


def ingest_atlas_batch(memory, batch, topic="technology"):
    """Accept archived ATLAS Central packets as untrusted review candidates.

    Explicit topic assignment; never infer empirical status from source labels.
    Empty batches receive a receipt but no invented contribution.
    """
    if not isinstance(batch,dict) or topic not in INTAKE_TOPICS:
        raise ValueError("Invalid ATLAS batch or topic")
    for key in ("batch_id","producer","generated_at"):
        if not isinstance(batch.get(key),str) or not batch[key].strip() or len(batch[key])>512:
            raise ValueError("Missing batch metadata")
    findings=batch.get("findings")
    if not isinstance(findings,list) or len(findings)>1000:
        raise ValueError("Invalid findings")
    routine=producer_name(batch["producer"])
    records=[]
    for f in findings:
        if not isinstance(f,dict) or any(not isinstance(f.get(k),str) or not f[k].strip()
                                            for k in ("source_id","summary")):
            raise ValueError("Missing source or summary")
        origin=normalized_origin(f["source_id"])
        source=f.get("source_url") or f["source_id"]
        method="Reported source_type: "+str(f.get("source_type","unknown"))+"; evidence_class: "+str(f.get("evidence_class","unknown"))
        records.append(Contribution(routine,origin+"|"+topic,source,"proposal",topic,f["summary"],method))
    memory.db.executescript(SCHEMA)
    digest=hash_obj(batch)
    with memory.db:
        memory.db.execute("BEGIN IMMEDIATE")
        old=memory.db.execute("SELECT digest FROM research_batches WHERE batch_id=?",(batch["batch_id"],)).fetchone()
        if old and old[0]!=digest:
            raise ValueError("Batch ID reused with different content")
        memory.db.execute("INSERT OR IGNORE INTO research_batches VALUES(?,?,?,?,?)",
            (batch["batch_id"],digest,routine,batch["generated_at"],len(findings)))
        _insert(memory,records)
    return {"batch_id":batch["batch_id"],"digest":digest,"producer":routine,"findings":len(findings),"queue":queue(memory)}



def queue(memory):
    memory.db.executescript(SCHEMA)
    grouped=defaultdict(list)
    for row in memory.db.execute("SELECT * FROM research_inbox ORDER BY id"):
        raw=json.loads(row["payload"])
        if hash_obj(raw)!=row["id"] or raw["lineage"]!=row["lineage"]:
            raise ValueError("Corrupt contribution")
        grouped[row["lineage"]].append(Contribution(**raw))
    result=[]
    for lineage,records in sorted(grouped.items()):
        keys={r.evidence_key for r in records}
        result.append({"lineage":lineage,"status":"pending_review" if len(keys)==1 else "quarantine_conflict",
                       "routines":sorted({r.routine for r in records}),"topic":records[0].topic,
                       "evidence_keys":sorted(keys),"reported_kind":records[0].kind,
                       "records":[asdict(r) for r in records]})
    return result


def paired_test(pairs, seed, draws=1999):
    """Blinded paired difference randomization test (two-sided)."""
    import random
    if not 8<=len(pairs)<=10000 or not 99<=draws<=10000:
        raise ValueError("Invalid sample or permutation budget")
    if any(len(pair)!=2 or any(type(x) not in (int,float) or not math.isfinite(x) for x in pair) for pair in pairs):
        raise ValueError("Invalid measurement")
    diff=[a-b for a,b in pairs]
    effect=mean(diff)
    rng=random.Random(seed)
    threshold=abs(sum(diff))-1e-12
    count=sum(abs(sum(x if rng.getrandbits(1) else -x for x in diff))>=threshold for _ in range(draws))
    return {"pairs":len(pairs),"effect":effect,"p":(1+count)/(1+draws)}


def holm(results, alpha=.05):
    ordered=sorted(results,key=lambda k:results[k]["p"])
    rejected=set()
    for i,key in enumerate(ordered):
        if results[key]["p"]<=alpha/(len(ordered)-i):
            rejected.add(key)
        else:
            break
    return {k:{**v,"reject_null":k in rejected} for k,v in results.items()}


def calibration(seed=162501, repeats=30):
    """Generic synthetic injected-signal benchmark, not tests of the named phenomena."""
    import random
    totals={}
    for effect in (0.,.5,1.):
        rejected=0
        any_rejected=0
        for i in range(repeats):
            rng=random.Random(seed+i*1009)
            results={}
            for j,topic in enumerate(AGENDA):
                pairs=[(rng.gauss(effect,1.),rng.gauss(0,1.)) for _ in range(64)]
                results[topic]=paired_test(pairs,seed+i*1009+j,draws=499)
            adjusted=holm(results)
            hits=sum(r["reject_null"] for r in adjusted.values())
            rejected+=hits
            any_rejected+=hits>0
        totals[str(effect)]={"rejections":rejected,"tests":repeats*len(AGENDA),
                             "family_rejections":any_rejected,"families":repeats}
    return {"synthetic":True,"pairs_per_test":64,"draws":499,"effects_in_noise_sd":totals}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--db",default="nexus-habitat.sqlite3")
    inputs=p.add_mutually_exclusive_group()
    inputs.add_argument("--ingest")
    inputs.add_argument("--atlas-batch")
    p.add_argument("--topic",choices=INTAKE_TOPICS,default="technology")
    p.add_argument("--agenda",action="store_true")
    p.add_argument("--calibrate",action="store_true")
    a=p.parse_args()
    if a.agenda:
        result=AGENDA
    elif a.calibrate:
        result=calibration()
    else:
        with Memory(a.db) as m:
            if a.atlas_batch:
                result=ingest_atlas_batch(m,json.loads(Path(a.atlas_batch).read_text(encoding="utf-8")),a.topic)
            else:
                result=ingest(m,json.loads(Path(a.ingest).read_text(encoding="utf-8"))) if a.ingest else queue(m)
    print(json.dumps(result,indent=2,ensure_ascii=False))


if __name__=="__main__":
    main()
