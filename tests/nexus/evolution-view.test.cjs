const {test}=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),vm=require('node:vm');
const root=path.resolve(__dirname,'../..'),html=fs.readFileSync(path.join(root,'apps/mobile/public/evolution-lab.html'),'utf8');
test('evolution dashboard displays archived equal-budget results and resumed full demo',()=>{
 const d=JSON.parse(html.match(/<script type="application\/json" id="archive">([\s\S]*?)<\/script>/)[1]);
 const bench=JSON.parse(fs.readFileSync(path.join(root,'docs/research/evolution-benchmark-v0.10.json'),'utf8'));
 const demo=JSON.parse(fs.readFileSync(path.join(root,'docs/research/evolution-demo-v0.10.json'),'utf8'));
 const ckpt=JSON.parse(fs.readFileSync(path.join(root,'docs/research/evolution-checkpoint-v0.10.json'),'utf8'));
 const h=JSON.parse(fs.readFileSync(path.join(root,'docs/research/evolution-holdout-v0.10.json'),'utf8'));
 assert.deepEqual(d.holdout,h.summary);assert.equal(d.holdout_tasks,17280);
 assert.deepEqual(d.summary,bench.summary);assert.deepEqual(d.tasks,demo.tasks);assert.deepEqual(d.checkpoint,ckpt.body);
 assert.equal(d.pairs,30);assert.equal(d.ticks,33660);assert.equal(d.heldout_tasks,10800);
 assert.equal(d.checkpoint.completed,1);assert.equal(d.checkpoint.full,true);
 assert.equal(d.agents.A.cord_states,2401);assert.equal(d.agents.B.cord_states,2401);
 for(const r of d.tasks){assert.equal(r.budget,4);assert.equal(r.probes.A+r.probes.B,480);assert.equal(r.independent_check,true);}
 assert.match(fs.readFileSync(path.join(root,'apps/mobile/public/relational-lab.html'),'utf8'),/evolution-lab\.html/);
 assert.doesNotThrow(()=>new vm.Script(html.match(/<script>([\s\S]*?)<\/script>/)[1]));
});
