const {test}=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),crypto=require('node:crypto');
const root=path.resolve(__dirname,'../..'),html=fs.readFileSync(path.join(root,'apps/mobile/public/aggregate-lab.html'),'utf8');
test('aggregate viewer archived data, taxonomy and sources match',()=>{
 const p=JSON.parse(html.match(/<script type="application\/json" id="dataset">([\s\S]*?)<\/script>/)[1]);
 const b=JSON.parse(fs.readFileSync(path.join(root,'docs/research/aggregate-benchmark-v0.4.json'),'utf8'));
 const scores=fs.readFileSync(path.join(root,'docs/research',b.structure_scores_file));
 assert.equal(crypto.createHash('sha256').update(scores).digest('hex'),b.structure_scores_sha256);
 assert.equal(p.benchmark.evaluations,b.evaluations);
 assert.equal(p.benchmark.not_met,b.not_met);
 assert.equal(p.node_states.length,343);
 assert.equal(p.taxonomies.apometria.length,7);
 assert.equal(p.taxonomies.blavatsky.length,7);
 assert.equal(p.sources.length,20);
 assert.equal(p.benchmark.external_validation,false);
 assert.doesNotThrow(()=>new vm.Script(html.match(/<script>([\s\S]*?)<\/script>/)[1]));
});
