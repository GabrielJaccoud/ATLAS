"""Generate a standalone, read-only dashboard from synthetic benchmark data."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOC = ROOT / "docs/research"


def main():
    pilot=json.loads((DOC/"ecosystem-benchmark-v0.13.json").read_text())
    confirm=json.loads((DOC/"ecosystem-confirmation-v0.13.json").read_text())
    channels=json.loads((DOC/"ecosystem-channels-v0.13.json").read_text())
    data={"pilot":pilot["groups"],"confirm":confirm["groups"],
          "trajectory":{k:v["trajectories"] for k,v in confirm["sample_trajectories"].items()},
          "conditions":{"pilot":pilot["regimes"],"confirm":confirm["regimes"]},
          "channels":channels["results"]}
    for stage in ("pilot","confirm"):
        data[stage]={g:{k:v[k] for k in ("metrics","transfer_brier","mean_stress_after","delivery","audit")}
                     for g,v in data[stage].items()}
    raw=json.dumps(data,ensure_ascii=False,separators=(",",":")).replace("<","\\u003c")
    html="""<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>NEXUS Ecosystem · ATLAS</title><style>
*{box-sizing:border-box}body{margin:0;background:#09121d;color:#e5edf4;font:15px system-ui,sans-serif}
main{max-width:1180px;margin:auto;padding:28px}h1{font-size:clamp(28px,5vw,48px);margin:12px 0}h2{font-size:19px;margin:0 0 18px}p{color:#adbecc;line-height:1.5}small,.sub{color:#a5b5c3}header{padding-bottom:25px;border-bottom:1px solid #324453}
.kicker{letter-spacing:.14em;color:#d7b678;font-size:11px;font-weight:700}.layout{display:grid;grid-template-columns:1.15fr .85fr;gap:18px;margin-top:18px}
section{background:#111f2d;border:1px solid #2b4051;border-radius:15px;padding:20px;min-width:0}
label{display:inline-block;font-size:13px;color:#a5b5c3;margin:0 8px 10px 0}select{max-width:100%;background:#1e3444;color:#eef2f6;border:1px solid #435869;border-radius:7px;padding:8px;font:inherit}
.metric{display:flex;align-items:center;gap:12px;margin:12px 0}.name{width:142px;font-size:12px;overflow-wrap:anywhere}.bar{flex:1;background:#263a4b;height:9px;border-radius:5px;overflow:hidden}.fill{height:100%;background:#65cbbd;border-radius:5px}.num{font-variant-numeric:tabular-nums;font-size:12px;min-width:60px;text-align:right}
.grid{display:grid;grid-template-columns:repeat(6,1fr);gap:6px;margin:12px 0}button{background:#21374b;border:1px solid #40586b;color:#e5edf4;padding:10px 3px;border-radius:7px;font:inherit;cursor:pointer}button[aria-pressed="true"]{border-color:#d7b678;color:#f4d49a;background:#384033}
.row{display:grid;grid-template-columns:120px 1fr 36px;gap:8px;align-items:center;margin:8px 0;font-size:12px}strong{color:#f0d29a}
@media(max-width:780px){main{padding:16px}.layout{grid-template-columns:1fr}.name{width:110px}.grid{grid-template-columns:repeat(4,1fr)}}
</style></head><body><main><header><div class="kicker">ATLAS TECHNOLOGY LAB · v0.13</div><h1>NEXUS Ecosystem</h1><p>Trajetórias individuais, cooperação e transferência de experiência. Explore resultados dos ensaios sintéticos; este painel não executa novos experimentos.</p></header>
<div class="layout"><section><h2>Experimentos comparativos</h2><label for="stage">Bateria</label><select id="stage"><option value="pilot">Exploratória · 11 configurações</option><option value="confirm" selected>Confirmação · 3 configurações</option></select><br><label for="condition">Condição</label><select id="condition"><option value="all">Todas</option><option>low/stable</option><option>low/shift</option><option>high/stable</option><option>high/shift</option><option>ramp/stable</option><option>ramp/shift</option></select><p class="sub">Índice Brier · menor é melhor. As barras representam erro, não nota de inteligência.</p><div id="scores"></div></section>
<section><h2>Histórico dos 24 fractais</h2><label for="curriculum">Trajetória</label><select id="curriculum"><option value="uniform">Uniforme</option><option value="diverse">Especializada</option><option value="adaptive" selected>Adaptativa</option></select><div id="agents" class="grid"></div><div id="detail"></div></section>
<section><h2>Canais de comunicação</h2><p>Taxa de erro de bit no ensaio idealizado, sem equivalência de energia.</p><label for="channel">Canal</label><select id="channel"><option value="optical">Óptico · profundidade óptica</option><option value="electromagnetic">Eletromagnético · SNR linear</option></select><div id="channel-results"></div></section>
<section><h2>Comportamento coletivo</h2><div id="behavior"></div><p>Ocorrências acumuladas, não fatos independentes. A memória e a formação de grupos não implicam consciência subjetiva.</p></section></div></main>
<script id="data" type="application/json">__DATA__</script><script>
const data=JSON.parse(document.getElementById("data").textContent);const el=id=>document.getElementById(id);
const names={uniform:"Uniforme",diverse:"Especializada",adaptive:"Adaptativa",no_coalition:"Sem afinidade",no_homeostasis:"Sem homeostase",no_ascent:"Sem aprendizagem ascendente",flat_scale:"Sem escala",solo:"Um agente",optical:"Óptico",electromagnetic:"Eletromagnético",hybrid:"Híbrido",null:"Sem sinal"};
const num=(x,d=3)=>x.toLocaleString("pt-BR",{maximumFractionDigits:d,minimumFractionDigits:d});
const bar=(label,value,max=1,format=num(value))=>{const row=document.createElement("div");row.className="metric";const n=document.createElement("div");n.className="name";n.textContent=label;const bg=document.createElement("div");bg.className="bar";const fill=document.createElement("div");fill.className="fill";fill.style.width=Math.min(100,value/max*100)+"%";bg.append(fill);const v=document.createElement("div");v.className="num";v.textContent=format;row.append(n,bg,v);return row;};
function scores(){const stage=el("stage").value,c=el("condition").value,s=el("scores");s.replaceChildren();const rows=Object.entries(data[stage]).map(([k,v])=>[k,c==="all"?v.metrics.brier:data.conditions[stage][c][k]]).sort((a,b)=>a[1]-b[1]);for(const [k,v] of rows)s.append(bar(names[k],v,.25));const a=data[stage].diverse.audit;const b=el("behavior");b.replaceChildren();for(const [k,l] of [["ascending_updates","Revisões ascendentes"],["cross_delivered","Trocas entre famílias"],["support_events","Auxílios"],["quarantined_lineages","Origens em conflito"],["counterfactuals","Alternativas avaliadas"]]){const p=document.createElement("p");p.textContent=l+" · "+(a[k]||0).toLocaleString("pt-BR");b.append(p);}}
let active="A:01";function trajectory(){const rows=data.trajectory[el("curriculum").value];const g=el("agents");g.replaceChildren();for(const r of rows){const b=document.createElement("button");b.textContent=r.id;b.setAttribute("aria-pressed",String(r.id===active));b.onclick=()=>{active=r.id;trajectory()};g.append(b)}const r=rows.find(x=>x.id===active)||rows[0];const d=el("detail");d.replaceChildren();const p=document.createElement("p");p.textContent=r.id+" · "+r.experience+" observações de aprendizagem · tensão "+num(r.stress);d.append(p);for(const [k,v] of Object.entries(r.domains).sort((a,b)=>b[1]-a[1]))d.append(bar(k,v,r.experience,String(v)));const q=document.createElement("p");q.textContent="Foco por ciclo (domínio / habilidade): "+(r.focus_history||[]).map(x=>(x[0]+1)+"/"+(x[1]+1)).join(" → ");d.append(q);}
function channels(){const c=el("channel").value,d=el("channel-results");d.replaceChildren();for(const r of data.channels.filter(x=>x.channel===c))d.append(bar(String(r.parameter),r.ber,.5,num(r.ber*100,1)+"%"));}
for(const id of ["stage","condition"])el(id).addEventListener("change",scores);el("curriculum").addEventListener("change",trajectory);el("channel").addEventListener("change",channels);scores();trajectory();channels();
</script></body></html>"""
    (ROOT/"apps/mobile/public/ecosystem-lab.html").write_text(html.replace("__DATA__",raw),encoding="utf-8")


if __name__=="__main__":
    main()
