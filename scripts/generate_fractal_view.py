"""Generate an offline research dashboard from archived, measured results."""
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
research=ROOT/"docs/research"
archive={}
for name in ("benchmark","holdout"):
    d=json.loads((research/f"fractal-{name}-v0.12.json").read_text())
    archive[name]={k:d[k] for k in ("sessions","groups","conditions","comparisons","timeline")}
archive["resume"]=json.loads((research/"fractal-resume-v0.12.json").read_text())
template='''<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>NEXUS FRACTAL · Laboratório v0.12</title>
<style>
:root{color-scheme:dark;--base:#10171f;--card:#18232e;--line:#324451;--ink:#edf4f6;--muted:#adc0ca;--accent:#72d6bf;--gold:#e2ba76}
*{box-sizing:border-box}body{margin:0;background:var(--base);color:var(--ink);font:15px/1.5 system-ui,sans-serif}main{max-width:1100px;margin:auto;padding:32px 20px}h1{font-size:clamp(32px,6vw,54px);line-height:1.05;letter-spacing:-.04em;margin:10px 0}h2{margin-top:28px;font-size:21px}p{margin:8px 0 14px;color:var(--muted)}a{color:var(--accent)}header{border-bottom:1px solid var(--line);padding-bottom:24px}.brand{letter-spacing:.13em;color:var(--gold);font-size:12px}.grid{display:grid;grid-template-columns:1fr 1fr;gap:14px}.metrics{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}.card{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:18px;min-width:0}.big{font-size:32px;color:var(--accent);font-weight:700}.muted,label{color:var(--muted);font-size:13px}.filter{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;margin:22px 0}select{width:100%;background:var(--card);color:var(--ink);padding:9px;border:1px solid var(--line);border-radius:7px;font:inherit}table{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums}td,th{padding:8px;border-bottom:1px solid var(--line);text-align:right}td:first-child,th:first-child{text-align:left}th{font-size:12px;color:var(--muted)}.scroll{overflow:auto}.row{display:flex;justify-content:space-between;gap:8px}.track{background:#324451;border-radius:4px;height:8px;margin:5px 0 12px}.track i{display:block;height:100%;border-radius:4px;background:#8299ac}.track .focus{background:var(--accent)}.track .dyad{background:var(--gold)}.nodes{display:grid;grid-template-columns:repeat(6,1fr);gap:5px;margin:8px 0}.node{border:1px solid #325f61;color:var(--ink);background:#1c3838;border-radius:6px;padding:6px 2px;text-align:center;font-size:12px}.b .node{border-color:#665a86;background:#342c4b}.note{border-left:3px solid var(--gold);padding-left:12px}.code{overflow-wrap:anywhere;font-size:12px;font-family:monospace}footer{margin-top:26px;border-top:1px solid var(--line);padding-top:12px}
@media(max-width:720px){.grid,.metrics{grid-template-columns:1fr}.filter{grid-template-columns:1fr}.big{font-size:27px}main{padding:24px 14px}}
</style></head><body><main>
<header><div class="brand">ATLAS TECHNOLOGY LAB / NEXUS v0.12</div>
<h1>NEXUS FRACTAL</h1><p>Organismos, aprendizagem multiescalar e rede de informação compartilhada.</p><a href="mnemos-lab.html">Experimentos anteriores · MNEMOS v0.11</a></header>
<div class="filter"><div><label for="dataset">Amostra</label><select id="dataset"><option value="holdout">Confirmação independente</option><option value="benchmark">Principal</option></select></div><div><label for="regime">Tensão</label><select id="regime"><option value="all">Todas</option><option value="low">Baixa</option><option value="medium">Média</option><option value="high">Alta</option><option value="ramp">Crescente</option></select></div><div><label for="scenario">Ambiente</label><select id="scenario"><option value="all">Todos</option><option value="stable">Estável</option><option value="drift">Mudança sensor</option><option value="poison">Relatos contaminados</option><option value="echo">Origens repetidas</option></select></div></div>
<div class="metrics"><div class="card"><div class="muted">Fractais / camadas</div><div class="big">24 / 312</div><p>15.288 subestados na execução detalhada</p></div><div class="card"><div class="muted">Sessões emparelhadas</div><div id="sessions" class="big"></div><p>Na bateria selecionada</p></div><div class="card"><div class="muted">Redução de Brier · Foco / Completa</div><div id="gain" class="big"></div><p>Configurações com 12 fractais por indivíduo</p></div></div>
<h2>Desempenho comparativo</h2><div class="grid"><section class="card"><h3>Erro probabilístico (Brier)</h3><p>Menor é melhor. Quatro observações por decisão.</p><div id="bars"></div><p id="control" class="note"></p></section><section class="card"><h3>Resultados globais</h3><p>A tabela não muda com filtros de tensão e ambiente.</p><div class="scroll"><table><thead><tr><th>Rede</th><th>Precisão</th><th>ECE</th><th>Sem treino</th></tr></thead><tbody id="table"></tbody></table></div></section></div>
<h2>Estrutura e relações</h2><div class="grid"><section class="card"><h3>Fonte · A e B</h3><p>Configuração padrão. Os 24 fractais possuem estados locais e comunicação condicionada por rotas.</p><div>A · individualidade</div><div class="nodes" id="nodesA"></div><div>B · individualidade</div><div class="nodes b" id="nodesB"></div><p>Cada unidade: 13 camadas, rede transversal e subestrutura opcional 7 × 7.</p></section><section class="card"><h3>Coalizões observadas · Foco</h3><p>Coocorrência de agentes na mesma tarefa; não significa consciência emergente.</p><div id="coalitions"></div></section></div>
<h2>Integridade, comunicação e continuidade</h2><div class="grid"><section class="card"><h3>Auditoria · Foco</h3><div id="audit"></div></section><section class="card"><h3>Retomada do sistema completo</h3><div id="resume"></div><p>Dois processos distintos, comparados com execução ininterrupta.</p></section></div>
<footer><p>Visualização de dados sintéticos arquivados. A bateria usa estados compactos; a execução detalhada é um teste separado. Não mede consciência subjetiva, fenômenos físicos ou eficácia clínica. Sem implantação no ATLAS operacional.</p></footer>
</main><script type="application/json" id="archive">__ARCHIVE__</script><script>
const archive=JSON.parse(document.getElementById("archive").textContent),el=id=>document.getElementById(id);
const label={dyad:"Díade controle",flat12:"Rede plana 12",hier12:"Hierárquica 12",ring12:"Circular 12",isolated12:"Sem troca entre A/B",ungated12:"Sem validação",full7:"Completa 7",full12:"Completa 12",full13:"Completa 13",full14:"Completa 14",focus12:"Foco adaptativo 12"};
const fmt=n=>Number(n).toFixed(4),pct=n=>(100*n).toFixed(2)+"%",num=n=>Number(n).toLocaleString("pt-BR");
for(const a of ["A","B"])el("nodes"+a).innerHTML=Array.from({length:12},(_,i)=>'<span class="node">'+a+String(i+1).padStart(2,"0")+'</span>').join("");
function render(){
 const d=archive[el("dataset").value],r=el("regime").value,s=el("scenario").value;
 const rows=Object.entries(d.conditions).filter(([k])=>{const [a,b]=k.split("/");return (r==="all"||a===r)&&(s==="all"||b===s)}).map(x=>x[1]);
 const avg=g=>rows.reduce((z,x)=>z+x[g],0)/rows.length;
 el("sessions").textContent=num(d.sessions);
 el("gain").textContent=pct((avg("full12")-avg("focus12"))/avg("full12"));
 el("bars").innerHTML=Object.keys(label).map(g=>'<div class="row"><span>'+label[g]+'</span><b>'+fmt(avg(g))+'</b></div><div class="track"><i class="'+(g==="focus12"?"focus":g==="dyad"?"dyad":"")+'" style="width:'+Math.min(100,avg(g)/.25*100)+'%"></i></div>').join("");
 el("control").textContent=(avg("focus12")<avg("dyad")?"Foco supera a díade":"Díade supera o foco")+" neste filtro. Diferença: "+fmt(Math.abs(avg("focus12")-avg("dyad")))+".";
 el("table").innerHTML=Object.keys(label).map(g=>{const x=d.groups[g];return '<tr><td>'+label[g]+'</td><td>'+pct(x.metrics.accuracy)+'</td><td>'+fmt(x.metrics.ece)+'</td><td>'+fmt(x.no_training_brier)+'</td></tr>'}).join("");
 const f=d.groups.focus12,a=f.audit;
 el("coalitions").innerHTML=f.top_coalitions.slice(0,8).map(([k,v])=>'<div class="row"><span>'+k.replace("|"," ↔ ")+'</span><b>'+num(v)+'</b></div><div class="track"><i class="focus" style="width:'+100*v/f.top_coalitions[0][1]+'%"></i></div>').join("");
 el("audit").innerHTML=[["Previsões",f.predictions],["Mensagens interfractais A/B",a.cross_fractal_messages],["Estimativas de pares rejeitadas",a.rejected_peer_estimates],["Observações duplicadas rejeitadas",a.rejected_duplicate_observations],["Revisões aceitas",a.accepted_revisions]].map(([k,v])=>'<div class="row"><span>'+k+'</span><strong>'+num(v||0)+'</strong></div>').join("");
 const z=archive.resume;
 el("resume").innerHTML='<p>Organismos centrais: <strong>'+(z.exact_parent_resume?"retomada idêntica":"divergência")+'</strong></p><p>Fractais: <strong>'+(z.exact_fractal_resume?"retomada idêntica":"divergência")+'</strong></p><p>Registros ancestrais explícitos: '+z.second.inherited_shared_records+' · devolutivas aos pais: '+z.second.parent_public_feedback+'</p><p class="code">'+z.second.fractals.state_hash+'</p>';
}
for(const id of ["dataset","regime","scenario"])el(id).addEventListener("change",render);render();
</script></body></html>'''
(ROOT/"apps/mobile/public/fractal-lab.html").write_text(template.replace("__ARCHIVE__",json.dumps(archive,ensure_ascii=False,separators=(",",":")).replace("<","\\u003c")),encoding="utf-8")
