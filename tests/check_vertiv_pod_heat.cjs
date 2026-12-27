// Local viewer regression. Requires Node Playwright and an installed Chrome.
const assert = require('node:assert/strict');
const {pathToFileURL} = require('node:url');
const path = require('node:path');
const {chromium} = require('playwright');

const viewer = pathToFileURL(path.resolve(__dirname, '../viewer/index.html')).href;
const power = require('../twins/vertiv-027/power.json');
const flow = require('../data/loadflow-vertiv-027.json');

async function checkBasis(page) {
  assert.deepEqual(power.racks.map(r => [r.n, r.kw]), [[16,142],[24,10]]);
  assert.deepEqual(await page.evaluate(() => TWIN.meta.power), flow);
  const normal = flow.cases.find(c => c.case === 'Normal');
  assert.equal(normal.rack_kw, 142);
  assert.equal(normal.trains.length * normal.ups_output_kw_per_train, 2 * (968 + 288));
  const counts = await page.evaluate(() => [1,2].map(pod =>
    ['busbar','suprack'].map(key => TWIN.parts.filter(part =>
      TWIN.types[part[0]].key === key && TWIN.groups[part[9]].startsWith('Pod ' + pod + ',')).length)));
  assert.deepEqual(counts, [[8,12],[8,12]]);
  const excluded = await page.evaluate(() => {
    const t = TWIN, m = THERMAL_MODELS.twins[t.id];
    const altered = params => ({...t, meta:{params:{...t.meta.params, ...params}}});
    return [
      [t, null], [t, {...m, liquid_frac:0}], [t, {...m, liquid_frac_scope:'compute'}],
      [t, {...m, it_mw:1.256}], [{...t, id:'other'}, m], [altered({rack_kw:155}), m],
      [altered({support_rack_kw:0}), m], [{...t, counts:{}}, m], [{...t, meta:{}}, m]
    ].every(([scene, model]) => vertivPodBasis(scene, model) === null);
  });
  assert.ok(excluded);
}

async function check(browser, width, height) {
  const mobile = width < 640;
  const page = await browser.newPage({viewport:{width,height}, isMobile:mobile, hasTouch:mobile});
  const errors = [];
  page.on('pageerror', e => errors.push(e.message));
  await page.route(/^https?:/, route => route.abort());
  const press = selector => mobile ? page.tap(selector) : page.click(selector);
  try {
    await page.goto(viewer + '?twin=vertiv-027');
    await page.waitForFunction(() => window.__ready);
    if (!mobile) await checkBasis(page);
    const snapshot = () => page.evaluate(() => JSON.stringify([window.__model, TWIN.meta.power, THERMAL_MODELS.twins[TWIN.id]]));
    const initial = await snapshot();
    if (mobile) await press('#mobile-details');
    await press('#pod-heat > summary');
    assert.deepEqual(await page.locator('#pod-heat .heat-label span').allTextContents(),
      ['968 kW liquid','288 kW air','965.6 kW liquid','290.4 kW air']);
    await press('#support-same');
    assert.equal(await page.inputValue('#support-share'), '85');
    assert.equal(await page.innerText('#pod-air'), '188.4 kW air');
    assert.match(await page.innerText('#air-difference'), /^99\.6 kW less/);
    await press('#support-air');
    assert.equal(await page.inputValue('#support-share'), '0');
    assert.match(await page.innerText('#air-difference'), /^2\.4 kW more/);

    // Reconstruct air heat independently in tenths of a kW, including both endpoints.
    const rows = await page.evaluate(() => {
      const get = id => document.getElementById(id);
      const input = get('support-share');
      return Array.from({length:101}, (_, pct) => {
        input.value = String(pct);
        input.dispatchEvent(new Event('input'));
        return [parseFloat(get('pod-air').textContent), parseFloat(get('pod-liquid').textContent),
          parseFloat(get('scenario-liquid').style.width), get('capture-match').textContent,
          get('air-difference').textContent];
      });
    });
    rows.forEach(([air, liquid, widthPct, match, difference], pct) => {
      const airTenths = 1704 + 12 * (100 - pct); // 15% of 8 × 142 plus support remainder
      assert.equal(air, airTenths / 10);
      assert.equal(liquid, (12560 - airTenths) / 10);
      assert.ok(Math.abs(widthPct * 12.56 - liquid) < 0.001);
      const computeAir = 288 - 120 * (1 - pct / 100);
      assert.ok(match.includes((100 * (1 - computeAir / 1136)).toFixed(2) + '%'));
      if (pct === 2) assert.match(difference, /matches/);
    });
    assert.equal(await snapshot(), initial);
    await press('#pod-heat details summary');
    assert.match(await page.innerText('#pod-heat'), /SL-80148/);
    assert.ok(await page.locator('#right').evaluate(el => el.scrollWidth <= el.clientWidth));
    const fixed = await page.textContent('#pod-heat');
    await page.locator('#sU').evaluate(input => {
      input.value = '40';
      input.dispatchEvent(new Event('input'));
    });
    assert.equal(await page.evaluate(() => window.__model.u), 0.4);
    assert.equal(await page.textContent('#pod-heat'), fixed);
    assert.deepEqual(errors, []);
    console.log(width + '×' + height + ' passed, 101 support shares');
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
