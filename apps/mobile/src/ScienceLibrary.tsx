import React, { useState } from "react";
import { atlasFetch } from "./api";

const methods = {
  abba: { label: "ABBA — contraste e deriva", values: "12,10,10,12", fields: "4 ou 8 leituras equidistantes" },
  bias_power: { label: "Poder com viés limitado", values: "3,1,0.25,0.05", fields: "efeito, erro padrão, limite de viés, alfa" },
  identifiability: { label: "Separação de hipóteses", values: "0,1,2,3", fields: "H0 mínimo, H0 máximo, H1 mínimo, H1 máximo" },
  instrument_calibration: { label: "Calibração linear", values: "0,10,1,21,11", fields: "referência 1, referência 2, leitura 1, leitura 2, leitura alvo" },
};
type Method = keyof typeof methods;

export default function ScienceLibrary({ connected }: { connected: boolean }) {
  const [method, setMethod] = useState<Method>("abba");
  const [values, setValues] = useState(methods.abba.values);
  const [result, setResult] = useState<unknown>(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  async function call(path: string, init?: RequestInit) {
    setBusy(true); setError(""); setResult(null);
    try { setResult(await atlasFetch<unknown>(path, init)); }
    catch (e) { setError(e instanceof Error ? e.message : String(e)); }
    finally { setBusy(false); }
  }
  function calculate() {
    const parsed = values.split(",").map(v => v.trim());
    if (parsed.some(v => !v || !Number.isFinite(Number(v)))) {
      setError("Informe números finitos separados por vírgula."); return;
    }
    void call("/research/science-library", { method: "POST", body: JSON.stringify({ method, values: parsed.map(Number) }) });
  }
  return <section className="atlas-surface feature-card">
    <span className="eyebrow">Pesquisa operacional · v1</span>
    <h3>Biblioteca científica</h3>
    <p>Calculadoras com pressupostos e limites. Simulação não constitui experimento físico.</p>
    <label>Método <select value={method} onChange={e => {
      const next = e.target.value as Method; setMethod(next); setValues(methods[next].values); setResult(null);
    }}>{Object.entries(methods).map(([key, item]) => <option key={key} value={key}>{item.label}</option>)}</select></label>
    <label>{methods[method].fields}<input value={values} onChange={e => setValues(e.target.value)} /></label>
    <div className="form-row">
      <button disabled={!connected || busy} onClick={calculate}>Calcular</button>
      <button className="secondary" disabled={!connected || busy} onClick={() => void call("/research/science-library")}>Catálogo e benchmark sintético</button>
      <button className="secondary" disabled={!connected || busy} onClick={() => void call("/research/global-dedup")}>Auditar fontes históricas</button>
    </div>
    {error && <p role="alert">{error}</p>}
    {result !== null && <pre aria-live="polite" style={{ whiteSpace: "pre-wrap", overflowWrap: "anywhere" }}>{JSON.stringify(result, null, 2)}</pre>}
  </section>;
}
