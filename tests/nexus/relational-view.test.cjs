const {test}=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),vm=require('node:vm');
const root=path.resolve(__dirname,'../..'),html=fs.readFileSync(path.join(root,'apps/mobile/public/relational-lab.html'),'utf8');
test('relational dashboard reproduces measured outcomes and independent versions',()=>{
 const d=JSON.parse(html.match(/<script type="application\/json" id="archive">([\s\S]*?)<\/script>/)[1]);
 const benchmark=JSON.parse(fs.readFileSync(path.join(root,'docs/research/relational-benchmark-v0.9.json'),'utf8'));
 const demo=JSON.parse(fs.readFileSync(path.join(root,'docs/research/relational-demo-v0.9.json'),'utf8'));
 assert.deepEqual(d.demo,demo);assert.deepEqual(d.summary,benchmark.summary);
 assert.equal(d.pairs,24);assert.equal(d.ticks,35904);
 for(const who of ['A','B']){
  assert.equal(d.demo.agents[who].cord_states,2401);
  assert.equal(d.demo.agents[who].versions[who].length,4);
  assert.equal(d.summary.corrupted[who].accepted,0);
  assert.equal(d.summary.mismatch[who].accepted,0);
  assert.ok(d.summary.stable[who].private_unchanged);
 }
 assert.match(fs.readFileSync(path.join(root,'apps/mobile/public/learning-lab.html'),'utf8'),/relational-lab\.html/);
 assert.doesNotThrow(()=>new vm.Script(html.match(/<script>([\s\S]*?)<\/script>/)[1]));
});
