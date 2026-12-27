// Optional local browser regression. Requires Playwright and an installed Chrome.
const assert = require('node:assert/strict');
const path = require('node:path');
const {pathToFileURL} = require('node:url');
const {chromium} = require('playwright');

const viewer = pathToFileURL(path.resolve(__dirname, '../viewer/index.html')).href;
const url = twin => viewer + '?test=1&twin=' + twin;

async function check(browser, width, height) {
  const mobile = width < 640;
  const page = await browser.newPage({viewport:{width,height}, isMobile:mobile, hasTouch:mobile});
  const errors = [];
  page.on('pageerror', e => errors.push(e.message));
  await page.route(/^https?:/, route => route.abort());
  page.setDefaultTimeout(10000);
  try {
    await page.goto(url('schneider-rd115-rapidscale'));
    await page.waitForFunction(() => window.__ready);
    const before = await page.evaluate(() => JSON.stringify(window.TWIN.meta.power));
    if (mobile) await page.tap('#mobile-details');
    await page.click('#sharing > summary');
    const panel = page.locator('#sharing');
    const slider = panel.locator('input');
    const margins = panel.locator('strong');
    assert.deepEqual(await margins.allTextContents(),
      ['19.3 kW above rating', '68.5 kW above rating', '224.1 kW below rating']);
    assert.equal(await panel.locator('.spare').first().innerText(), 'Total spare 970 kW');
    assert.equal(await panel.locator('.threshold').first().innerText(), 'Threshold +9.44%');
    await slider.press('Home');
    assert.deepEqual(await margins.allTextContents(),
      ['323.3 kW below rating', '278.7 kW below rating', '544.7 kW below rating']);
    await slider.press('End');
    assert.equal(await panel.locator('.over').count(), 3);
    await panel.locator('select').selectOption('4');
    assert.equal(await panel.locator('.over').count(), 0);
    assert.match(await panel.innerText(), /11,408 kW IT/);
    assert.match(await panel.innerText(), /11,322 kW IT/);
    await panel.locator('details summary').click();
    assert.match(await panel.innerText(), /Reference Design 115, revision 0/);
    assert.equal(await panel.locator('a').count(), 0);
    assert.ok(await page.locator('#right').evaluate(e => e.scrollWidth <= e.clientWidth));
    assert.equal(await page.inputValue('#pcase'), '-1');
    assert.equal(await page.evaluate(() => JSON.stringify(window.TWIN.meta.power)), before);
    await page.goto(url('vertiv-027'));
    await page.waitForFunction(() => window.__ready);
    assert.ok(await panel.evaluate(e => e.hidden));
    assert.deepEqual(errors, []);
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
    await check(browser, 1366, 900);
    await check(browser, 390, 844);
    await check(browser, 320, 640);
  } finally {
    await browser.close();
  }
})().catch(e => { console.error(e); process.exitCode = 1; });
