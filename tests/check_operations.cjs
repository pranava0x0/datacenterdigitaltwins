// node tests/check_operations.cjs [--model-only]
// Browser smoke uses Playwright. Set CHROME_PATH for a local Chromium executable.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const { pathToFileURL } = require('node:url');
const file = path.resolve(__dirname, '../viz/operations.html');
const html = fs.readFileSync(file, 'utf8');
const context = vm.createContext({window:{}});
vm.runInContext(fs.readFileSync(path.resolve(__dirname, '../data/thermal-models.js'), 'utf8'), context);
const bundle = context.window.THERMAL_MODELS;
const math = html.match(/<script>([\s\S]*?)<\/script>/)[1];
const {designs,reference,simulate,choose,workforce,workHour,workPlans,fitsWorkHour} =
  vm.runInContext(math+'\n({designs,reference,simulate,choose,workforce,workHour,workPlans,fitsWorkHour})',context);
const near = (a,b) => assert.ok(Math.abs(a-b)<1e-6,`${a} != ${b}`);
const defaults = {mode:'service',start:12,target:95,rise:10,posts:3,hours:1700,events:4,contract:'event',rate:115};
const refs = designs.map(d=>reference(d,bundle));
assert.equal(refs.length,3);
assert.throws(()=>reference(designs[0],{}));
const broken = structuredClone(bundle);
broken.twins[refs[0].id].liquid_frac = 1;
assert.throws(()=>reference(designs[0],broken));
const published = require('../twins/catalog.json');
for (const d of refs) {
  const item = (published.twins || published).find(t=>t.id===d.id);
  assert.ok(item.published && item.kind==='reference');
  const [ai,support] = require('../twins/'+d.id+'/power.json').racks;
  assert.equal(d.racks,ai.n);
  assert.equal(d.compute,ai.n*ai.kw);
  assert.equal(d.support,support.n);
  near(d.supportKW,Math.round(support.n*support.kw));
  for (const mode of ['routine','service','response']) {
    for (const target of [65,83,95,100]) {
      for (const rise of [8,10,14]) {
        const cfg = {...defaults,mode,target,rise};
        const {best} = choose(d,cfg);
        for(let start=0;start<=20;start++) {
          const day = simulate(d,{...cfg,start});
          assert.equal(day.rows.length,24);
          assert.equal(day.rows.filter(v=>v.run).length,4);
          assert.ok(best.deferred <= day.deferred+1e-6);
          if (Math.abs(best.deferred-day.deferred)<1e-6) {
            assert.ok(best.peak <= day.peak);
            if (best.peak===day.peak) assert.ok(best.bill <= day.bill+1e-6);
          }
          near(day.it+day.deferred, d.supportKW*24+d.compute*(.55*20+target*.04));
          let bill = 0;
          for (const v of day.rows) {
            near(v.liquid+v.air,v.it);
            near(v.flow*4.184*rise,v.liquid);
            near(v.draw,v.it*(d.pue+(v.h>=13 && v.h<18 ? .06 : 0)));
            assert.ok(v.deferred>=0 && v.served>0);
            assert.ok(v.flow<=v.flowCap+1e-6 && v.air<=v.airCap+1e-6 && v.draw<=v.powerCap+1e-6);
            if (mode==='response' && v.h>=12 && v.h<15) assert.ok(v.served<=.70*d.compute+1e-6);
            bill += v.draw * ([...Array(9).fill(10),...Array(7).fill(6),...Array(5).fill(18),10,10,10][v.h]/100);
          }
          near(day.bill,bill);
        }
      }
    }
  }
}
const {day,best} = choose(refs[0],defaults);
near(day.rows[12].served,6816*1.06*.8);
near(day.rows[13].served,6816*1.06*.8*.9);
assert.equal(best.start,6);
assert.equal(best.peak,2);
assert.equal(day.peak,3);
for(const contract of ['none','event','all']) {
  const w = workforce({...defaults,contract});
  const bought = {none:0,event:384,all:1844}[contract];
  assert.equal(w.bought,bought);
  near(w.employee,3*24*365+1844-bought);
  near(w.cost,w.employee/1700*125000+bought*115);
  assert.ok(w.low<w.fte && w.fte<w.high);
}
assert.equal(workforce({...defaults,mode:'routine'}).bought,0);
assert.equal(workforce({...defaults,mode:'response'}).bought,288);
console.log('Operations model passed · 2,268 simulated days, hourly constraints, dispatch and labor');

const rd = refs.find(d=>d.id==='gb300-nvl72-hall');
const replay = {cases:360,deadline:23,offset:0,budget:7800};
assert.throws(()=>workPlans(refs[1],replay));
assert.throws(()=>workPlans({...rd,model:{...rd.model,ht_chiller_cop:0}},replay));
assert.throws(()=>workPlans(rd,{...replay,budget:500}));
assert.throws(()=>workPlans(rd,{...replay,cases:2.5}));
assert.throws(()=>workHour(rd,49,10));
const example = workPlans(rd,replay);
near(example.early.energy,105880.4878);
near(example.cool.energy,104150.9278);
near(example.idle.energy,57942.1408);
assert.equal(example.early.finish,18);
assert.equal(example.cool.finish,23);
assert.equal(example.cool.rows[14].active,0);
assert.equal(example.early.rows[14].active,38);
assert.equal(example.early.done,360);

// Compare every discrete occupancy on either side of the two free cooling
// boundaries with the existing offline solver, without writing any bundles.
const states = JSON.parse(require('node:child_process').execFileSync('python3',['-B','-S','-c',`
import json, sys
sys.path.insert(0, 'tools')
from physics import solve_cooling_state
m = json.load(sys.stdin)
print(json.dumps([
    [n, t, s['it_kw'], s['q_liquid_kw'], s['q_air_kw'], s['p_cooling_kw'], s['p_total_kw']]
    for t in (13, 14, 27, 28)
    for n in range(49)
    for s in [solve_cooling_state(m, .25 + .75*n/48, 40, t)]
]))
`],{input:JSON.stringify(rd.model),cwd:path.resolve(__dirname,'..'),encoding:'utf8'}));
for (const [active,temp,...expected] of states) {
  const r = workHour(rd,active,temp);
  [r.it,r.liquid,r.air,r.cooling,r.draw].forEach((v,i)=>assert.ok(Math.abs(v-expected[i])<=.005001));
}
const full = workHour(rd,48,35);
near(full.it,7536);
assert.ok(fitsWorkHour(rd,full,9500));
for(const [key,limit] of Object.entries({compute:6816,network:720,it:7536,liquid:6550,air:1770,draw:9500})) {
  assert.ok(!fitsWorkHour(rd,{...full,[key]:limit+1},9500));
}
assert.ok(!fitsWorkHour(rd,{...full,liquid:6550,air:1770},9500));
for (const cases of [60,360,780]) for (const deadline of [12,19,23,24]) {
  for (const offset of [-12,-6,0]) for (const budget of [5000,7800,9500]) {
    const {early,cool,idle} = workPlans(rd,{cases,deadline,offset,budget});
    assert.equal(early.done,cool.done);
    near(early.it,cool.it);
    near(early.energy-cool.energy,early.cooling-cool.cooling);
    assert.ok(cool.energy<=early.energy+1e-6 && cool.energy>idle.energy);
    assert.equal(idle.done,0);
    const slots = early.rows.slice(8,deadline).reduce((a,r)=>a+r.capacity,0);
    assert.equal(early.done,Math.min(cases,slots));
    for (const plan of [early,cool,idle]) {
      near(plan.it+plan.cooling+plan.other,plan.energy);
      near(plan.energy,plan.rejected);
      near(plan.ratio,plan.energy/plan.it);
      assert.equal(plan.done+plan.left,cases);
      let done = 0;
      for(const r of plan.rows) {
        if(r.h<8 || r.h>=deadline) assert.equal(r.active,0);
        assert.equal(r.done,done+=r.active);
        assert.equal(r.waiting,r.h<8?0:cases-done);
        near(r.draw,r.rejected);
        near(r.liquid+r.air,r.it);
        assert.ok(r.draw<=budget && r.it<=7536 && r.active<=r.capacity);
        if(r.capacity<48) assert.ok(workHour(rd,r.capacity+1,r.ambient).draw>budget);
      }
    }
  }
}
console.log('RD110 replay passed · 196 solver comparisons and 108 queue scenarios');
if (process.argv.includes('--model-only')) process.exit(0);

async function smoke() {
  const {chromium} = require('playwright');
  const browser = await chromium.launch(process.env.CHROME_PATH ?
    {executablePath:process.env.CHROME_PATH,args:['--single-process','--in-process-gpu','--disable-gpu']} :
    {channel:'chrome'});
  try {
    const page = await browser.newPage({reducedMotion:'reduce'});
    const errors = [];
    page.on('pageerror',e=>errors.push(e.message));
    page.on('console',m=>{if(m.type()==='error') errors.push(m.text());});
    page.setDefaultTimeout(3500);
    const entry = pathToFileURL(file).href;
    const read = selector => page.locator(selector).innerText();
    const click = selector => page.locator(selector).click();
    const fit = async () => assert.ok(await page.evaluate(()=>
      document.documentElement.scrollWidth<=innerWidth &&
      ![...document.querySelectorAll('#ops button,#ops .ledger,#ops .metrics')].some(el=>el.scrollWidth>el.clientWidth+1)));
    await page.goto(entry+'?twin=unsupported');
    assert.match(await read('#error'),/Only public/);
    assert.equal(await read('#motion'),'Play flows');
    await click('#motion');
    assert.equal(await read('#motion'),'Pause flows');
    await click('#motion');
    await click('#move');
    assert.equal(await read('#clock'),'06:00');
    await click('#reset');
    assert.equal(await read('#clock'),'12:00');
    assert.equal(await page.inputValue('#posts'),'3');
    assert.equal(await read('#bought'),'384');
    await page.selectOption('#contract','all');
    assert.equal(await read('#bought'),'1,844');
    await page.locator('#rate').press('Home');
    assert.match(await read('#sensitivity'),/save/);
    await page.locator('#hours').press('End');
    assert.equal(await read('#fte'),'13.83');
    await click('[data-mode="routine"]');
    assert.ok(await page.isDisabled('#events'));
    await click('[data-mode="response"]');
    assert.match(await read('#inspector'),/Response cap/);
    await page.locator('#chart [aria-pressed=true]').press('ArrowRight');
    assert.equal(await read('#clock'),'13:00');
    await click('#prev');
    assert.equal(await read('#clock'),'12:00');
    await click('#next');
    assert.equal(await read('#clock'),'13:00');
    await click('#shifts button:last-child');
    assert.equal(await read('#clock'),'16:00');
    await click('#reset');
    for(const width of [320,390,768,900,1280]) {
      await page.setViewportSize({width,height:850});
      for(const d of refs) {
        await page.selectOption('#design',d.id);
        assert.equal(new URL(page.url()).searchParams.get('twin'),d.id);
        assert.equal(await page.locator('#scene use[href="#compute"]').count(),d.racks);
        for(const id of ['viewer','supply','noise']) {
          assert.ok((await page.getAttribute('#'+id,'href')).endsWith('?twin='+d.id));
        }
        for(const key of ['power','fabric','heat','water']) {
          await click('[data-flow="'+key+'"]');
          assert.equal(await page.getAttribute('#stage','data-trace'),key);
          await fit();
        }
        await click('[data-flow="water"]');
      }
    }
    await page.reload();
    assert.equal(await page.inputValue('#design'),refs[2].id);
    await click('#workLink');
    await page.waitForSelector('#replay');
    assert.equal(await page.isVisible('#planner'),false);
    assert.match(await read('#result'),/1\.73 MWh/);
    assert.equal(await page.locator('#busy .running').count(),38);
    await click('[data-plan="cool"]');
    assert.equal(await page.locator('#busy .running').count(),0);
    assert.match(await read('#activity'),/48 idle/);
    await page.locator('#deadline').press('Home');
    assert.match(await read('#result'),/miss the deadline/);
    await page.locator('#frame').press('End');
    await click('#play');
    await page.waitForFunction(()=>document.getElementById('frame').value==='1');
    await click('#play');
    assert.match(await read('#play'),/Play/);
    await click('#aheadHour');
    assert.match(await read('#period'),/02:00/);
    await click('#restore');
    for (const width of [320,390,768,900,1280]) {
      await page.setViewportSize({width,height:850});
      await fit();
      await page.locator('#cases').press('End');
      await page.locator('#budget').press('Home');
      await page.locator('#offset').press('Home');
      await fit();
      await click('#restore');
    }
    await click('#plannerLink');
    await page.waitForSelector('#planner');
    assert.equal(await page.inputValue('#design'),refs[2].id);
    // Exercise root-relative publication links in memory. No integrated build or network.
    const root = 'https://example.invalid/';
    await page.route('**/*',route=>{
      const url = new URL(route.request().url());
      if (url.pathname==='/operations.html') {
        return route.fulfill({contentType:'text/html',body:html.replace('href="../"','href="./"').replaceAll('../','')});
      }
      if (url.pathname==='/data/thermal-models.js') {
        return route.fulfill({path:path.resolve(__dirname,'../data/thermal-models.js')});
      }
      return route.abort();
    });
    await page.goto(root+'operations.html?twin=vertiv-027');
    assert.equal(await page.inputValue('#design'),'vertiv-027');
    assert.ok(await page.isVisible('#noise'));
    for(const [id,route] of Object.entries({viewer:'viewer/',supply:'supply-chain.html',noise:'noise.html'})) {
      assert.equal(await page.locator('#'+id).evaluate(a=>a.href),root+route+'?twin=vertiv-027');
    }
    await page.goto(root+'operations.html#work');
    await page.waitForSelector('#replay');
    assert.match(await read('#result'),/360 cases/);
    assert.deepEqual(errors,[]);
    console.log('Operations browser passed · three designs, five widths, staffing, traces and keyboard controls');
  } finally {
    await browser.close();
  }
}
smoke().catch(err=>{console.error(err);process.exitCode=1;});
