const {test}=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),vm=require('node:vm');
const root=path.resolve(__dirname,'../..'),html=fs.readFileSync(path.join(root,'apps/mobile/public/fractal-lab.html'),'utf8');
test('NEXUS FRACTAL dashboard reads measured conditions and resumes',()=>{
 const d=JSON.parse(html.match(/<script type="application\/json" id="archive">([\s\S]*?)<\/script>/)[1]);
 for(const key of ['benchmark','holdout']){
   const original=JSON.parse(fs.readFileSync(path.join(root,'docs/research/fractal-'+key+'-v0.12.json'),'utf8'));
   for(const k of Object.keys(d[key]))assert.deepEqual(d[key][k],original[k]);
   for(const v of Object.values(d[key].groups))assert.equal(v.audit.test_probes,v.predictions*4);
 }
 const nodes={};
 const el=id=>nodes[id]??=({value:({dataset:'holdout',regime:'all',scenario:'all'})[id],addEventListener(){},textContent:'',innerHTML:''});
 el('archive').textContent=JSON.stringify(d);
 const context=vm.createContext({document:{getElementById:el}});
 new vm.Script(html.match(/<script>([\s\S]*?)<\/script>/)[1]).runInContext(context);
 assert.equal(el('sessions').textContent,'80');
 assert.match(el('gain').textContent,/13\.08%/);
 assert.match(el('control').textContent,/Díade supera/);
 el('regime').value='ramp';el('scenario').value='echo';
 vm.runInContext('render()',context);
 assert.match(el('control').textContent,/Foco supera/);
 assert.match(el('resume').innerHTML,/retomada idêntica/);
 assert.equal((el('nodesA').innerHTML.match(/class="node"/g)||[]).length,12);
});
