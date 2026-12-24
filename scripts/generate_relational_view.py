"""Generate a standalone offline dashboard from archived experimental results."""
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT/"docs/research"
demo=json.loads((SOURCE/"relational-demo-v0.9.json").read_text())
benchmark=json.loads((SOURCE/"relational-benchmark-v0.9.json").read_text())
data=json.dumps(dict(demo=demo,summary=benchmark["summary"],pairs=benchmark["pairs"],
                     ticks=benchmark["organism_ticks"]),ensure_ascii=False,separators=(",",":")).replace("<","\\u003c")
html="""<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>NEXUS · Inteligência relacional</title>
<style>
:root{color-scheme:dark;--bg:#0a111b;--panel:#14212e;--ink:#eef5fa;--muted:#aabac8;--line:#314252;--teal:#65e1ca;--gold:#e5bc7e;--blue:#a4b7ff}*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.5 system-ui,sans-serif}main{max-width:1080px;margin:auto;padding:24px}header{border-bottom:1px solid var(--line);padding-bottom:18px}h1{font-size:clamp(26px,4vw,40px);line-height:1.1;margin:10px 0}h2{font-size:21px;margin:26px 0 12px}h3{margin:0;color:var(--teal)}a{color:var(--teal)}p{margin:8px 0;color:var(--muted)}.grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px}.card{background:var(--panel);border:1px solid var(--line);border-radius:15px;padding:18px;min-width:0}.tag{color:var(--teal);letter-spacing:.12em;font-size:12px;font-weight:700}.value{font-size:30px;font-weight:700;line-height:1.2;color:var(--ink);font-variant-numeric:tabular-nums}.source{border:1px solid var(--line);border-radius:10px;padding:12px;text-align:center;color:var(--gold);margin:12px 0}label{display:block;font-weight:650;margin:10px 0 5px}select{background:var(--panel);border:1px solid var(--line);border-radius:8px;color:var(--ink);font:inherit;padding:8px 12px;width:100%}table{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums}th,td{text-align:right;padding:8px;border-bottom:1px solid var(--line)}th:first-child,td:first-child{text-align:left}.progress{height:7px;background:var(--line);border-radius:4px;overflow:hidden}.progress>span{display:block;height:100%;background:var(--teal)}.message{padding:12px 14px;border-left:2px solid var(--line);background:var(--panel);margin:8px 0}.message b{color:var(--gold)}.small{font-size:13px}.source strong{color:var(--ink)}footer{margin-top:24px;border-top:1px solid var(--line);padding-top:16px}@media(max-width:600px){main{padding:14px}.grid{grid-template-columns:1fr}th,td{font-size:13px;padding:6px}}
</style></head><body><main>
<header><span class="tag">ATLAS NEXUS · v0.9</span><h1>Inteligência relacional contínua</h1><p>Dois organismos, memórias independentes e ensino recíproco verificado.</p><a href="learning-lab.html">← Aprendizagem v0.8</a> · <a href="evolution-lab.html">Evolução v0.10</a></header>
<h2>Experimento integral</h2><p>Reprodução de uma sessão arquivada de quatro ciclos. Os valores são estados computacionais medidos, não sentimentos subjetivos.</p>
<label for="cycle">Ciclo observado</label><select id="cycle"></select>
<div class="source"><strong>Fonte coletiva</strong> · atraso de 2 ticks · desconectada durante a retenção</div>
<div class="grid" id="agents"></div>
<h2>Diálogo do ciclo</h2><div id="dialogue" aria-live="polite"></div>
<h2>Comparação experimental</h2><p id="sample"></p><label for="scenario">Cenário</label><select id="scenario"><option value="stable">Estável</option><option value="drift">Mudança ambiental</option><option value="mismatch">Contexto incompatível</option><option value="corrupted">Proposta corrompida</option></select>
<div class="grid" id="scores"></div>
<footer><p>Menor Brier indica melhor previsão probabilística. Testes sintéticos, com observações de retenção distintas das observações de treino e verificação. Dados arquivados: esta página não executa novos organismos.</p></footer>
</main><script type="application/json" id="archive">__DATA__</script>
<script>
const d=JSON.parse(document.getElementById('archive').textContent), cycle=document.getElementById('cycle'), scenario=document.getElementById('scenario');
const f=n=>Number(n).toFixed(4), pct=n=>Math.round(n*100)+'%', keys=['A','B'];
const origins={peer:'Contribuição validada',recent:'Janela recente',cumulative:'Histórico cumulativo',latest_cycle:'Ciclo atual',retained:'Habilidade preservada'};
d.demo.results.forEach(r=>{const option=document.createElement('option');option.value=r.cycle-1;option.textContent='Ciclo '+r.cycle;cycle.append(option)});
document.getElementById('sample').textContent=d.pairs+' sessões emparelhadas · '+d.ticks.toLocaleString('pt-BR')+' ticks de organismos';
function showCycle(){
 const i=Number(cycle.value),r=d.demo.results[i];document.getElementById('agents').innerHTML=keys.map(w=>{
 const a=r.agents[w],arch=d.demo.agents[w],m=a.choices.relational;
 return '<article class="card"><h3>Organismo '+w+'</h3><p>'+arch.neural_populations+' populações neurais · '+arch.principal_states+' estados do agregado · '+arch.cord_states+' células dos cordões</p><p>Revisão da habilidade do outro</p><div class="value">'+origins[m.origin]+'</div><p>Memória privada conservada: '+(a.private_unchanged?'sim':'não')+'</p><p>Peso da próxima lição '+pct(a.teaching_weight)+'</p><div class="progress"><span style="width:'+pct(a.teaching_weight)+'"></span></div><p>Incerteza final '+pct(a.state.uncertainty)+' · atenção '+f(a.state.attention)+'</p><p>Experiências próprias no contexto A/B: '+a.training_counts.A+'/'+a.training_counts.B+'</p><p>Brier em retenção (três sensores): <b>'+f(a.metrics.relational.brier)+'</b></p></article>'}).join('');
 const box=document.getElementById('dialogue');box.replaceChildren();d.demo.archive.filter(m=>m.cycle===i).forEach(m=>{const el=document.createElement('div');el.className='message';const b=document.createElement('b');b.textContent=m.sender+' → '+m.receiver+' · '+({offer:'Oferta',feedback:'Feedback construtivo',request:'Pedido',observation:'Estado interno'}[m.kind]);const p=document.createElement('p');p.textContent=m.text;el.append(b,p);box.append(el)});
}
function showScores(){const s=d.summary[scenario.value];document.getElementById('scores').innerHTML=keys.map(w=>{const a=s[w];return '<article class="card"><h3>Organismo '+w+'</h3><p>Propostas incorporadas '+a.accepted+'/'+a.rounds+'</p><table><thead><tr><th>Ciclo</th><th>Local</th><th>Cego</th><th>Relação</th></tr></thead><tbody>'+a.by_cycle.map((v,i)=>'<tr><td>'+(i+1)+'</td><td>'+f(v.local)+'</td><td>'+f(v.blind)+'</td><td>'+f(v.relational)+'</td></tr>').join('')+'<tr><th>Média</th><th>'+f(a.brier.local)+'</th><th>'+f(a.brier.blind)+'</th><th>'+f(a.brier.relational)+'</th></tr></tbody></table><p>Ganhos '+a.wins+' · perdas '+a.losses+' · memória privada preservada '+(a.private_unchanged?'sim':'não')+'</p></article>'}).join('')}
cycle.addEventListener('change',showCycle);scenario.addEventListener('change',showScores);showCycle();showScores();
</script></body></html>"""
(ROOT/"apps/mobile/public/relational-lab.html").write_text(html.replace("__DATA__",data)+"\n",encoding="utf-8")
