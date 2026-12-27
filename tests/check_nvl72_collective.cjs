// Offline Chrome + Playwright regression. No GPUs or benchmark downloads.
// NVIDIA public repositories checked 2026-12-27. GitHub AUP §7, repo licenses
// nccl-tests/LICENSE.txt (BSD-3-Clause) and nccl/src/nccl.h.in (Apache-2.0).
// SHA-256 of the two raw sources at the commits linked by the viewer.
const references = [
  ['nccl-tests/blob/2aba2b06a8a90ef2d2c57daf5672c37889182b9c/doc/PERFORMANCE.md#L33-L99',
   '2242493053a6f9d5db1c6542a8ce7740be919778645125b94eeae440efd31edf'],
  ['nccl/blob/351f33fd087e0c4d0cfb99f1c61dc13da7996c28/src/nccl.h.in#L594-L638',
   '4d844c73806b153deaab89fe8688b6c5f905cbe8fb076fbe5df3c337413a7211']
];
const assert = require('node:assert/strict');
const path = require('node:path');
const {pathToFileURL} = require('node:url');
const {chromium} = require('playwright');
const viewer = pathToFileURL(path.resolve(__dirname, '../viewer/index.html')).href;
const url = viewer + '?twin=vertiv-027';

async function checkBasis(page) {
  const basis = await page.evaluate(() => {
    const t = TWIN, idx = t.types.findIndex(x => x.key === 'compute');
    const trays = t.parts.filter(p => p[0] === idx);
    const first = trays[0], last = trays.at(-1);
    const regrouped = t.parts.map(p => p === first ? [...p.slice(0,9),last[9]] : p);
    const invalid = [null, {...t,id:'other'}, {...t,parts:regrouped}, {...t,counts:{compute:0}},
      {...t,parts:t.parts.filter(p => p !== first)}, {...t,groups:[]},
      {...t,types:t.types.map(x => x.key === 'compute' ? {...x,label:'different tray'} : x)}];
    const bad = [[0,72,1],[19,288,1],[18,0,1],[18,73,1],[1,72,0],[1,72,0.6],[1,72,NaN],[1,72,'1']];
    return [trays.length,new Set(trays.map(p => p[9])).size, t.counts.busbar, t.counts.suprack,
      hasNVL72Groups(t),invalid.every(x => !hasNVL72Groups(x)),bad.every(x => collectiveBudget(...x) === null)];
  });
  assert.deepEqual(basis,[288,16,16,24,true,true,true]);
}

async function sweep(page) {
  const cases = await page.evaluate(() => {
    const get = id => document.getElementById(id);
    const results = [];
    for (const group of get('rank-group').options) for (const size of get('rank-input').options) {
      get('rank-group').value = group.value;
      get('rank-input').value = size.value;
      for (let tick=1; tick<=20; tick++) {
        const time = get('rank-time');
        time.value = String(tick/2);
        time.dispatchEvent(new Event('input'));
        results.push([Number(group.value),Number(size.value),time.valueAsNumber,
          get('rank-trays').querySelectorAll('.active span').length,
          get('rank-shard').textContent,get('rank-scatter').textContent,get('rank-reduce').textContent,
          collectiveBudget(Number(group.value),Number(size.value),time.valueAsNumber)]);
      }
    }
    return results;
  });
  assert.equal(cases.length,360);
  for (const [trays,mib,ms,n,label,scatter,reduce,result] of cases) {
    assert.equal(n,4*trays);
    assert.equal(result.ranks,n);
    const bytes = mib*1024*1024;
    assert.equal(bytes % n,0);
    // Count independent equal chunks. Each chunk needs n-1 contributions,
    // then n-1 copies to rebuild every output. Average across senders.
    const stageBytes = (bytes/n) * (n-1);
    const rate = stageBytes / (ms/1000) / 1e9;
    assert.equal(result.shard*n,mib);
    assert.equal(result.stage*1024*1024,stageBytes);
    assert.ok(Math.abs(result.scatter-rate)<1e-9);
    assert.ok(Math.abs(result.reduce-2*rate)<1e-9);
    assert.equal(label,'Shard · ' + mib/n + ' MiB');
    assert.equal(scatter,rate.toFixed(1) + ' GB/s');
    assert.equal(reduce,(2*rate).toFixed(1) + ' GB/s');
  }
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
    if (!mobile) await checkBasis(page);
    const snapshot = () => page.evaluate(() => JSON.stringify([TWIN,window.__model,
      document.getElementById('pod-heat').innerHTML,document.getElementById('pcase').value]));
    const before = await snapshot();
    if (mobile) await press('#mobile-details');
    await press('#rack-collective > summary');
    const panel = page.locator('#rack-collective');
    assert.equal(await page.innerText('#rank-scatter'),'297.8 GB/s');
    assert.equal(await page.innerText('#rank-reduce'),'595.6 GB/s');
    assert.match(await page.innerText('#rank-gather'),/1\/72 .*284 MiB/);
    await page.selectOption('#rank-group','6');
    assert.equal(await panel.locator('.active span').count(),24);
    await page.selectOption('#rank-input','1152');
    assert.equal(await page.innerText('#rank-shard'),'Shard · 48 MiB');
    await page.locator('#rank-time').press('Home');
    assert.equal(await page.innerText('#rank-budget'),'0.5 ms');
    assert.equal(await page.innerText('#rank-reduce'),'4630.5 GB/s');
    await sweep(page);
    await press('#rack-collective details summary');
    const links = await panel.locator('a').evaluateAll(as => as.map(a => a.href));
    assert.deepEqual(links,references.map(([file]) => 'https://github.com/NVIDIA/' + file));
    assert.ok(await page.locator('#right').evaluate(el => el.scrollWidth <= el.clientWidth));
    assert.equal(await snapshot(),before);
    assert.deepEqual(errors,[]);
    console.log(width + '×' + height + ' passed, 360 scenarios');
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
