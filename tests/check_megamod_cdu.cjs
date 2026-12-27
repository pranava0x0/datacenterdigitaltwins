// Offline viewer regression. Run with Node Playwright and an installed Chrome.
// Publisher PDF locators checked 2026-12-27. Direct PDF GET returned HTTP 403.
// Vertiv MegaMod HDX Combo RD2 R11/25, pp.14–16 (asset 49f2ef).
// CoolChip CDU 1350: SL-80005 (05/26) p.2 (4aa949) and SL-80233 (R07/26) p.8 (49daea).
const assert = require('node:assert/strict');
const {pathToFileURL} = require('node:url');
const path = require('node:path');
const {chromium} = require('playwright');
const id = 'vertiv-megamod-hdx-combo';
const url = pathToFileURL(path.resolve(__dirname, '../viewer/index.html')).href + '?twin=' + id;
const flow = require('../data/loadflow-vertiv-megamod-hdx-combo.json');
const input = require('../twins/vertiv-megamod-hdx-combo/power.json');

async function checkBasis(page) {
  assert.deepEqual(await page.evaluate(() => TWIN.meta.power), flow);
  assert.deepEqual(input.racks.map(r => [r.n,r.kw]), [[32,142],[40,16.4]]);
  const normal = flow.cases.find(c => c.case === 'Normal');
  assert.equal(normal.ups_output_kw_per_train * normal.trains.length, 5200);
  const inventory = await page.evaluate(() => [1,2,3,4].map(b =>
    ['busbar','suprack','cdu'].map(key => TWIN.parts.filter(p =>
      TWIN.types[p[0]].key === key && TWIN.groups[p[9]].startsWith('IT block ' + b + ',')).length)));
  assert.deepEqual(inventory, Array(4).fill([8,10,2]));

  const guard = await page.evaluate(() => {
    const t = TWIN, m = THERMAL_MODELS.twins[t.id];
    const changed = params => ({...t,meta:{...t.meta,params:{...t.meta.params,...params}}});
    const wrongGroup = t.groups.map(g => g === 'IT block 1, CDU 2' ? 'IT block 2, CDU 1' : g);
    const invalid = [
      [null,m], [t,null], [{...t,id:'other'},m], [t,{...m,it_mw:10}], [t,{...m,liquid_frac:0.87}],
      [changed({blocks:8}),m], [changed({cdus_per_block:0}),m], [changed({support_kw:0}),m],
      [{...t,meta:{}},m], [{...t,counts:{cdu:7}},m], [{...t,groups:wrongGroup},m],
      [{...t,parts:[]},m], [{...t,types:[]},m]
    ];
    return [m.liquid_frac, megaModDuty(t,m), megaModDuty(changed({future_blocks:0}),m),
      invalid.every(([s,c]) => megaModDuty(s,c) === null)];
  });
  assert.deepEqual(guard, [0.85,1131,1131,true]);
}

// Integer hundredths of kW avoid floating point comparisons at the rating crossover.
async function sweep(page) {
  const rows = await page.locator('#cdu-loss').evaluate(input => {
    const blocks = [...document.querySelectorAll('#cdu-cases .cdu-row')];
    return Array.from({length:201}, (_,step) => {
      input.value = String(step/2);
      input.dispatchEvent(new Event('input'));
      return blocks.map(row => [row.firstChild.textContent, row.lastChild.textContent,
        parseFloat(row.parentElement.querySelector('i').style.width), row.parentElement.classList.contains('short')]);
    });
  });
  const fmt = n => n.toLocaleString('en-US');
  const duty = 5200 * 87 / 4;
  rows.forEach((cases,step) => {
    assert.equal(cases.length,4);
    cases.forEach(([available, margin, width, short],i) => {
      const count = i < 2 ? 2 : 1, rating = i % 2 ? 1368 : 1350;
      const capacity = count * rating * (200 - step) / 2;
      assert.equal(available, fmt(rating) + ' × ' + count + ' → ' + fmt(capacity/100) + ' kW');
      assert.equal(margin, fmt(Math.abs(capacity-duty)/100) + ' kW ' + (capacity < duty ? 'short' : 'spare'));
      assert.equal(short,capacity < duty);
      assert.ok(Math.abs(width * 27.36 - capacity/100) < 0.002);
    });
  });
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
    const snapshot = () => page.evaluate(() => JSON.stringify([TWIN.meta, THERMAL_MODELS.twins[TWIN.id], window.__model]));
    const before = await snapshot();
    if (mobile) await press('#mobile-details');
    await press('#cdu-study > summary');
    const study = page.locator('#cdu-study');
    const margins = study.locator('strong');
    const nominal = ['1,569 kW spare','1,605 kW spare','219 kW spare','237 kW spare'];
    assert.deepEqual(await margins.allTextContents(),nominal);
    assert.equal(await page.innerText('#cdu-duty'),'1,131 kW');
    assert.deepEqual(await study.locator('.cdu-case b').allTextContents(),
      ['Both available · 565.5 kW each','One out · 1,131 kW on one CDU']);
    assert.match(await study.innerText(),/16\.22% for 1,350 kW and 17\.32% for 1,368 kW/);
    await press('#cdu-compare');
    assert.deepEqual(await margins.allTextContents(),
      ['1,110 kW spare','1,139.88 kW spare','10.5 kW short','4.44 kW spare']);
    assert.match(await study.innerText(),/87% to 87.5% liquid heat would add 6.5 kW/);
    assert.equal(1300 * 0.875 - 1131, 6.5);
    assert.ok(1368 * 0.83 < 1300 * 0.875);
    const bar = await study.evaluate(el => parseFloat(el.style.getPropertyValue('--duty')));
    assert.ok(Math.abs(bar * 27.36 - 1131) < 0.001);
    assert.ok(await page.locator('#right').evaluate(el => el.scrollWidth <= el.clientWidth));
    await sweep(page);
    assert.equal(await study.locator('.short').count(),4);
    await press('#cdu-reset');
    assert.deepEqual(await margins.allTextContents(),nominal);
    assert.ok(await page.locator('#cdu-sensitivity').isHidden());
    assert.equal(await snapshot(),before);
    assert.equal(await page.inputValue('#pcase'),'-1');
    await press('#cdu-study details summary');
    const text = await study.innerText();
    for (const phrase of ['R11/25, pp. 14–16','SL-80005 (05/26), p. 2 gives 1,350 kW',
      'SL-80233 (R07/26), p. 8 gives 1,368 kW','4°C approach','supply-to-return','PG25','N+1']) {
      assert.ok(text.includes(phrase),phrase);
    }
    assert.equal(await study.locator('a').count(),0);
    assert.ok(await page.locator('#right').evaluate(el => el.scrollWidth <= el.clientWidth));
    await page.locator('#sU').evaluate(input => {
      input.value = '40';
      input.dispatchEvent(new Event('input'));
    });
    assert.equal(await page.evaluate(() => window.__model.u),0.4);
    assert.equal(await study.innerText(),text);
    assert.deepEqual(errors,[]);
    console.log(width + '×' + height + ' passed, 201 deratings × 2 unit counts × 2 ratings');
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
