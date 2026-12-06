import React, { useState } from "react";
import { atlasFetch } from "./api";

type Audit = {
  audit_id?: string;
  version: string;
  mode: string;
  status: string;
  as_of: string;
  pairs: Array<{ claims: string[]; status: string; relation: string }>;
  unavailable: Record<string, string>;
  uncovered: string[];
  skipped: Record<string, number>;
};

const labels: Record<string, string> = {
  internal_conflict: "Contradição interna",
  revision_difference: "Diferença entre versões — revisar",
  cross_document_conflict: "Divergência entre documentos",
  compatible: "Restrições compatíveis (não é confirmação)",
  internal: "Mesmo documento e versão",
  revision: "Versões do mesmo documento",
  shared_origin: "Origem compartilhada declarada",
  independence_unverified: "Independência não verificada",
  availability_unknown: "Disponibilidade desconhecida",
  after_cutoff: "Disponível após o corte",
  different_scope: "Escopo diferente",
  temporal_integrity: "Integridade temporal",
};

function example() {
  const common = {
    document_id: "boletim-ilustrativo", version: "1", source_group: "origem-ilustrativa",
    subject: "Terra", metric: "Kp", statistic: "maximo_diario", unit: "indice",
    modality: "forecast", valid_from: "2026-12-04T00:00:00Z",
    valid_until: "2026-12-05T00:00:00Z", available_at: "2026-12-03T12:00:00Z",
  };
  return [
    { ...common, claim_id: "tabela", excerpt: "Máximo previsto 5", operator: "eq", value: 5 },
    { ...common, claim_id: "narrativa", excerpt: "Máximo previsto inferior a 5", operator: "lt", value: 5 },
  ];
}

export default function EvidenceConsistencyLab({ connected }: { connected: boolean }) {
  const [raw, setRaw] = useState(() => JSON.stringify(example(), null, 2));
  const [mode, setMode] = useState("synthetic");
  const [cutoff, setCutoff] = useState("");
  const [save, setSave] = useState(false);
  const [result, setResult] = useState<Audit | null>(null);
  const [history, setHistory] = useState<Audit[] | null>(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  async function run() {
    setBusy(true); setError(""); setResult(null);
    try {
      const claims = JSON.parse(raw);
      if (!Array.isArray(claims)) throw new Error("Informe uma lista JSON de afirmações.");
      const data = await atlasFetch<Audit>("/research/evidence-consistency", {
        method: "POST",
        body: JSON.stringify({ claims, mode, save, ...(cutoff.trim() ? { as_of: cutoff.trim() } : {}) }),
      });
      setResult(data);
    } catch (e) { setError(e instanceof Error ? e.message : String(e)); }
    finally { setBusy(false); }
  }

  async function loadHistory() {
    setBusy(true); setError("");
    try {
      setHistory(await atlasFetch<Audit[]>("/research/evidence-consistency/history"));
    } catch (e) { setError(e instanceof Error ? e.message : String(e)); }
    finally { setBusy(false); }
  }

  return <section className="form-panel atlas-surface">
    <span className="eyebrow">Ciência interna · laboratório 0.1</span>
    <h3>Coerência das evidências</h3>
    <p>Compare afirmações normalizadas de uma mesma grandeza, unidade, estatística, janela e modalidade. Uma contradição pede revisão humana; compatibilidade não comprova verdade.</p>
    <p>O exemplo é sintético, inspirado no problema dos boletins. Não é releitura de um boletim real. Para casos documentais, informe os trechos originais, versão, origem e URL.</p>
    <div className="publication-fields">
      <label>Natureza do caso<select value={mode} onChange={e => { setMode(e.target.value); setResult(null); }}><option value="synthetic">Demonstração sintética</option><option value="documentary">Normalização documental manual</option></select></label>
      <label>Corte temporal (ISO-8601 UTC, opcional)<input value={cutoff} placeholder="Agora, se vazio" onChange={e => { setCutoff(e.target.value); setResult(null); }} /></label>
    </div>
    <details><summary>Como normalizar as afirmações</summary>
      <p>Use o mesmo subject, metric, statistic, unit, modality, valid_from e valid_until apenas quando realmente comparáveis. Preserve IDs únicos, document_id, version, source_group, source_url, excerpt e available_at. Use null para disponibilidade desconhecida. Operadores: eq (=), lt (&lt;), le (≤), gt (&gt;), ge (≥), range (intervalo fechado com upper). Valores numéricos finitos; não há conversão automática de unidades.</p>
    </details>
    <label>Afirmações (JSON editável)<textarea style={{ minHeight: "18rem", width: "100%", fontFamily: "monospace" }} value={raw} onChange={e => { setRaw(e.target.value); setResult(null); }} /></label>
    <label><input type="checkbox" checked={save} onChange={e => setSave(e.target.checked)} /> Registrar auditoria e seus dados no histórico privado do ATLAS</label>
    <div className="form-row">
      <button className="primary" disabled={!connected || busy} onClick={() => void run()}>{busy ? "Processando…" : "Auditar coerência"}</button>
      <button disabled={busy} onClick={() => { setRaw(JSON.stringify(example(), null, 2)); setMode("synthetic"); setCutoff(""); setSave(false); setResult(null); setError(""); }}>Restaurar exemplo</button>
      <button disabled={!connected || busy} onClick={() => void loadHistory()}>Consultar histórico</button>
    </div>
    {!connected && <p>Conecte sua sessão ATLAS para executar o motor.</p>}
    {error && <p role="alert" className="notice">{error}</p>}
    {result && <div aria-live="polite">
      <h4>{result.status === "review_required" ? "Revisão necessária" : "Nenhum conflito nos pares comparados"}</h4>
      <p>{result.mode === "synthetic" ? "Caso sintético" : "Caso documental normalizado"} · versão {result.version} · {result.audit_id ? "Registrado no histórico" : "Não salvo"}</p>
      {result.pairs.map((p, i) => <p key={i}><strong>{labels[p.status]}</strong>: {p.claims.join(" × ")} · {labels[p.relation]}</p>)}
      {Object.entries(result.unavailable).map(([id, why]) => <p key={id}>{id}: {labels[why]}</p>)}
      {result.uncovered.length > 0 && <p>Sem par comparável: {result.uncovered.join(", ")}</p>}
      {Object.entries(result.skipped).map(([why, count]) => <p key={why}>{labels[why]}: {count} par(es) não avaliados</p>)}
      <p>Não houve verificação física, inferência de independência nem promoção operacional.</p>
    </div>}
    {history && <div><h4>Últimas auditorias salvas</h4>{history.length === 0 ? <p>Nenhuma auditoria registrada.</p> : history.map(a => <details key={a.audit_id}><summary>{a.as_of} · {a.mode} · {a.status === "review_required" ? "Revisão necessária" : "Sem conflito nos pares comparados"}</summary><pre style={{ whiteSpace: "pre-wrap", overflowWrap: "anywhere" }}>{JSON.stringify(a, null, 2)}</pre></details>)}</div>}
  </section>;
}
