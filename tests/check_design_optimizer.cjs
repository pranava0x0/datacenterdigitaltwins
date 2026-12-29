// Standalone math tests run in CI. Omit --model-only to exercise the actual navigation.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const {pathToFileURL} = require('node:url');
const vm = require('node:vm');
const pageFile = path.resolve(__dirname,'../viz/operations.html');
const html = fs.readFileSync(pageFile,'utf8');
const js = html.match(/<script id="design-model">([\s\S]*?)<\/script>/)[1];
const {referenceOptions,dimensions,designInput,solveDesigns} = vm.runInNewContext(
  js+'\n({referenceOptions,dimensions,designInput,solveDesigns})');
const bundle = {};
vm.runInNewContext(fs.readFileSync(path.resolve(__dirname,'../data/thermal-models.js'),'utf8'),{window:bundle});
const models = bundle.THERMAL_MODELS.twins;
const catalog = require('../twins/catalog.json');
assert.deepEqual(Array.from(referenceOptions,d=>d.id).sort(),
  catalog.filter(t=>t.published && t.kind==='reference').map(t=>t.id).sort());
const near = (a,b)=>assert.ok(Math.abs(a-b)<1e-7,`${a} vs ${b}`);
const inputs = referenceOptions.map((d,i)=>{
  const file='../data/bom'+(i?'-'+d.id:'');
  const bom=require(file+'.json');
  const twin=models[d.id];
  const power=require('../twins/'+d.id+'/power.json');
  const [ai,aux]=power.racks;
  assert.equal(d.ai,ai.n);
  assert.equal(d.aux,aux.n);
  assert.equal(d.density,ai.kw);
  assert.equal(d.kw,Math.round(ai.n*ai.kw+aux.n*aux.kw));
  assert.equal(d.train,power.ups_kw_per_train);
  assert.equal(power.trains.filter(t=>t.carries.includes('it')).length,4);
  const input=designInput(d,twin,bom);
  const totals=bom.cost_rollup.buckets.filter(b=>b.label!=='Land');
  for(const [index,key] of ['low_usd','high_usd'].entries())
    near(input.cost[index],totals.reduce((v,b)=>v+b[key],0)/1e6);
  assert.throws(()=>designInput(d,{...twin,kind:'real-site'},bom));
  assert.throws(()=>designInput(d,twin,{...bom,meta:{...bom.meta,twin:'wrong'}}));
  assert.throws(()=>designInput(d,twin,{...bom,cost_rollup:{buckets:totals.slice(1)}}));
  assert.throws(()=>designInput(d,{...twin,wue_onsite:{...twin.wue_onsite,range:[0,NaN]}},bom));
  return input;
});
const defaults={load:7.536,service:'train',bounds:'central',hours:30,goal:'capex',
  ...Object.fromEntries(Object.entries(dimensions).map(([k,v])=>[k,v[4]]))};
const pair=solveDesigns(inputs.slice(0,2),defaults);
assert.equal(pair[0].n,1);
assert.equal(pair[1].n,3);
for(const r of pair){
  assert.equal(r.n*r.d.ai,48);
  near(r.n*(r.d.kw-r.d.ai*r.d.density),720);
  near(r.available,7536);
}
near(pair[0].metrics.area,510);
near(pair[1].metrics.area,960);
near(pair[0].metrics.sound,10*Math.log10(9));
near(pair[0].metrics.staff,(17520+22*30)/1700);
assert.equal(solveDesigns([inputs[4]],{...defaults,load:10.3})[0].n,2);
assert.equal(solveDesigns([inputs[4]],{...defaults,load:10.3,service:'normal'})[0].n,1);
assert.throws(()=>solveDesigns(inputs,{...defaults,goal:'unknown'}));
const keys=Object.keys(dimensions);
let count=0;
for(const bounds of ['central','upper']) for(const service of ['normal','train','hall'])
  for(let i=20;i<=120;i++) for(const goal of keys){
    const s={...defaults,load:i/10,bounds,service,goal};
    const rows=solveDesigns(inputs,s);
    const fit=rows.filter(r=>!r.fails.length);
    if(fit.length){
      near(rows[0].metrics[goal],Math.min(...fit.map(r=>r.metrics[goal])));
      assert.ok(rows[0].front);
    }
    for(const r of rows){
      const {d,n,metrics:m}=r;
      const per=service==='train'?Math.min(d.kw,3*d.train,d.name==='RD115'?10280:Infinity):d.kw;
      assert.equal(n,Math.ceil(i*100/per)+Number(service==='hall'));
      assert.ok(r.available>=i*100);
      near(m.air+d.liquid*s.load,s.load);
      near(m.water,24*s.load*(bounds==='upper'?d.water.range[1]:d.water.value));
      near(m.power,s.load*(d.pue+(bounds==='upper' ? .06 : 0)));
      assert.deepEqual(Array.from(r.fails),keys.filter(k=>m[k]>s[k]+1e-9));
      const dominated=fit.some(a=>keys.every(k=>a.metrics[k]<=m[k]) && keys.some(k=>a.metrics[k]<m[k]));
      assert.equal(r.front,!r.fails.length && !dominated);
    }
    count++;
  }
for(const k of keys){
  const rows=solveDesigns(inputs,{...defaults,bounds:'upper',[k]:0});
  assert.ok(rows.every(r=>!r.front && r.fails.includes(k)));
}
console.log('Six architectures passed · '+count+' screens, matched load, BOM totals and independent constraints');
if(process.argv.includes('--model-only')) process.exit(0);

async function smoke(){
  const {chromium}=require('playwright');
  const browser=await chromium.launch(process.env.CHROME_PATH?{executablePath:process.env.CHROME_PATH}:{channel:'chrome'});
  try{
    const p=await browser.newPage({reducedMotion:'reduce'});
    p.setDefaultTimeout(4500);
    const errors=[];
    p.on('pageerror',e=>errors.push(e.message));
    const click=selector=>p.locator(selector).click();
    const read=selector=>p.locator(selector).innerText();
    const entry=pathToFileURL(pageFile).href;
    await p.goto(entry+'?twin=vertiv-027');
    await click('#optLink');
    await p.waitForSelector('#optBody');
    assert.equal(await p.evaluate(()=>Object.hasOwn(window,'BOM')),false);
    await click('#matched');
    assert.equal(await p.locator('.option:visible').count(),2);
    assert.match(await read('#pairRows'),/48 \+ 72 racks/);
    await p.selectOption('#reserve','hall');
    assert.match(await read('#pairRows'),/96 \+ 96 racks/);
    await click('#optReset');
    await p.selectOption('#rightDesign',inputs[0].id);
    assert.equal(await p.inputValue('#leftDesign'),inputs[1].id);
    await click('#options .candidate:nth-child(3) button');
    assert.equal(await p.inputValue('#leftDesign'),inputs[3].id);
    await click('[data-bound="upper"]');
    await click('#capDrawer summary');
    await p.locator('#max-capex').press('Home');
    assert.match(await read('#leadDesign'),/No design/);
    for(const width of [320,390,768,900,1280]){
      await p.setViewportSize({width,height:900});
      for(const goal of keys){
        await p.selectOption('#objective',goal);
        assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth &&
          [...document.querySelectorAll('.option')].every(b=>b.scrollWidth<=b.clientWidth+1)),
          'Overflow at '+width+' '+goal);
      }
    }
    await click('#plannerLink');
    await p.waitForSelector('#planner');
    assert.equal(await p.inputValue('#design'),'vertiv-027');
    await click('#workLink');
    await p.waitForSelector('#replay');
    await click('#optLink');
    await p.waitForSelector('#optBody');
    assert.equal(await p.locator('#replay').isVisible(),false);
    await p.reload();
    await p.waitForSelector('#optBody');
    assert.equal(await p.locator('.option:visible').count(),6);
    assert.deepEqual(errors,[]);
    console.log('Optimizer UX passed · entry, switching, stress, no fit, five widths, reload');
  }finally{await browser.close();}
}
smoke().catch(e=>{console.error(e);process.exitCode=1;});
