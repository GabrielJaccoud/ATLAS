const {test}=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),vm=require('node:vm');
const root=path.resolve(__dirname,'../..');
const html=fs.readFileSync(path.join(root,'apps/mobile/public/organism-lab.html'),'utf8');
test('archived organism viewer matches its benchmark and contains all test families',()=>{
 const dataset=JSON.parse(html.match(/<script type="application\/json" id="dataset">([\s\S]*?)<\/script>/)[1]);
 const full=JSON.parse(fs.readFileSync(path.join(root,'docs/research/organism-benchmark-v0.3.json'),'utf8'));
 assert.equal(dataset.benchmark.family_replications,full.family_replications);
 assert.equal(dataset.benchmark.not_met,full.not_met);
 assert.equal(dataset.benchmark.results.length,full.results.length);
 assert.deepEqual(dataset.benchmark.results.map(x=>x.id),full.results.map(x=>x.id));
 assert.equal(dataset.trajectory.regions.length,9);
 assert.equal(dataset.benchmark.external_validation,false);
 assert.equal(dataset.benchmark.published_reference.hour3_test.exploratory_20pct_criterion_met,false);
});
test('organism viewer script parses',()=>assert.doesNotThrow(()=>new vm.Script(html.match(/<script>([\s\S]*?)<\/script>/)[1])));
