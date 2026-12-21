const fs=require('node:fs');const assert=require('node:assert/strict');const vm=require('node:vm');
const html=fs.readFileSync('index.html','utf8');const script=html.split('<script>')[1].split('</script>')[0];
const nodes=new Map();const get=id=>{if(!nodes.has(id))nodes.set(id,{innerHTML:'',textContent:'',value:'',checked:false,style:{},setAttribute(){},classList:{toggle(){}},getTotalLength(){return 100},getPointAtLength(x){return {x,y:50}}});return nodes.get(id)};
const document={getElementById:get,addEventListener(){},querySelector(){return get('primary')},querySelectorAll(){return []}};
const store=new Map();const context=vm.createContext({document,localStorage:{getItem:k=>store.get(k)||null,setItem:(k,v)=>store.set(k,v)},scrollTo(){},cancelAnimationFrame(){},requestAnimationFrame(){return 1},clearInterval(){},performance:{now:()=>0},alert(){},console,assert,Date,JSON});
vm.runInContext(script,context);
vm.runInContext(`
assert.equal(page,'library');
assert.equal(new Set(techniques.map(t=>t.id)).size,techniques.length);
assert.equal(new Set(families.map(f=>f.id)).size,families.length);
assert.equal(new Set(families.flatMap(f=>f.ids)).size,techniques.length);
assert.equal(families.flatMap(f=>f.ids).length,techniques.length);
for(const t of techniques){
 assert.ok(t.note && t.note.length>10,t.id+' instruction');
 assert.ok(t.goals.length,t.id+' goals');
 assert.ok(t.pattern.length && t.pattern.every(n=>n>0 && Number.isFinite(n)),t.id+' durations');
 chosen=t;assert.equal(phases().length,t.pattern.length,t.id+' phases');
 for(const d of durations(t)){assert.ok(d>0);if(!t.free)assert.ok(Math.abs(d/t.pattern.reduce((a,b)=>a+b,0)-Math.round(d/t.pattern.reduce((a,b)=>a+b,0)))<1e-8,t.id+' whole cycles')}
 const p0=phaseAt(t,0);assert.equal(p0.i,0);
 let sum=0;for(let i=0;i<t.pattern.length;i++){assert.equal(phaseAt(t,sum+t.pattern[i]/2).i,i,t.id+' phase '+i);sum+=t.pattern[i]}
 assert.equal(phaseAt(t,sum).i,0);
}
assert.ok(!root.innerHTML.includes('Источник'));
assert.ok(!root.innerHTML.includes('Все методики'));
const square=byId('box');assert.deepEqual(Array.from(phaseAt(square,2).kinds),['in','hold','out','hold']);assert.equal(phaseAt(square,5).size,18);assert.equal(phaseAt(square,13).size,9);
assert.equal(phaseAt(byId('alternate'),4).label,'Выдох правой ноздрёй');
assert.equal(phaseAt(byId('natural'),12).kind,'free');
openFamily('equal');assert.equal(page,'setup');assert.ok(root.innerHTML.includes('Начать'));
startNow();assert.equal(page,'consent');document.getElementById('consent').checked=true;acceptRules();assert.equal(page,'session');
elapsed=duration;endSession('done');assert.equal(page,'feedback');finish('skip');assert.equal(db.history.length,1);assert.equal(db.history[0].feedback,null);assert.equal(xp(),20);
openFamily('equal');startNow();assert.equal(page,'session');elapsed=4;endSession('stop');assert.equal(db.history.length,1);assert.equal(xp(),20);
openFamily('equal');startNow();elapsed=4;endSession('discomfort');assert.equal(db.history.length,2);assert.equal(xp(),20);assert.ok(rejected(byId('55')));
console.log('PASS: registry, all variants, phase boundaries, whole cycles, consent, optional feedback, stop and XP');
`,context);