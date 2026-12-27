// Offline Playwright regression for the 2024 proposal. No PDF or live service required.
// California Energy Commission, CEC-700-2024-001-F, May 2024, TN 256587
// https://efiling.energy.ca.gov/GetDocument.aspx?DocumentContentId=92396&tn=256587
// Checked 2026-12-27 under https://www.energy.ca.gov/conditions-of-use
// PDF SHA-256 78dc2c7cde21180f71eece2b5d299f37109b50c8df0803e074b0d483b4b3c885
// Printed pp. 3-7 and 4.18-3 (PDF 30, 334) isolate the cooling quantity.
// Printed p. 4.13-5 (PDF 293) gives the inventory. PDF 235 discusses landscaping.
const assert = require('node:assert/strict');
const path = require('node:path');
const {chromium} = require('playwright');
const id = 'martin-santa-clara-ca';
const origin = 'https://twins.test';
const root = path.resolve(__dirname,'..');
// Convert cubic inches to US liquid gallons independently of the viewer's metric path.
const gallons = 0.8 * 43560 * 12 ** 3 / 231;
const litres = gallons * 3.785411784;

async function checkBasis(page) {
  const result = await page.evaluate(() => {
    const s = TWIN, m = THERMAL_MODELS.twins[s.id], w = m.wue_onsite;
    const missing = [
      [null,m], [s,null], [{...s,id:'other'},m], [{...s,counts:{chiller:47}},m],
      [{...s,parts:[]},m], [{...s,types:[]},m], [{...s,groups:[]},m],
      [{...s,groups:s.groups.map(g => g === 'Proposed chiller 48' ? 'Proposed chiller 1' : g)},m],
      ...[{id:'other'}, {it_mw:0}, {it_mw:63}, {capacity_kind:'facility'}, {topology:'tower'},
        {model_scope:'screening'}, {wue_onsite:null},
        ...[{unit:'gal/kWh'}, {value:'0.02'}, {value:0}, {value:0.03}, {basis:'measured'}]
          .map(edit => ({wue_onsite:{...w,...edit}}))].map(edit => [s,{...m,...edit}])
    ];
    return [martinChillers(s,m), m.annual_water_est.onsite_m3_per_yr,
      missing.every(([t,model]) => martinChillers(t,model) === null)];
  });
  assert.deepEqual(result,[48,8410,true]);
  assert.equal(require('../twins/martin-santa-clara-ca/site.json').roof_units.count,48);
}

async function check(browser,width,height) {
  const mobile = width < 640;
  const page = await browser.newPage({viewport:{width,height},isMobile:mobile,hasTouch:mobile});
  const errors = [];
  page.on('pageerror', e => errors.push(e.message));
  // A single in-memory origin lets WebGL read the local satellite texture.
  await page.route('**/*', route => {
    const url = new URL(route.request().url());
    const file = path.resolve(root,'.' + url.pathname);
    if (url.origin !== origin || !file.startsWith(root + path.sep) ||
        !/\.(html|js|jpg)$/.test(file)) return route.abort();
    return route.fulfill({path:file});
  });
  const press = selector => mobile ? page.tap(selector) : page.click(selector);
  try {
    await page.goto(origin + '/viewer/index.html?twin=' + id);
    await page.waitForFunction(() => window.__ready);
    if (!mobile) await checkBasis(page);
    if (mobile) await press('#mobile-details');
    await press('#martin-water > summary');
    const read = key => page.innerText('#martin-' + key);
    assert.equal(await read('rate'),'82.2 L/min · 21.7 US gpm');
    assert.match(await read('screen'),/48.00 MW IT.*8,410 m³\/year, 8.52×/);
    const snapshot = () => page.evaluate(() => JSON.stringify([TWIN,THERMAL_MODELS.twins[TWIN.id],
      window.__model,document.querySelector('#waterbox').textContent]));
    const before = await snapshot();
    await press('#martin-hours');
    assert.notEqual(await read('duration'),'200 h');
    assert.equal(await snapshot(),before);
    const flows = await page.locator('#martin-hours').evaluate(input => {
      const block = document.querySelector('#martin-volume'), plot = block.parentElement;
      return Array.from({length:46}, (_,i) => {
        input.value = String(50 + 10*i);
        input.dispatchEvent(new Event('input'));
        return ['duration','rate','unit'].map(k => document.getElementById('martin-' + k).textContent)
          .concat(block.offsetWidth/plot.clientWidth,block.offsetHeight/plot.clientHeight);
      });
    });
    flows.forEach(([duration,rate,unit,x,y],i) => {
      const h = 50 + 10*i, gpm = gallons / 60 / h, lpm = gpm * 3.785411784;
      assert.equal(duration,h + ' h');
      assert.equal(rate,lpm.toFixed(1) + ' L/min · ' + gpm.toFixed(1) + ' US gpm');
      assert.equal(unit,(lpm/48).toFixed(2) + ' L/min each if all 48 share equally');
      assert.ok(Math.abs(x-h/500)<0.004 && Math.abs(y-lpm/350)<0.01);
    });
    assert.equal(await snapshot(),before);
    assert.ok(await page.locator('#right').evaluate(el => el.scrollWidth <= el.clientWidth));
    const fixed = await read('rate');
    const screens = await page.evaluate(() => {
      function set(id,value) {
        const el = document.getElementById(id);
        el.value = String(value);
        el.dispatchEvent(new Event('input'));
      }
      set('sT',25);
      set('sA',45);
      return Array.from({length:91}, (_,i) => {
        set('sU',i+10);
        return document.getElementById('martin-screen').textContent;
      });
    });
    screens.forEach((screen,i) => {
      const kw = 640 * (i+10), water = kw * 24 * 365 / 50;
      assert.ok(screen.includes((kw/1000).toFixed(2) + ' MW IT'));
      assert.ok(screen.includes(Math.round(water/1000).toLocaleString('en-US') +
        ' m³/year, ' + (water/litres).toFixed(2) + '×'));
    });
    assert.equal(await read('rate'),fixed);
    await press('#martin-water details summary');
    const study = await read('water');
    for (const phrase of ['0.8 acre-feet/year','4.18-3','4.13-5','TN 256587','PDF p. 235',
      'hypothetical','actual water service are unknown','Both volumes are estimates']) {
      assert.ok(study.includes(phrase),phrase);
    }
    assert.ok(await page.locator('#right').evaluate(el => el.scrollWidth <= el.clientWidth));
    assert.deepEqual(errors,[]);
    console.log(width + '×' + height + ' passed, 46 wet durations and 91 IT loads');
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
