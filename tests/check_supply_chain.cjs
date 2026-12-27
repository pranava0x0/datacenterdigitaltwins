// Offline browser regression. Use CHROME_PATH for a local Chromium executable.
// Set SC_SINGLE_PROCESS=1 where the OS restricts Chromium child processes.
const assert = require('node:assert/strict');
const path = require('node:path');
const { pathToFileURL } = require('node:url');
const { chromium } = require('playwright');
const entry = pathToFileURL(path.resolve(__dirname, '../viz/supply-chain.html')).href;
const original = require('../research/raw/06-supply-chain.json');
const usd = x => '$' + (x / 1e6).toLocaleString('en-US', { maximumFractionDigits: 2 }) + 'M';

async function procurement(page) {
  const click = selector => page.locator(selector).click();
  const read = selector => page.locator(selector).innerText();
  const finish = async expected => assert.equal(await read('#finish strong'), expected + ' wk');
  const delay = (id, weeks) => page.locator('[data-delay=' + id + ']').evaluate((slider, n) => {
    slider.value = n;
    slider.dispatchEvent(new Event('input', { bubbles: true }));
  }, weeks);
  await page.goto(entry + '#schedule');
  await finish('85–110');
  assert.equal(await page.locator('#lanes button').count(), 7);
  assert.match(await read('#overtake'), /generator \+29 wk/);
  await click('#overtake');
  await finish('91–111');
  await page.locator('[data-delay=gen]').press('ArrowLeft');
  assert.equal(await page.locator('.lane.critical').count(), 2);
  await delay('gen', 24);
  await finish('86–110');
  assert.match(await read('#gates'), /Generator.*Transformer/);
  await click('#alternate summary');
  await page.fill('#bid [name=lo]', '50');
  await page.fill('#bid [name=hi]', '49');
  await page.fill('#bid [name=review]', '4');
  await click('#bid button');
  assert.equal(await page.locator('#bid').evaluate(form => form.checkValidity()), false);
  await finish('86–110');
  await page.fill('#bid [name=hi]', '70');
  await click('#bid button');
  await finish('85–110');
  assert.match(await read('#effect'), /54–74/);
  await click('#removeBid');
  await finish('86–110');
  await page.selectOption('#build', 'shell');
  await finish('24–42');
  await click('#pricing [data-key=machine]');
  assert.equal(await page.locator('#choices em').count(), 2);
  await click('[data-plant="2"]');
  await finish('30–52');
  await click('[data-order=tower]');
  await delay('tower', 40);
  await finish('54–66');
  await click('[data-plant="0"]');
  await finish('24–42');
  assert.equal(await page.locator('[data-order=tower]').count(), 0);
  await page.selectOption('#build', 'it');
  assert.equal(await page.locator('#trade').isVisible(), false);
  await delay('logic', 5);
  await delay('hbm', 10);
  await delay('pack', 3);
  await finish('25–29');
  await click('#constraint [data-id=hbm3e-12hi-stack]');
  assert.equal(await page.locator('#component').inputValue(), 'hbm3e-12hi-stack');
  await click('#detail [data-go=schedule]');
  await finish('25–29');
  await click('#views [data-key=market]');
  await click('#markets [data-key=weeks]');
  await click('#marketList [data-go=schedule]');
  await finish('25–29');
  await click('#views [data-key=market]');
  await click('#marketList [data-id="4"]');
  await click('#marketDetail [data-go=schedule]');
  assert.equal(await read('#purchase'), 'Generator');
  await click('[data-order=rack]');
  assert.equal(await page.locator('[data-delay=hbm]').inputValue(), '10');
  await click('#clearPlan');
  await finish('85–110');
  await click('#views [data-key=cost]');
  await click('#costLinks [data-go=schedule]');
  assert.match(await read('#purchase'), /GPU rack/);
  await click('#constraint [data-go=bom]');
  await click('#line [data-go=schedule]');
  assert.match(await read('#purchase'), /GPU rack/);
  for (const row of await page.locator('#lanes button').all()) {
    await row.click();
    assert.match(await read('#constraint .sources a >> nth=0'), /2026/);
    assert.match(await page.locator('#constraint .sources a').first().getAttribute('href'), /^https:\/\//);
  }
}

async function regression(page) {
  const errors = [];
  page.on('pageerror', e => {
    errors.push(e.message);
    console.error(e);
  });
  page.setDefaultTimeout(8000);
  const click = selector => page.locator(selector).click();
  const tab = name => click('[data-key="' + name + '"]');
  const read = selector => page.locator(selector).innerText();
  await page.goto(entry);
  await page.waitForSelector('#costbars button');
  assert.equal(await read('#total'), '$279.16M – $423.71M');
  const designs = await page.locator('#design option').evaluateAll(options => options.map(o => o.value));
  assert.equal(designs.length, 6);
  for (const twin of designs) {
    const base = twin === 'gb300-nvl72-hall';
    if (!base) await page.goto(entry + '?twin=' + twin);
    const bom = base ? require('../data/bom.json') : require('../data/bom-' + twin + '.json');
    const { buckets, rack_breakdown } = bom.cost_rollup;
    assert.equal(await page.locator('#design').inputValue(), twin);
    assert.equal(await page.locator('#proxy').isVisible(), buckets[0].label.includes('proxy'));
    assert.equal(await page.locator('#btable button').count(), bom.items.length);
    for (const [mode, rows] of [
      ['hall', buckets],
      ['rack', rack_breakdown],
      ...(base ? [['noLand', buckets.slice(0, -1)]] : []),
    ]) {
      await tab(mode);
      const totals = ['low_usd', 'high_usd'].map(k => rows.reduce((sum, r) => sum + r[k], 0));
      assert.equal(await read('#total'), totals.map(usd).join(' – '));
      if (mode === 'rack') {
        assert.deepEqual(totals, [3990000, 5030000]);
        assert.match(await read('#costbars button:last-child'), /613.22k[\s\S]*560.11k/);
      }
      const results = await page.evaluate(() => {
        const slider = document.getElementById('shock');
        return [...document.querySelectorAll('#costbars button')].map(b => {
          b.click();
          return [-30, 0, 10, 30].map(pct => {
            slider.value = pct;
            slider.dispatchEvent(new Event('input'));
            return document.getElementById('impact').textContent;
          });
        });
      });
      assert.deepEqual(
        results,
        rows.map(r =>
          [-30, 0, 10, 30].map(pct =>
            [totals[0] + (pct / 100) * r.low_usd, totals[1] + (pct / 100) * r.high_usd].map(usd).join(' – ')
          )
        )
      );
    }
  }

  await page.goto(entry);
  await page.locator('#shock').press('ArrowRight');
  assert.equal(await read('#delta'), '+1%');
  await click('#reset');
  assert.equal(await read('#impact'), await read('#total'));
  await page.check('#rank');
  assert.deepEqual(await page.locator('#costbars button').evaluateAll(bs => bs.map(b => b.dataset.index)), [
    '0',
    '5',
    '4',
    '3',
    '1',
    '2',
  ]);
  await click('#costbars [data-index="5"]');
  await page.locator('#shock').press('End');
  assert.equal(await read('#impact'), '$279.4M – $433.31M');
  await tab('rack');
  assert.match(await read('#costbars .negative'), /−\$53\.11k/);
  await page.uncheck('#rank');
  await tab('hall');
  await tab('market');
  assert.match(await read('#marketList'), /278 wk/);
  await click('#marketList [data-id="4"]');
  assert.match(await read('#marketDetail'), /62 – 82 weeks/);
  await tab('archive');
  assert.equal(await page.locator('#marketList button').count(), 12);
  for (const b of await page.locator('#marketList button').all()) {
    await b.click();
    assert.ok(await page.locator('#marketDetail details a').count());
  }
  await tab('signals');
  assert.doesNotMatch(await read('#marketList'), / wk/);
  await click('#marketList [data-id="1"]');
  await click('#marketDetail [data-go=chain]');
  assert.match(await read('#detail'), /HBM sales by supplier/);
  assert.equal(await page.locator('#component').inputValue(), 'hbm3e-12hi-stack');
  const edges = await page.evaluate(() => {
    const select = document.getElementById('component');
    return [...select.options].flatMap(option => {
      select.value = option.value;
      select.dispatchEvent(new Event('change'));
      return [...document.querySelectorAll('.flow > div:last-child button')].map(
        b => option.value + '>' + b.dataset.id
      );
    });
  });
  const raw = new Set(original.edges.map(e => e.from + '>' + e.to));
  assert.equal(edges.length, 281);
  assert.ok(edges.every(e => raw.has(e)));
  for (const edge of [
    'b300-die-tsmc-n4p>cowos-l-packaging',
    'cowos-l-packaging>gpu-test-osat',
    'gb300-nvl72-rack-complete>data-hall',
    'ndpr-oxide-metal>ndfeb-magnets',
  ])
    assert.ok(edges.includes(edge));
  // The HBM sales split is the only Korean geography row in this data snapshot.
  assert.equal(await page.locator('#place [value="South Korea"]').count(), 0);
  await page.selectOption('#place', 'Chile');
  assert.equal(await page.locator('#component [value=hbm3e-12hi-stack]').count(), 0);
  await click('#paths [data-id="ndfeb-magnets"]');
  assert.match(await read('#geoChart'), /94%/);
  await page.selectOption('#policy', 'risk');
  assert.equal(
    await page.locator('#component option').count(),
    require('../data/supply_chain.json').nodes.filter(n => n.chokepoint).length
  );
  await tab('vendors');
  await page.fill('#cq', 'TSMC');
  await click('#ctable [data-id=tsmc]');
  assert.match(await read('#company'), /Taiwan/i);
  await page.selectOption('#role', 'materials');
  await page.fill('#cq', '');
  assert.match(await read('#company'), /materials/i);
  await tab('bom');
  await page.check('#bpriced');
  assert.equal(await page.locator('#btable button').count(), 47);
  for (const [id, expected] of [
    ['design-engineering', '3% – 7% of construction'],
    ['site-main-transformer', 'per MVA'],
    ['bess-site', 'per kWh'],
    ['land-acquisition', 'per acre'],
    ['onsite-gas-turbine', 'per MW generation'],
    ['elec-benchmark-rollup', 'per MW IT'],
    ['diesel-gensets-2p5mw', '$540 – $580 per kW'],
  ]) {
    await page.fill('#bq', id);
    assert.ok((await read('#line')).includes(expected), id);
  }
  await click('#line [data-model]');
  await page.getByText(/^6 matching parts/).waitFor({ timeout: 22000 });
  await page.keyboard.press('Escape');
  assert.equal(await page.locator('#model').isVisible(), false);
  await procurement(page);
  await page.goto(entry);
  for (const width of [320, 375, 768, 1024, 1440]) {
    await page.setViewportSize({ width, height: 840 });
    for (const view of ['cost', 'market', 'schedule', 'chain', 'vendors', 'bom']) {
      await tab(view);
      if (view === 'schedule') {
        await click('[data-plant="2"]');
        await click('[data-order=rack]');
        await page.locator('[data-delay=hbm]').press('End');
        await page.locator('[data-delay=pack]').press('End');
        assert.equal(await read('#finish strong'), '220–224 wk');
        assert.ok(await page.locator('#schedule button').evaluateAll(buttons =>
          buttons.every(b => b.scrollWidth <= b.clientWidth + 1)), 'Schedule controls at ' + width);
      }
      assert.ok(
        await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth),
        view + ' at ' + width
      );
      if (view === 'cost') {
        for (const mode of ['rack', 'hall']) {
          await tab(mode);
          for (const rank of [true, false]) {
            await page.locator('#rank').setChecked(rank);
            assert.ok(
              await page
                .locator('#costbars strong')
                .evaluateAll(fields => fields.every(f => f.scrollWidth <= f.clientWidth + 1)),
              mode + ' at ' + width
            );
          }
        }
      }
    }
  }
  await page.goto(entry + '?twin=missing');
  assert.match(await read('#error'), /load RD110/);
  // Replay the root-level publication path without generating a build or contacting a host.
  const assets = new Map([
    ['/supply-chain.html', 'viz/supply-chain.html'],
    ['/data/bom.js', 'data/bom.js'],
    ['/data/supply_chain.js', 'data/supply_chain.js'],
    ['/data/sc_policy.js', 'data/sc_policy.js'],
    ['/data/bom-vertiv-027.js', 'data/bom-vertiv-027.js'],
  ]);
  await page.route('https://supply.invalid/**', route => {
    const file = assets.get(new URL(route.request().url()).pathname);
    return file ? route.fulfill({ path: path.resolve(__dirname, '..', file) }) : route.abort();
  });
  await page.goto('https://supply.invalid/supply-chain.html#market');
  assert.equal(await page.locator('#market').isVisible(), true);
  await Promise.all([
    page.waitForURL('**/supply-chain.html?twin=vertiv-027#market'),
    page.selectOption('#design', 'vertiv-027'),
  ]);
  await page.waitForSelector('#marketList button');
  assert.match(await read('#basis'), /2.512 MW IT/);
  await tab('schedule');
  await page.selectOption('#build', 'feed');
  assert.equal(await read('#finish strong'), '62–82 wk');
  assert.equal(await page.locator('#three').getAttribute('src'), null);
  assert.deepEqual(errors, []);
}

(async () => {
  const browser = await chromium.launch({
    ...(process.env.CHROME_PATH ? { executablePath: process.env.CHROME_PATH } : { channel: 'chrome' }),
    args: [
      '--use-gl=angle',
      '--use-angle=swiftshader-webgl',
      '--enable-unsafe-swiftshader',
      '--enable-webgl',
      ...(process.env.SC_SINGLE_PROCESS === '1' ? ['--single-process', '--in-process-gpu'] : []),
    ],
  });
  try {
    await regression(await browser.newPage());
    console.log(
      'Supply chain passed · six designs, costs, evidence, procurement, dependency paths, BOM, viewer and responsive layout'
    );
  } finally {
    await browser.close();
  }
})().catch(e => {
  console.error(e);
  process.exitCode = 1;
});
