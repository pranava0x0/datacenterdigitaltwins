// Offline Chrome checks. Indexed NJDEP announcements, no downloaded source material.
// https://dep.nj.gov/newsrel/26_0044/ (2026-09-22, original assessment)
// https://dep.nj.gov/newsrel/26_0058/ (2026-12-21, updated fourth paragraph)
// The Governor's Office and NJDEP differ on mitigation. No signed order reviewed.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const {chromium} = require('playwright');
const vineland = 'dataone-vineland';
const root = path.resolve(__dirname,'..');
const origin = 'https://twins.test';
const site = require('../twins/dataone-vineland/site.json');
const total = site.gens.reduce((sum,row) => sum + row.count,0);
assert.equal(total,62);
assert.equal(total / 32,1.9375);

// The integrated noise bundle is outside this checkout. This display-only fixture
// exercises legacy strings, compressed grid decoding and lookup keys without a solver.
function noiseFixture(historical) {
  const modes = [
    {id:'outage',...(historical ? site.mode_labels.outage :
      {label:'Outage: all diesel generators',desc:'All diesel sets running.'})},
    {id:'test',label:'Test of one diesel generator',desc:'One diesel generator running.'}
  ];
  const variants = [{id:'base'}, {id:'quiet',label:'Diesel enclosures',desc:'Quieter diesel sets'}];
  const results = {};
  for (const m of modes) for (const v of variants) {
    results[m.id + '|' + v.id] = {grid:'a',receivers:[],homes:[]};
  }
  return {modes,variants,results,default_mode:'outage',geometry:{},
    grid:{lo:20,chars:'a',nx:1,nz:1,x0:0,z0:0,cell:1},site:{fence:[0,0,1,1]},
    kinds:{diesel:{name:'Diesel generator set',confidence:'estimate'}}};
}

async function check(browser,id,width,height) {
  const mobile = width < 640, historical = id === vineland;
  const page = await browser.newPage({viewport:{width,height},isMobile:mobile,hasTouch:mobile});
  const press = s => mobile ? page.tap(s) : page.click(s);
  const errors = [], fixture = noiseFixture(historical);
  page.on('pageerror',e => errors.push(e.message));
  await page.route('**/*',route => {
    const url = new URL(route.request().url()), file = path.resolve(root,'.'+url.pathname);
    if (url.origin !== origin || !file.startsWith(root+path.sep)) return route.abort();
    if (url.pathname === '/data/noise-' + id + '.js') {
      return route.fulfill({contentType:'application/javascript',body:'window.NOISE='+JSON.stringify(fixture)});
    }
    if (!/\.(html|js|jpg|json)$/.test(file)) return route.abort();
    return route.fulfill({path:file});
  });
  try {
    await page.goto(origin+'/viewer/index.html?twin='+id);
    await page.waitForFunction(() => window.__ready);
    const snapshot = () => page.evaluate(() => JSON.stringify([TWIN,THERMAL_MODELS.twins[TWIN.id],
      window.__model,SITE_RECORDS.sites[TWIN.id]]));
    const before = await snapshot();
    const scene = fs.readFileSync(path.join(root,'twins',id,'out','scene.js'),'utf8');
    const input = JSON.parse(scene.slice(scene.indexOf('=')+1).trim().replace(/;$/,''));
    assert.ok(JSON.stringify(JSON.parse(before)[0]) === JSON.stringify(input),'raw scene changed during startup');
    const original = await page.evaluate(() => {
      const s = TWIN;
      const parts = s.parts.filter(p => s.types[p[0]].key === 'gen');
      const [x,y,z] = parts[0].slice(1,4);
      __twin.flyTo({eye:[x,y+20,z+2],target:[x,y,z]},0);
      return [s.meta.subtitle,s.types[parts[0][0]].label,parts.length];
    });
    // Actual canvas picking, including touch on the two narrow viewports.
    if (mobile) await page.touchscreen.tap(width/2,height/2);
    else await page.mouse.click(width/2,height/2);
    if (mobile) await press('#mobile-details');
    const read = s => page.locator(s).innerText();
    const fits = s => page.locator(s).evaluate(el => el.scrollWidth <= el.clientWidth);
    assert.equal(await page.locator('#vineland').isVisible(),historical);
    if (historical) {
      assert.equal(original[2],32);
      assert.match(await read('#subtitle'),/62 natural-gas generators.*32 clusters/);
      assert.match(await read('#sel'),/Natural-gas generator cluster[\s\S]*32 clusters · 62 sets/);
      assert.match(await read('#sel'),/Drawn size/);
      assert.match(await page.locator('#kcfg div').filter({hasText:'Natural-gas generator sets'}).getAttribute('title'),/September 2026 inventory/);
      const panel = await read('#vineland');
      assert.match(panel,/Sep 22, 2026[\s\S]*62[\s\S]*Dec 21, 2026[\s\S]*58/);
      assert.match(panel,/all 62 running is hypothetical/);
      await press('#vineland summary');
      const disclosure = await read('#vineland');
      for (const phrase of ['1.9375','proxy frequency spectrum','26/P044','26/P058','indexed text','$486,000','Payment is unverified',
        'Governor’s Office','different mitigation amounts','signed order was unavailable','compliance remain unverified']) {
        assert.ok(disclosure.includes(phrase), phrase);
      }
      assert.doesNotMatch(disclosure,/\$1[.,]|\$[0-9]+ million/i);
      assert.ok(await fits('#right'));
      await press('#vineland summary');
      assert.ok(await page.evaluate(() => {
        const s = TWIN;
        const replace = count => ({meta:{config:[{element:'Natural-gas generator sets',count}]}});
        return !isVinelandInventory(null) && [{id:'other'}, {counts:{gen:31}}, {parts:s.parts.filter(p => s.types[p[0]].key !== 'gen')},
          {types:[]}, {meta:{}}, replace(58), replace('62')].every(edit => !isVinelandInventory({...s,...edit}));
      }));
    } else {
      assert.ok((await read('#subtitle')).startsWith(original[0]));
      assert.equal(await read('#sel b'),original[1]);
      assert.match(original[1],/Diesel/);
    }
    await press('#open-records');
    assert.equal(await page.locator('#vineland-record-note').isVisible(),historical);
    await press('#close-records');
    await press('#noisebox > summary');
    await press('#nload');
    await page.waitForSelector('#nmode');
    const mode = page.locator('#nmode');
    if (historical) {
      assert.equal(await read('#nmode option:checked'),'All 62 running · hypothetical');
      assert.match(await read('#nnote'),/Actual dispatch is unknown/);
      assert.match(await read('#nnote'),/Natural-gas generator clusters/);
      assert.doesNotMatch(await page.locator('#noisebox').textContent(),/diesel|as reported|state order/i);
      assert.doesNotMatch(await page.locator('#nvars label').getAttribute('title'),/diesel/i);
      assert.equal(await page.evaluate(() => vinelandNoiseView({...NOISE,
        variants:[{desc:'Generic diesel spectrum'}]}).variants[0].desc),'Generic diesel spectrum');
    } else {
      assert.equal(await read('#nmode option:checked'),fixture.modes[0].label);
      assert.match(await read('#nnote'),/Diesel generator set/);
    }
    await press('#nvars input');
    assert.match(await page.locator('#nnote a').getAttribute('href'),/mode=outage&variant=quiet/);
    await mode.selectOption('test');
    assert.match(await read('#nnote'),historical ? /modeled natural-gas generator test/ : /One diesel generator/);
    assert.match(await page.locator('#nnote a').getAttribute('href'),/mode=test&variant=quiet/);
    assert.ok(await fits('#right'));
    await mode.selectOption('');
    if (historical) assert.deepEqual(await page.evaluate(() => NOISE),fixture);
    assert.ok(await snapshot() === before,'scene, thermal inputs, live outputs or records changed');
    assert.deepEqual(errors,[]);
    console.log(id,width+'×'+height,'passed, actual scene and noise UI fixture');
  } finally { await page.close(); }
}

(async () => {
  const browser = await chromium.launch({
    ...(process.env.CHROME_PATH ? {executablePath:process.env.CHROME_PATH} : {channel:'chrome'}),
    args:['--use-angle=swiftshader']
  });
  try {
    for (const [w,h] of [[1366,900],[390,844],[320,640]]) await check(browser,vineland,w,h);
    await check(browser,'stargate-abilene-tx',1366,900); // same 62 sets, 32 clusters, different fuel
    await check(browser,'aws-new-carlisle-in',390,844);
  } finally { await browser.close(); }
})().catch(e => { console.error(e); process.exitCode = 1; });
