// Local regression for the OneCore comparison. Requires Playwright and installed Chrome.
const assert = require('node:assert/strict');
const path = require('node:path');
const {pathToFileURL} = require('node:url');
const {chromium} = require('playwright');
const input = require('../twins/vertiv-onecore-12p5/power.json');
const flow = require('../data/loadflow-vertiv-onecore-12p5.json');
const url = pathToFileURL(path.resolve(__dirname, '../viewer/index.html')).href + '?twin=vertiv-onecore-12p5';

async function checkBasis(page) {
  assert.deepEqual(await page.evaluate(() => TWIN.meta.power), flow);
  assert.deepEqual(flow.assumptions, input.assumptions);
  assert.equal(input.trains.length, 4);
  assert.ok(input.trains.every(t => t.mva === 5 && t.carries.join() === 'it,mech'));
  assert.equal(input.racks.reduce((sum,r) => sum + r.n*r.kw, 0), 12494.4);
  const rejected = await page.evaluate(() => {
    const scene = {id:TWIN.id, meta:{power:TWIN.meta.power, params:TWIN.meta.params}};
    const mutations = [
      t => t.id = 'other',
      t => delete t.meta.power,
      t => t.meta.params.compute_kw++,
      t => t.meta.power.assumptions.mech_power_factor = 0,
      t => t.meta.power.cases.pop(),
      t => t.meta.power.cases[1].trains[0].rating_mva = 0,
      t => t.meta.power.cases[2].trains[0].lv_voltage_pu = NaN,
      t => t.meta.power.cases[3].trains.forEach(r => r.loading_pct = 90),
      t => t.meta.power.cases[4].trains.forEach(r => r.lv_voltage_pu = 0.99),
      t => t.meta.power.cases[0].trains[0].load_kw++,
    ];
    return mutations.map(change => {
      const t = structuredClone(scene);
      change(t);
      return oneCorePaths(t) === null;
    });
  });
  assert.ok(rejected.every(Boolean));
  // Independent three-phase current calculation. Bound the effect of voltage rounding.
  const amps = (kva, pu) => kva / (Math.sqrt(3) * input.lv_kv * pu);
  const p = 12494.4 / 0.97;
  const q = p * Math.sqrt(0.99 ** -2 - 1) + 2000 * Math.sqrt(0.90 ** -2 - 1);
  const states = await page.evaluate(() => oneCorePaths(TWIN));
  for (const c of flow.cases) {
    const n = c.trains.length;
    const kva = Math.sqrt((p + 2000)**2 + q**2) / n;
    const state = states[c.out ? 1 : 0];
    assert.ok(Math.abs(state.mva * 1000 - kva) < 1e-8);
    for (const t of c.trains) {
      assert.equal(t.lv_voltage_pu, state.v);
      assert.equal(t.loading_pct, state.max);
      assert.equal(t.load_kw, Math.round(state.mw * 1000));
      const upper = 100 * amps(kva, t.lv_voltage_pu - 0.00005) / amps(5000, 1);
      assert.ok(upper < t.loading_pct - 0.05);
    }
  }
}

async function check(browser, width, height) {
  const mobile = width < 640;
  const page = await browser.newPage({viewport:{width,height}, isMobile:mobile, hasTouch:mobile});
  const errors = [];
  page.on('pageerror', e => errors.push(e.message));
  await page.route(/^https?:/, route => route.abort());
  const press = selector => mobile ? page.tap(selector) : page.click(selector);
  try {
    await page.goto(url);
    await page.waitForFunction(() => window.__ready);
    if (!mobile) await checkBasis(page);
    const snapshot = () => page.evaluate(() => JSON.stringify([TWIN.meta.power, window.__model]));
    const before = await snapshot();
    if (mobile) await press('#mobile-details');
    await press('#path-current > summary');
    const panel = page.locator('#path-current');
    assert.match(await panel.innerText(), /77.2% normally and 103.5%/);
    async function verify(normal, outage) {
      assert.deepEqual(await panel.locator('strong').allTextContents(), [normal, outage]);
      const above = parseFloat(outage) > 100;
      assert.equal(await panel.locator('.above').count(), Number(above));
      assert.equal(await panel.locator('#three-paths i').evaluate(el =>
        parseFloat(el.style.width) > parseFloat(getComputedStyle(el).getPropertyValue('--rating'))), above);
    }
    await verify('77.02%', '103.36%');
    await press('#unity-pf');
    await verify('75.69%', '101.57%');
    await press('#nominal-voltage');
    await verify('74.40%', '99.21%');
    await press('#unity-pf');
    await verify('75.71%', '100.95%');
    await press('#nominal-voltage');
    await verify('77.02%', '103.36%');
    assert.equal(await snapshot(), before);
    assert.equal(await page.inputValue('#pcase'), '-1');
    await press('#path-current details summary');
    assert.match(await panel.innerText(), /SL-80761/);
    assert.ok(await page.locator('#right').evaluate(el => el.scrollWidth <= el.clientWidth));
    assert.deepEqual(errors, []);
    console.log(width + '×' + height + ' passed, both states and all four switch combinations');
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
    await check(browser, 1366, 900);
    await check(browser, 390, 844);
    await check(browser, 320, 640);
  } finally {
    await browser.close();
  }
})().catch(e => { console.error(e); process.exitCode = 1; });
