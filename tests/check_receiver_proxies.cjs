// Offline WebGL viewer. Frozen geometry, synthetic noise values only.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const {chromium} = require('playwright');
const root = path.resolve(__dirname, '..');
const origin = 'https://twins.test';
const catalog = require('../twins/catalog.json').filter(r => r.published);
function scene(id) {
  const text = fs.readFileSync(path.join(root,'twins',id,'out','scene.js'),'utf8');
  return JSON.parse(text.slice(text.indexOf('=')+1).trim().replace(/;$/,''));
}
const markers = s => s.parts.filter(p => s.types[p[0]].key === 'home');

// All published scenes, including designs that must bypass the adapter.
async function inventory(page) {
  let sites = 0, proxies = 0;
  for (const {id,builder} of catalog) {
    const s = scene(id), legacy = builder === 'realsite';
    const count = await page.evaluate(({json,legacy}) => {
      const s = JSON.parse(json);
      const before = JSON.stringify(s), view = legacySiteView(s);
      if (!legacy) return view === s ? 0 : -1;
      const type = key => view.types.find(t => t.key === key);
      if (view === s || view.parts !== s.parts || view.groups !== s.groups || view.meta !== s.meta ||
          view.cameras.homes.eye !== s.cameras.homes.eye || view.cameras.homes.target !== s.cameras.homes.target ||
          type('home').info.confidence !== 'estimate' || type('wall').info.confidence !== 'estimate' ||
          /OpenStreetMap|confirmed/.test(JSON.stringify([type('wall'),type('home')])) ||
          JSON.stringify(s) !== before) throw Error(s.id);
      const ps = s.parts.filter(p => s.types[p[0]].key === 'home');
      const reversed = ps.slice().reverse();
      const indices = receiverIndices(view,reversed.map(p => ({x:p[1],z:p[3]})));
      if (indices.length !== ps.length || reversed.some((p,i) => view.parts[indices[i]] !== p))
        throw Error('receiver join drift: '+s.id);
      for (const p of ps) {
        const group = s.groups[p[9]], rows = receiverLocation(group);
        const numbers = group.match(/\d+/g);
        if (rows[0][1] !== numbers[0] || parseInt(rows[1][1]) !== Number(numbers.at(-1))) throw Error('marker drift');
      }
      return ps.length;
    },{json:JSON.stringify(s),legacy});
    assert.equal(count,legacy ? s.counts.home : 0,id);
    if (legacy) sites++;
    proxies += count;
  }
  assert.deepEqual([sites,proxies],[12,1552]);
  assert.ok(await page.evaluate(() => {
    const levels = (indices,homes) => receiverScreening(2,indices,{homes}).levels;
    return !receiverLocation('Home 1 (<img>)').length &&
      [[0,0],[0,undefined],[0],[,1]].every(idx => !levels(idx,[42,53]).length) &&
      [undefined,[],[1],[1,NaN],[1,null],[1,'2'],[1,2,3],[,1],[1,,],new Array(2)].every(vals => !levels([0,1],vals).length) &&
      levels([2,1],[0,0]).length === 2;
  }));
  assert.ok(await page.evaluate(() => {
    const s = {types:[{key:'home'}],counts:{home:2},parts:[[0,967,0,115],[0,-0.3,0,5.1]]};
    const other = {x:-0.1-0.2,z:5.1};
    const valid = homes => receiverScreening(2,receiverIndices(s,homes),{homes:[45,55]}).levels.length === 2;
    return valid([{x:967.000049,z:114.999951},other]) &&
      !valid([{x:967.49,z:115.49},other]) && !valid([{x:967.000051,z:115},other]) &&
      !valid([{x:967,z:114.999949},other]) && !valid([other,other]) &&
      !valid([,other]) && !valid([{x:'967',z:115},other]) && !valid([{x:967,z:NaN},other]);
  }),'four-decimal receiver positions and invalid joins');
  console.log('12 legacy scenes, 1552 markers, 8 unrelated scenes and invalid joins passed');
}

function fixture(s,limit) {
  const homes = markers(s).map(p => ({x:p[1],z:p[3]}));
  const values = homes.map((_,i) => [45,45.1,55,55.1][i] ?? 0);
  return {homes,default_limit:{dba:limit},default_mode:'demo',variants:[{id:'base'}],
    modes:['demo','missing'].map(id => ({id,label:id,desc:'Synthetic test case.'})),
    results:{'demo|base':{grid:'a',homes:values,receivers:[{id:'E150',dba:48},{id:'W150',dba:57},{id:'E50',dba:89}]},
      'missing|base':{grid:'a'}},geometry:{},kinds:{},site:{fence:[0,0,1,1]},
    grid:{lo:20,chars:'a',nx:1,nz:1,x0:0,z0:0,cell:1}};
}

async function check(browser,id,width,height,limit,shifted=false) {
  const mobile = width < 640, s = scene(id), noise = fixture(s,limit), n = markers(s).length;
  if (shifted) {
    noise.homes[0].x += 0.49;
    noise.homes[0].z += 0.49;
  } else if (n) {
    noise.modes.push({id:'sparse',label:'Sparse',desc:'Synthetic missing level.'});
    const demo = noise.results['demo|base'];
    noise.results['sparse|base'] = {...demo,homes:demo.homes.slice()};
    delete noise.results['sparse|base'].homes[1];
  }
  const page = await browser.newPage({viewport:{width,height},isMobile:mobile,hasTouch:mobile});
  const errors = [];
  page.on('pageerror',e => errors.push(e.message));
  await page.route('**/*',route => {
    const u = new URL(route.request().url()), file = path.resolve(root,'.'+u.pathname);
    if (u.origin !== origin || !file.startsWith(root+path.sep)) return route.abort();
    if (u.pathname === '/data/noise-'+id+'.js') {
      // JSON turns holes into null. Construct a real hole in the synthetic script.
      const sparse = n && !shifted ? "delete NOISE.results['sparse|base'].homes[1];" : '';
      return route.fulfill({contentType:'application/javascript',body:'window.NOISE='+JSON.stringify(noise)+';'+sparse});
    }
    if (!/\.(html|js|json|jpg)$/.test(file) || !fs.existsSync(file)) return route.abort();
    return route.fulfill({path:file});
  });
  const press = q => mobile ? page.tap(q) : page.click(q);
  const fits = async q => assert.ok(await page.locator(q).evaluate(e => e.scrollWidth <= e.clientWidth),q);
  async function pick(part) {
    await page.evaluate(p => {
      const [x,y,z] = p.slice(1,4);
      __twin.setLayers([TWIN.types[p[0]].layer]);
      __twin.flyTo({eye:[x,y+25,z+1],target:[x,y,z]},0);
    },part);
    if (mobile) { await page.touchscreen.tap(width/2,height/2); await press('#mobile-details'); }
    else await page.mouse.click(width/2,height/2);
    await fits('#right');
    return page.innerText('#sel');
  }
  try {
    await page.goto(origin+'/viewer/index.html?twin='+id+'&conf=1&cam=homes');
    await page.waitForFunction(() => window.__ready);
    assert.ok(await page.evaluate(() => !document.querySelector('#c').getContext('webgl2').isContextLost()));
    if (id === 'aws-new-carlisle-in' && !shifted) await inventory(page);
    const {eye,target} = s.cameras.homes;
    assert.deepEqual(await page.evaluate(() => __twin.getCam()),{eye,target});
    if (mobile) await press('#mobile-controls');
    assert.equal(await page.textContent('#camera-view option:checked'),n ? 'Receiver context' : 'Site context · no receiver markers');
    await press('#viewer-settings > summary');
    if (n) assert.match(await page.innerText('#conflegend'),new RegExp(n+' receiver proxies are estimates'));
    else assert.match(await page.innerText('#subtitle'),/No receiver markers/);
    await fits('#left');
    if (mobile) await press('#left [data-close-panel]');
    const wall = s.parts.find(p => s.types[p[0]].key === 'wall' && p[5] < 1);
    const building = await pick(wall);
    assert.match(building,/Modeled building envelope[\s\S]*As-built geometry is unverified/);
    assert.doesNotMatch(building,/OpenStreetMap|confirmed/);
    if (id === 'aws-wilmington-oh') {
      const screen = group => s.parts.find(p => s.types[p[0]].key === 'screen' && s.groups[p[9]] === group);
      assert.match(await pick(screen('Building 2')),/Modeled building envelope[\s\S]*Building 2[\s\S]*screening walls/);
      const barrier = await pick(screen('Screening wall'));
      assert.match(barrier,/Screening wall/);
      assert.doesNotMatch(barrier,/Modeled building envelope/);
    }
    if (n) {
      if (mobile) await press('#right [data-close-panel]');
      const proxy = await pick(markers(s)[0]);
      assert.match(proxy,/Modeled receiver proxy[\s\S]*nearest selected original footprint[\s\S]*bounding box[\s\S]*Façade/);
      assert.match(proxy,/estimate[\s\S]*Occupancy and on-site measurements are unverified/);
      assert.doesNotMatch(proxy,/OpenStreetMap|confirmed|probable home/i);
    }
    await press('#noisebox > summary');
    await press('#nload');
    await page.waitForSelector('#nmode');
    const summary = () => page.locator('#nsum tr').evaluateAll(rows => rows.map(r => [...r.cells].map(c => c.textContent)));
    const separate = 'Separate check · 150 m beyond modeled fence';
    if (!shifted) assert.deepEqual(await summary(),[...(n ? [['Modeled receiver proxies',String(n)],['Highest modeled level','55.1 dB(A)'],
      ['Proxies above 45 dB(A)','3'],['Proxies above 55 dB(A)','1']] : [['Receiver proxies','No markers in this scene']]),
      [separate,'48 to 57 dB(A)']]);
    const note = await page.innerText('#nnote');
    assert.ok(note.includes(limit ? 'Configured contour reference '+limit+' dB(A)' : 'Default contour reference (configuration unavailable) 45 dB(A)'));
    assert.match(note,/Screening only. Compliance and occupancy are unverified/);
    if (n) {
      if (!shifted) {
        assert.match(await page.innerText('#sel'),/Modeled level\s+45.0 dB\(A\)/);
        await page.selectOption('#nmode','sparse');
        assert.ok(await page.evaluate(() => !(1 in NOISE.results['sparse|base'].homes)));
      }
      assert.deepEqual(await summary(),[['Modeled receiver proxies',String(n)],['Proxy levels','Unavailable'],[separate,'48 to 57 dB(A)']]);
      assert.doesNotMatch(await page.innerText('#sel'),/Modeled level|NaN/);
      assert.doesNotMatch(await page.innerText('#nnote'),/markers show their modeled levels/);
    }
    await fits('#right');
    await page.selectOption('#nmode','missing');
    assert.deepEqual(await summary(),[...(n ? [['Modeled receiver proxies',String(n)],['Proxy levels','Unavailable']] :
      [['Receiver proxies','No markers in this scene']]),[separate,'Unavailable']]);
    assert.doesNotMatch(await page.innerText('#sel'),/Modeled level/);
    await page.selectOption('#nmode','');
    assert.deepEqual(await summary(),[]);
    assert.ok(await page.evaluate(() => JSON.stringify(TWIN)) === JSON.stringify(s),'scene mutation');
    assert.ok(await page.evaluate(() => JSON.stringify(NOISE)) === JSON.stringify(noise),'noise mutation');
    assert.deepEqual(errors,[]);
    console.log(id,width+'×'+height,'passed, actual picks and synthetic noise UI',shifted ? 'shifted' : n ? 'valid and sparse' : 'empty');
  } finally { await page.close(); }
}

(async () => {
  const browser = await chromium.launch({...(process.env.CHROME_PATH ? {executablePath:process.env.CHROME_PATH} : {channel:'chrome'}),
    args:['--use-angle=swiftshader']});
  try {
    await check(browser,'aws-new-carlisle-in',1366,900,55);
    await check(browser,'aws-new-carlisle-in',390,844,55,true);
    await check(browser,'cyrusone-chandler-az',320,640,50);
    await check(browser,'xai-southaven-colonial-hills',390,844,55);
    await check(browser,'aws-wilmington-oh',1366,900,55);
    await check(browser,'related-oracle-saline-mi',320,640,55);
    await check(browser,'stargate-abilene-tx',1366,900);
  } finally { await browser.close(); }
})().catch(e => { console.error(e); process.exitCode=1; });
