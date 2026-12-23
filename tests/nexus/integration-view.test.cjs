const {test}=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),vm=require('node:vm');
const root=path.resolve(__dirname,'../..'),html=fs.readFileSync(path.join(root,'apps/mobile/public/integration-lab.html'),'utf8');
test('integration offline viewer matches benchmark and preserves controls',()=>{
 const p=JSON.parse(html.match(/<script type="application\/json" id="dataset">([\s\S]*?)<\/script>/)[1]);
 const b=JSON.parse(fs.readFileSync(path.join(root,'docs/research/integration-benchmark-v0.5.json'),'utf8'));
 assert.deepEqual(p.metrics,b.metrics);
 assert.equal(p.runs,b.total_model_runs);
 assert.equal(p.not_met,b.not_met);
 assert.equal(p.met,p.criteria-p.not_met);
 assert.equal(Object.keys(p.samples).length,7);
 for(const [name,s] of Object.entries(p.samples)){
  assert.equal(s.trace.length,120);
  assert.equal(s.states,343);
  assert.equal(s.ledger.residual,0);
  assert.equal(s.trace.every(r=>r.observations.latent===null),name!=='injected_control');
 }
 assert.deepEqual(p.samples.ramp.trace.filter((_,i)=>i%40===0).map(r=>r.phase),['low','medium','high']);
 assert.equal(p.external_validation,false);
 assert.doesNotThrow(()=>new vm.Script(html.match(/<script>([\s\S]*?)<\/script>/)[1]));
 assert.match(fs.readFileSync(path.join(root,'apps/mobile/public/aggregate-lab.html'),'utf8'),/integration-lab\.html/);
});
