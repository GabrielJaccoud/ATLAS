const {test}=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const vm=require('node:vm');
const html=fs.readFileSync(path.resolve(__dirname,'../../apps/mobile/public/nexus.html'),'utf8');
const match=html.match(/<script id="nexus-core">([\s\S]*?)<\/script>/);
assert.ok(match);
const ctx=vm.createContext({URL});
vm.runInContext(match[1],ctx);
const N=ctx.Nexus;
const close=(a,b,tol=1e-10)=>assert.ok(Math.abs(a-b)<tol,`${a} != ${b}`);
test('zero observations yield normalized prior',()=>{
 const p=N.demo();p.observations=[];const r=N.analyze(p);
 r.priors.forEach((a,i)=>close(a,r.posterior[i]));close(r.posterior.reduce((a,b)=>a+b,0),1);
});
test('Bayes measurement confusion is applied',()=>{
 const p=N.demo();p.models=[{id:'a',label:'A',prior:1,bridge:'A'},{id:'b',label:'B',prior:1,bridge:'B'}];
 p.tests=[{id:'t1',label:'T',sensitivity:.8,specificity:.9,cost:1,predictions:{a:.8,b:.2}}];
 p.observations=p.observations.slice(0,1);let r=N.analyze(p);
 close(r.posterior[0],.66/(.66+.24));close(N.observed(.8,.8,.9),.66);
 p.observations[0].outcome='negative';r=N.analyze(p);close(r.posterior[0],.34/(.34+.76));
});
test('copies count once; contradictory group is quarantined',()=>{
 const p=N.demo(),r=N.analyze(p);assert.equal(r.accepted.length,1);assert.equal(r.held.length,1);
 p.observations.pop();const s=N.analyze(p);r.posterior.forEach((v,i)=>close(v,s.posterior[i]));
 p.observations.push({...p.observations[0],id:'conflict',outcome:'negative',origin:' SIMULAÇÃO-A '});const z=N.analyze(p);assert.equal(z.accepted.length,0);assert.equal(z.held.length,2);
});
test('unknown independence and mode mismatch are quarantined',()=>{
 const p=N.demo();p.observations[0].independent=false;assert.equal(N.analyze(p).accepted.length,0);
 p.mode='documentary';assert.equal(N.analyze(p).accepted.length,0);
});
test('same predictive mechanisms preserve relative odds regardless of bridge claims',()=>{
 const p=N.demo(),r=N.analyze(p),a=p.models.findIndex(m=>m.id==='h1'),b=p.models.findIndex(m=>m.id==='h2');
 close(r.posterior[a]/r.posterior[b],r.priors[a]/r.priors[b]);const pair=r.pairs.find(x=>x.a==='h1'&&x.b==='h2');
 assert.equal(pair.status,'equivalent');assert.equal(pair.differentBridge,true);assert.equal(r.consciousnessAssessment,'not_identifiable_from_this_tool');assert.equal(r.promotion,false);
});
test('uninformative detector produces zero information and no Bayesian movement',()=>{
 const p=N.demo();p.tests.forEach(t=>{t.sensitivity=.5;t.specificity=.5;});
 const r=N.analyze(p);r.ranking.forEach(t=>close(t.gain,0));r.posterior.forEach((q,i)=>close(q,r.priors[i]));
});
test('impossible evidence fails closed rather than silently inventing likelihood',()=>{
 const p=N.demo();p.tests[0].sensitivity=1;p.tests[0].specificity=1;p.models.forEach(m=>p.tests[0].predictions[m.id]=0);
 assert.throws(()=>N.analyze(p),/probabilidade zero/);
});
test('malformed protocol rejected',()=>{
 const p=N.demo();p.tests[0].predictions.h0=NaN;assert.throws(()=>N.analyze(p));
 const q=N.demo();q.models[0].prior=-1;assert.throws(()=>N.analyze(q));
 const z=N.demo();z.observations[1].id=z.observations[0].id;assert.throws(()=>N.analyze(z));
});
test('posterior stable under many observations in log space',()=>{
 const p=N.demo();p.observations=Array.from({length:1000},(_,i)=>({id:'o'+i,origin:'g'+i,source:'s'+i,testId:'t1',outcome:'positive',kind:'synthetic',independent:true}));const r=N.analyze(p);
 close(r.posterior.reduce((a,b)=>a+b,0),1);assert.ok(r.posterior.every(Number.isFinite));
});
test('causal simulation separates observational association and intervention',()=>{
 const n=N.causal(0,.4);close(n.association,.24);close(n.intervention,0);close(n.bias,.24);
 const m=N.causal(.2,.4);close(m.association,.44);close(m.intervention,.2);close(m.bias,.24);
});
test('seeded benchmark is reproducible and improves synthetic proper scores',()=>{
 const a=N.benchmark(),b=N.benchmark();assert.deepEqual(a,b);assert.ok(a.metrics.audited.brier<a.metrics.naive.brier);assert.ok(a.metrics.audited.logloss<a.metrics.naive.logloss);
 console.log(JSON.stringify(a));
});

test('documentary source alias conflicts quarantine all implicated observations',()=>{
 const p=N.demo();p.mode='documentary';const design=N.designId(p);
 p.observations=[
 {...p.observations[0],id:'paper1',kind:'documentary',design_id:design,origin:'experiment-1',source:'https://doi.org/10.1234/example'},
 {...p.observations[1],id:'paper2',kind:'documentary',design_id:design,origin:'experiment-2',source:'doi:10.1234/EXAMPLE'}
 ];
 const r=N.analyze(p);assert.equal(r.accepted.length,0);assert.equal(r.held.length,2);
});
test('documentary observation cannot silently follow edited predictions',()=>{
 const p=N.demo();p.mode='documentary';p.observations=[{...p.observations[0],kind:'documentary',design_id:N.designId(p)}];
 assert.equal(N.analyze(p).accepted.length,1);p.tests[0].predictions.h0=.9;assert.equal(N.analyze(p).accepted.length,0);
});
test('both browser scripts parse as JavaScript',()=>{
 const ui=html.match(/<script id="nexus-ui">([\s\S]*?)<\/script>/);
 assert.ok(ui);assert.doesNotThrow(()=>new vm.Script(ui[1]));
});
