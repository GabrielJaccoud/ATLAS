"""Create the reproducible, offline results viewer for NEXUS Integration."""
import json
from collections import Counter
from pathlib import Path

from atlas.worlds.integration import IntegrationConfig, REGIMES, simulate

root = Path(__file__).resolve().parents[1]
archive = json.loads((root/"docs/research/integration-benchmark-v0.5.json").read_text())
criteria = Counter(row["criterion"] for row in archive["criteria_results"])
met = Counter(row["criterion"] for row in archive["criteria_results"] if row["met"])
samples = {}
for regime in REGIMES:
    result = simulate(IntegrationConfig(regime=regime, latent_channel=regime=="injected_control"))
    keys = ("t", "tension", "phase", "target", "neural", "attention", "implicit_memory",
            "energy", "redox", "neural_optical", "autonomic", "latent_readout",
            "material_visible", "material_reserve")
    trace = []
    for row in result["trace"]:
        selected = {key: round(row[key], 6) if isinstance(row[key], float) else row[key] for key in keys}
        selected["forecasts"] = {key: round(row["forecasts"][key], 6) for key in ("memory", "embodied")}
        selected["observations"] = row["observations"]
        trace.append(selected)
    samples[regime] = {"trace": trace, "ledger": result["material_ledger"],
                       "reliability": result["calibrated_reliability"], "states": result["state_count"]}
payload = {"metrics": archive["metrics"], "seed_count": archive["seed_count"],
           "runs": archive["total_model_runs"], "criteria": archive["criteria"],
           "met": archive["met"], "not_met": archive["not_met"],
           "checks": [{"name": key, "total": count, "met": met[key]} for key, count in criteria.items()],
           "samples": samples, "external_validation": False}

html = """<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>ATLAS NEXUS · INTEGRATION</title>
<style>
:root{color-scheme:dark;--bg:#0b121c;--panel:#14212e;--line:#314252;--ink:#eef5fa;--muted:#aabac8;--teal:#65e1ca;--gold:#e5bc7e}*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:14px/1.5 system-ui,sans-serif}main{max-width:1200px;padding:24px;margin:auto}header{border-bottom:1px solid var(--line);padding:0 0 19px}h1{font-size:clamp(34px,7vw,62px);margin:0;letter-spacing:-.05em}h2{font-size:20px;margin:0 0 12px}p{color:var(--muted);margin:6px 0 12px}a{color:var(--teal)}.brand{color:var(--gold);font-weight:700;letter-spacing:.2em}.note{border-left:3px solid var(--gold);padding:12px;background:#33291f;margin:16px 0}.grid{display:grid;grid-template-columns:repeat(4,1fr);gap:10px}.panel,.card{background:var(--panel);border:1px solid var(--line);padding:15px;border-radius:12px;min-width:0}.card b{font-size:26px;color:var(--teal);display:block;font-variant-numeric:tabular-nums}.panel{margin-top:14px}.tools{display:flex;align-items:center;gap:10px;flex-wrap:wrap;margin:10px 0}select,button{background:#0c1823;border:1px solid var(--line);color:var(--ink);padding:8px;border-radius:7px;font:inherit}button{cursor:pointer}input[type=range]{width:min(380px,100%);accent-color:var(--teal)}.scroll{overflow:auto}table{border-collapse:collapse;width:100%;font-size:13px;white-space:nowrap}td,th{border-bottom:1px solid var(--line);padding:7px;text-align:left;font-variant-numeric:tabular-nums}th{color:var(--muted)}.good{color:var(--teal)}.bad{color:#ffb49e}.legend{display:flex;gap:14px;flex-wrap:wrap;font-size:12px}.split{display:grid;grid-template-columns:1.15fr 1fr;gap:14px}canvas{width:100%;height:220px;display:block}.status{color:var(--gold)}@media(max-width:760px){main{padding:16px 11px}.grid{grid-template-columns:repeat(2,1fr)}.split{grid-template-columns:1fr}canvas{height:190px}}
</style></head><body><main><header><div class="brand">ATLAS NEXUS</div><h1>Integration v0.5</h1><p>Organismo · memória · percepção · tensão · ambiente virtual</p><a href="aggregate-lab.html">Aggregate v0.4</a> · <a href="guardian-lab.html">Guardião v0.6</a></header>
<div class="note">Laboratório de resultados arquivados. Todos os sinais, alvos e créditos são simulados. O controle positivo contém um sinal injetado, não uma detecção de comunicação anômala. O painel reproduz as execuções Python, não executa um novo organismo no navegador.</div>
<div class="grid" id="stats"></div>
<section class="panel"><h2>Comparação por regime</h2>
<div class="tools"><label for="regime">Regime</label><select id="regime"></select><button id="export">Exportar resultados JSON</button></div>
<p id="explain"></p><div class="scroll"><table><thead><tr><th>Estratégia</th><th>Brier ↓</th><th>Acurácia</th><th>Cobertura</th><th>Custo ↓</th></tr></thead><tbody id="scores"></tbody></table></div></section>
<div class="split"><section class="panel"><h2>Trajetória sincronizada</h2><p>Semente 50923 · 120 instantes · reprodução registrada</p><div class="legend"><span style="color:#e5bc7e">Alvo virtual</span><span style="color:#65e1ca">Memória</span><span style="color:#a8aeff">Corporificado</span><span style="color:#ffb49e">Tensão</span></div><canvas id="chart" aria-label="Trajetória temporal de alvo, posterior, tensão"></canvas><div class="tools"><label for="tick">Instante</label><input id="tick" type="range" min="0" max="119" value="119"><button id="play">Reproduzir</button></div><p id="tickinfo" class="status" role="status"></p></section>
<section class="panel"><h2>Estado do organismo</h2><p>Grandezas normalizadas e créditos virtuais no instante selecionado.</p><div class="scroll"><table><tbody id="state"></tbody></table></div></section></div>
<section class="panel"><h2>Critérios e ablações</h2><p>Resultados negativos são mantidos; cada comparação de desempenho é uma medição sintética, não um teste de software.</p><div class="scroll"><table><thead><tr><th>Critério</th><th>Atingidos</th><th>Não atingidos</th></tr></thead><tbody id="checks"></tbody></table></div></section>
</main><script type="application/json" id="dataset">PAYLOAD</script><script>
const data=JSON.parse(document.getElementById("dataset").textContent),$=id=>document.getElementById(id),el=(tag,value)=>{const e=document.createElement(tag);if(value!==undefined)e.textContent=value;return e},num=v=>Number(v).toFixed(4);
const labels={low:"Tensão baixa",medium:"Tensão média",high:"Tensão alta",shared_artifact:"Artefato compartilhado",blind_shift:"Inversão não anunciada",injected_control:"Controle positivo injetado",ramp:"Rampa baixa → média → alta"},names={sensory:"Sensor único",naive:"Fusão ingênua",adaptive:"Fusão calibrada",memory:"Memória temporal",embodied:"Feedback corporificado"};
const explanations={low:"Condições sintéticas estáveis.",medium:"Ruído e tensão intermediários.",high:"Sensores com menor informação.",shared_artifact:"Elétrico e óptico repetem a mesma evidência; a fusão calibrada desconta a duplicação conhecida.",blind_shift:"Sinais são invertidos depois da calibração, sem aviso; o erro não deve ser ocultado.",injected_control:"Canal extra artificialmente correlacionado com o alvo; apenas controle de sensibilidade.",ramp:"Três contextos sucessivos, calibrados antecipadamente; a mudança hormonal é um contexto acelerado, não cinética real."};
for(const [key,label] of Object.entries(labels)){const o=el("option",label);o.value=key;$("regime").append(o)}
for(const [label,value] of [["Execuções",data.runs],["Sementes",data.seed_count],["Critérios atingidos",data.met],["Não atingidos",data.not_met]]){const c=el("div");c.className="card";c.append(el("b",value),el("span",label));$("stats").append(c)}
function row(target,values){const tr=el("tr");for(const v of values)tr.append(el("td",v));target.append(tr);return tr}
for(const check of data.checks){const tr=row($("checks"),[check.name,check.met+"/"+check.total,check.total-check.met]);tr.lastChild.className=check.met===check.total?"good":"bad"}
let timer=null;function sample(){return data.samples[$("regime").value]}
function show(){const key=$("regime").value;$("explain").textContent=explanations[key];$("scores").replaceChildren();for(const [mode,m] of Object.entries(data.metrics[key]))row($("scores"),[names[mode],num(m.brier),Math.round(100*m.accuracy)+"%",Math.round(100*m.coverage)+"%",num(m.decision_cost)]);draw()}
function draw(){const trace=sample().trace,i=Number($("tick").value),r=trace[i],canvas=$("chart"),rect=canvas.getBoundingClientRect(),scale=window.devicePixelRatio||1;canvas.width=Math.max(1,Math.floor(rect.width*scale));canvas.height=Math.max(1,Math.floor(rect.height*scale));const ctx=canvas.getContext("2d");ctx.scale(scale,scale);const w=rect.width,h=rect.height;ctx.strokeStyle="#314252";ctx.lineWidth=1;for(let n=0;n<=4;n++){let y=8+(h-16)*n/4;ctx.beginPath();ctx.moveTo(0,y);ctx.lineTo(w,y);ctx.stroke()}let x=k=>k*w/(trace.length-1),y=v=>8+(h-16)*(1-v);for(const [color,access] of [["#e5bc7e",a=>a.target],["#65e1ca",a=>a.forecasts.memory],["#a8aeff",a=>a.forecasts.embodied],["#ffb49e",a=>a.tension]]){ctx.strokeStyle=color;ctx.lineWidth=1.5;ctx.beginPath();trace.forEach((t,k)=>{if(k===0)ctx.moveTo(x(k),y(access(t)));else ctx.lineTo(x(k),y(access(t)))});ctx.stroke()}ctx.strokeStyle="#fff";ctx.beginPath();ctx.moveTo(x(i),0);ctx.lineTo(x(i),h);ctx.stroke();$("tickinfo").textContent=r.t.toFixed(2)+" s · fase "+r.phase+" · alvo "+r.target;const st=$("state");st.replaceChildren();for(const [label,v] of [["Tensão",r.tension],["Atividade sensorial",r.neural],["Atenção",r.attention],["Memória neural implícita",r.implicit_memory],["Memória de previsão",r.forecasts.memory],["Energia neural",r.energy],["Redox",r.redox],["Óptico neural virtual",r.neural_optical],["Autonômico",r.autonomic],["Estado latente",r.latent_readout],["Créditos visíveis",r.material_visible],["Créditos em reserva",r.material_reserve]])row(st,[label,num(v)])}
$("regime").onchange=show;$("tick").oninput=draw;window.addEventListener("resize",draw);$("play").onclick=()=>{if(timer!==null){clearInterval(timer);timer=null;$("play").textContent="Reproduzir";return}$("tick").value=0;$("play").textContent="Pausar";draw();timer=setInterval(()=>{const n=Number($("tick").value)+1;$("tick").value=Math.min(119,n);draw();if(n>=119){clearInterval(timer);timer=null;$("play").textContent="Reproduzir"}},70)};
$("export").onclick=()=>{const url=URL.createObjectURL(new Blob([JSON.stringify(data,null,2)],{type:"application/json"})),a=el("a");a.href=url;a.download="atlas-nexus-integration-v0.5.json";a.click();setTimeout(()=>URL.revokeObjectURL(url),1000)};show();
</script></body></html>"""
html = html.replace("PAYLOAD", json.dumps(payload, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/"))
(root/"apps/mobile/public/integration-lab.html").write_text(html, encoding="utf-8")
