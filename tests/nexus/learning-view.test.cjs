const {test}=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),vm=require('node:vm');
const root=path.resolve(__dirname,'../..'),html=fs.readFileSync(path.join(root,'apps/mobile/public/learning-lab.html'),'utf8');
test('learning viewer preserves validation, architecture and disconnected retention',()=>{
 const d=JSON.parse(html.match(/<script type="application\/json" id="dataset">([\s\S]*?)<\/script>/)[1]);
 const a=JSON.parse(fs.readFileSync(path.join(root,'docs/research/learning-benchmark-v0.8.json'),'utf8'));
 const b=JSON.parse(fs.readFileSync(path.join(root,'docs/research/learning-holdout-v0.8.json'),'utf8'));
 assert.deepEqual(d.summary.original,a.summary);
 assert.deepEqual(d.summary.unseen,b.summary);
 assert.equal(d.pairs,48);
 assert.equal(d.external_validation,false);
 assert.equal(d.demo.agents.A.cord_states,2401);
 assert.equal(d.demo.agents.B.cord_states,2401);
 assert.equal(d.demo.trace.length,296);
 assert.equal(d.demo.cut,236);
 assert.equal(d.demo.trace[235].connected,true);
 assert.equal(d.demo.trace[236].connected,false);
 assert.equal(d.demo.trace[235].messages,d.demo.trace[295].messages);
 for(const who of ['A','B']){
  assert.equal(d.summary.unseen.shifted[who].accepted,0);
  assert.equal(d.summary.unseen.corrupted[who].accepted,0);
  assert.equal(d.demo.agents[who].private_before,d.demo.agents[who].private_after);
 }
 assert.ok(d.demo.dialogue.some(m=>m.kind==='offer'));
 assert.ok(d.demo.dialogue.some(m=>m.kind==='accept'||m.kind==='reject'));
 assert.equal(d.latent.swapped.accepted,0);
 assert.doesNotThrow(()=>new vm.Script(html.match(/<script>([\s\S]*?)<\/script>/)[1]));
 assert.match(fs.readFileSync(path.join(root,'apps/mobile/public/dyad-lab.html'),'utf8'),/learning-lab\.html/);
});
