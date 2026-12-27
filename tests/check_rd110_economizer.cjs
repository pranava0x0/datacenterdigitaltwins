// Local Chrome + Playwright. No network or new model artifacts.
// Publisher PDFs checked in memory 2026-12-27. SHA-256 of the reviewed bytes:
// Schneider Electric RD110DS revision 3, pp. 3–4 (RD110DSR3-GB300.pdf)
// f1f6ecf8da39a77e4d8710c955fad5da58dc4f4859e844e1598c639637bfabb0
// Economizer Modes of Data Center Cooling Systems, WP132 rev 0 p. 3 (SPD_JNIN-7RMNRX_EN)
// 9fea83fc715d6ec24fe4c553f3fc87d1c91281585ea48f3dda4bfbc0b1b351a2
const assert = require('node:assert/strict');
const path = require('node:path');
const {pathToFileURL} = require('node:url');
const {chromium} = require('playwright');
const url = pathToFileURL(path.resolve(__dirname, '../viewer/index.html')).href + '?twin=gb300-nvl72-hall';

async function checkBalance(page) {
  const count = await page.evaluate(() => {
    const m = TWIN.meta.model, initial = window.__model;
    const changed = overrides => ({...TWIN, meta:{...TWIN.meta, model:{...m,...overrides}}});
    const invalid = [
      [null,initial,10], [{...TWIN,id:'other'},initial,10], [changed({ht_chiller_cop:0}),initial,10],
      [changed({free_approach_k:9}),initial,10], [changed({cdu_approach_k:4}),initial,10],
      [{...TWIN,meta:{model:m}},initial,10], [TWIN,null,10], [TWIN,{...initial,Ta:NaN},10],
      [TWIN,{...initial,htSupply:0},10], [TWIN,initial,5], [TWIN,initial,15], [TWIN,initial,NaN]
    ];
    if (invalid.some(args => rd110Economizer(...args) !== null)) throw Error('invalid comparison accepted');
    let checked = 0;
    for (const u of [0.1,0.5,1]) {
      // Independent energy balance at fixed utilization, including networking idle load.
      const it = 6816*u + 288 + 432*u;
      const liquid = 5929.92*u, air = it - liquid;
      const fixed = it*0.024 + air*0.035;
      for (let ts=25; ts<=45; ts++) for (let ta=-5; ta<=45; ta++) {
        const live = TwinModel.cooling(m,u,ts,ta);
        for (let gap=6; gap<=14; gap++) {
          const trial = rd110Economizer(TWIN,live,gap);
          const expected = fixed + (ta > 23-gap ? air/5 : 0) + (ta > ts-3-gap ? liquid/9 : 0);
          if (Math.abs(trial.trialKW-expected)>1e-8 || Math.abs(trial.floor-fixed)>1e-8 ||
              trial.outside !== (ta>39.3) || (gap===10 && trial.trialKW!==live.coolingKw)) {
            throw Error(JSON.stringify({u,ts,ta,gap,trial,expected}));
          }
          checked++;
        }
      }
    }
    return checked;
  });
  assert.equal(count,28917);
  console.log(count + ' independent balances passed');
}

async function check(browser,width,height) {
  const mobile = width < 640;
  const page = await browser.newPage({viewport:{width,height},isMobile:mobile,hasTouch:mobile});
  const errors = [];
  page.on('pageerror',e => errors.push(e.message));
  await page.route(/^https?:/, route => route.abort());
  const press = selector => mobile ? page.tap(selector) : page.click(selector);
  try {
    await page.goto(url);
    await page.waitForFunction(() => window.__ready);
    const before = () => page.evaluate(() => JSON.stringify([TWIN.meta.model,window.__model,
      document.getElementById('model').innerHTML,document.getElementById('loop-comparison').innerHTML]));
    const saved = await before();
    if (!mobile) await checkBalance(page);
    if (mobile) await press('#mobile-details');
    await press('#modelbox > summary');
    await press('#economizer > summary');
    const panel = page.locator('#economizer');
    assert.equal(await page.innerText('#base-cooling'),'Model · 237.1 kW');
    assert.equal(await page.innerText('#trial-cooling'),'Trial · 558.3 kW');
    assert.match(await panel.innerText(),/321.2 kW more/);
    await page.locator('#yard-gap').press('Home');
    assert.equal(await page.inputValue('#yard-gap'),'6');
    assert.equal(await page.innerText('#trial-cooling'),'Trial · 237.1 kW');
    await page.locator('#yard-gap').press('End');
    assert.equal(await page.inputValue('#yard-gap'),'14');
    assert.equal(await before(),saved);

    // Exercise the actual UI update handlers. Check both equality and the next degree.
    const readings = await page.evaluate(() => {
      const get = id => document.getElementById(id);
      const set = (id,v) => {
        get(id).value = String(v);
        get(id).dispatchEvent(new Event('input'));
      };
      set('yard-gap',10);
      if (get('trial-curve').getAttribute('d') !== get('base-curve').getAttribute('d')) throw Error('curve mismatch');
      const read = ta => {
        set('sA',ta);
        return [get('trial-cooling').textContent, get('ambient-scope').classList.contains('outside')];
      };
      const normal = [13,14,27,28,39,40].map(read);
      set('sT',25);
      const reverse = [read(13),get('cooling-steps').rows[0].cells[0].textContent];
      set('sT',26);
      const together = [read(13),read(14)];
      const corners = get('trial-curve').getAttribute('d').match(/H[\d.]+/g);
      set('sU',50);
      return {normal,reverse,together,coincident:corners[0]===corners[1],
        steps:[...get('cooling-steps').rows].map(row => row.cells[2].textContent)};
    });
    const reading = (kw,outside=false) => ['Trial · ' + kw + ' kW',outside];
    assert.deepEqual(readings.normal,[reading('237.1'),reading('558.3'),reading('558.3'),
      reading('1217.2'),reading('1217.2'),reading('1217.2',true)]);
    assert.deepEqual(readings.reverse,[reading('896.0'),'CDUs']);
    assert.deepEqual(readings.together,[reading('237.1'),reading('1217.2')]);
    assert.ok(readings.coincident);
    assert.deepEqual(readings.steps,['+189.4 kW','+329.4 kW']);
    await press('#economizer details summary');
    assert.match(await panel.innerText(),/RD110DS revision 3/);
    assert.match(await panel.innerText(),/White Paper 132 revision 0/);
    assert.equal(await panel.locator('a').count(),0);
    assert.ok(await page.locator('#right').evaluate(el => el.scrollWidth <= el.clientWidth));
    assert.deepEqual(errors,[]);
    console.log(width + '×' + height + ' passed');
  } finally {
    await page.close();
  }
}

(async () => {
  const browser = await chromium.launch({
    ...(process.env.CHROME_PATH ? {executablePath:process.env.CHROME_PATH} : {channel:'chrome'}),
    args:['--use-angle=swiftshader']
  });
  try {
    await check(browser,1366,900);
    await check(browser,390,844);
    await check(browser,320,640);
  } finally {
    await browser.close();
  }
})().catch(e => { console.error(e); process.exitCode = 1; });
