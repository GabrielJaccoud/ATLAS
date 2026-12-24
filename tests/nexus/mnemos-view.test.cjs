const {test}=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),vm=require('node:vm');
const root=path.resolve(__dirname,'../..'),html=fs.readFileSync(path.join(root,'apps/mobile/public/mnemos-lab.html'),'utf8');
test('MNEMOS archive and interactive filters reproduce recorded groups',()=>{
 const d=JSON.parse(html.match(/<script type="application\/json" id="archive">([\s\S]*?)<\/script>/)[1]);
 for(const n of ['benchmark','holdout','resume'])assert.deepEqual(d[n],JSON.parse(fs.readFileSync(path.join(root,'docs/research/mnemos-'+n+'-v0.11.json'),'utf8')));
 const nodes={};
 const el=id=>nodes[id]??=( {value:({dataset:'holdout',regime:'all',scenario:'all',cycle:'0'})[id],addEventListener(){},textContent:'',innerHTML:''} );
 el('archive').textContent=JSON.stringify(d);
 const context=vm.createContext({document:{getElementById:el}});
 new vm.Script(html.match(/<script>([\s\S]*?)<\/script>/)[1]).runInContext(context);
 assert.equal(el('sessions').textContent,'144');
 assert.match(el('bars').innerHTML,/Adaptação completa/);
 el('regime').value='high';el('scenario').value='poison';
 vm.runInContext('render()',context);
 assert.match(el('comparison').textContent,/E supera F/);
 el('cycle').value='4';vm.runInContext('render()',context);assert.equal(el('cycleNumber').textContent,5);
 assert.match(fs.readFileSync(path.join(root,'apps/mobile/public/evolution-lab.html'),'utf8'),/mnemos-lab\.html/);
});
