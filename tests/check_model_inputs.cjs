// Offline viewer regression. Read existing public scene files only.
const assert = require('node:assert/strict');
const path = require('node:path');
const fs = require('node:fs');
const {chromium} = require('playwright');
const root = path.resolve(__dirname,'..');
const origin = 'https://twins.test';

function readAssignment(file) {
  const js = fs.readFileSync(path.join(root,file),'utf8');
  return JSON.parse(js.slice(js.indexOf('=')+1).trim().replace(/;$/,''));
}

// Saline consent judgment §3(t), indexed PDF p.12, and OSM attribution guidance:
// https://salinetownship.org/uploads/notices/SalineDataCenterConsentJudgmentFinalExecutionCopy492124804975v1.pdf#page=12
// https://osmfoundation.org/wiki/Licence/Attribution_Guidelines
// Use the page's input renderer in isolation after checking the reference design.
// Compare strings, units, zero and missing counts without scraping a second site.
async function checkRows(page) {
  const scenes = readAssignment('twins/index.js').map(({id}) =>
    ({id,meta:{config:readAssignment('twins/'+id+'/out/scene.js').meta.config || []}}));
  const totals = await page.evaluate(scenes => {
    const inputs = scenes.flatMap(s => s.meta.config);
    const presented = scenes.flatMap(s => inputPresentation(s,s.id === 'dataone-vineland'));
    const sentinel = {element:'<em>literal</em>',count:0,note:'<img>',basis:'estimated',url:'javascript:void(0)'};
    showModelInputs([...presented,sentinel]);
    const rows = [...document.querySelectorAll('#input-rows > div')];
    const fake = rows.pop();
    if (fake.querySelector('em,img,a') || !fake.textContent.includes('<img>')) throw Error('unsafe input');
    if (rows.length !== inputs.length) throw Error('row count');
    // Check publishers independently of the stored captions. A combined caption
    // must never pass simply because the scene and viewer repeat the same text.
    const publishers = {
      'www.openstreetmap.org':'© OpenStreetMap contributors',
      'www.pecva.org':'Piedmont Environmental Council (PEC) homepage',
      'www.deq.virginia.gov':'Virginia DEQ assessment of registration 74242',
      'deq.virginia.gov':'DEQ 74129 (reported)',
      'www.princewilliamtimes.com':'Prince William Times (reported)',
      'www.trane.com':'Trane RTAF range averages, p. 7',
      'njbiz.com':'NJBIZ · secondary reporting',
      'github.com':'Microsoft footprints',
      'opc.deq.state.ms.us':'MDEQ enSearch',
      'www.desototimes.com':'DeSoto Times (reported)',
      'newsletter.semianalysis.com':'SemiAnalysis',
      'epoch.ai':'Epoch AI',
      'www.texastribune.org':'Texas Tribune',
      'permits.air.idem.in.gov':['IDEM','IDEM (no cooling towers)'],
      'www.in.gov':'IDEM',
      'www.pacodeandbulletin.gov':'PA Bulletin',
      'www.berkspa.gov':'Berks County slides',
      'docs.google.com':['AWS noise study, Figures 1 to 3','AWS noise study, p.3'],
      'hs.getobedio.com':'Planning Commission staff report summary (Obedio)',
      'www.chooseclintoncountyoh.org':'Port Authority deck, slide 11',
      'salinetownship.org':['Consent judgment Exhibit B, sheet C101','Township FAQ 2026-01-28',
        'Saline Township FAQ · January 28, 2026','Consent judgment section 3(t)'],
      'www.enr.com':'ENR',
      'efiling.energy.ca.gov':['Final EIR §3','Final EIR §3.3','Appendix B, PDF pp.26–28',
        'Salter p.12 and Appendix F, PDF p.55','Final EIR §3.3.2','Salter p.13','Final EIR §3.3.1']
    };
    const totals = {rows:rows.length,links:0,details:0,zeros:0,blanks:0,osm:0,paired:0};
    rows.forEach((row,i) => {
      const x = inputs[i], a = row.querySelector('a');
      const osm = x.url === 'https://www.openstreetmap.org/';
      const pec = x.url === 'https://www.pecva.org/';
      const njbiz = x.url?.startsWith('https://njbiz.com/');
      const saline = x.element === 'Diesel emergency generators' && x.count === 14;
      const value = row.querySelector('.input-value span');
      const detail = row.querySelector('.input-detail');
      if (row.querySelector('summary').firstChild.textContent !== (pec ? 'Gas turbines (modeled main power)' : x.element) ||
          row.querySelector('.basis').textContent !== x.basis ||
          (value?.textContent ?? '') !== String(x.count ?? '') ||
          (detail?.textContent ?? '') !== (x.level || '') ||
          (!saline && !njbiz && !row.querySelector('.input-note').textContent.includes(x.note))) throw Error('value drift at '+i);
      if (x.url) {
        const url = new URL(x.url);
        const allowed = publishers[url.hostname];
        const labels = Array.isArray(allowed) ? allowed : [allowed];
        if (!a || a.href !== url.href || !labels.includes(a.textContent) ||
            row.querySelectorAll('a').length !== (osm ? 2 : 1) ||
            a.rel !== 'noopener noreferrer' || a.target !== '_blank') throw Error('link drift at '+i);
        const extra = row.querySelector('.unlinked-source');
        if (x.source.includes('; ')) {
          if (!extra || extra.closest('a') || extra.querySelector('a') ||
              a.textContent + '; ' + extra.textContent.split(' · ')[0] !== x.source) throw Error('split citation at '+i);
          totals.paired++;
        } else if (extra || (!osm && !njbiz && !pec && !saline && a.textContent !== x.source)) {
          throw Error('unexpected source edit at '+i);
        }
        if (osm) {
          const credit = row.querySelectorAll('a')[1];
          if (!credit || credit.href !== 'https://www.openstreetmap.org/copyright' ||
              credit.textContent !== 'ODbL' || credit.rel !== 'noopener noreferrer' ||
              !row.textContent.includes(x.source)) throw Error('OSM attribution at '+i);
          totals.osm++;
        }
        totals.links++;
      } else if (a || !row.textContent.includes('No source link') || row.textContent.includes('research/')) {
        throw Error('unlinked reference at '+i);
      }
      if (detail) totals.details++;
      if (x.count === 0) totals.zeros++;
      if (!value) totals.blanks++;
    });
    return totals;
  },scenes);
  assert.deepEqual(totals,{rows:89,links:60,details:36,zeros:2,blanks:7,osm:21,paired:3});
  console.log('Isolated renderer',totals);
}

// Exercise real Tab navigation and the browser's native scroll, not a synthetic key event.
async function checkKeyboard(page) {
  const left = page.locator('#left');
  const filter = page.locator('#input-filter');
  await filter.selectOption('0');
  await filter.focus();
  const key = k => page.keyboard.press(k);
  await key('Tab');
  assert.equal(await page.evaluate(() => document.activeElement.tagName),'SUMMARY');
  await key('Enter');
  await key('Tab');
  const focused = () => page.evaluate(() => document.activeElement.textContent);
  assert.equal(await focused(),'© OpenStreetMap contributors');
  const start = await left.evaluate(el => {
    const link = document.activeElement.getBoundingClientRect();
    el.scrollTop += link.top - el.getBoundingClientRect().top - el.clientHeight * 0.7;
    return {top:el.scrollTop,room:el.scrollHeight-el.clientHeight-el.scrollTop};
  });
  assert.ok(start.room > 0,'evidence panel must overflow');
  const cam = await page.evaluate(() => __twin.getCam());
  await key('ArrowDown');
  await page.waitForFunction(y => document.querySelector('#left').scrollTop > y,start.top,{timeout:3000});
  assert.equal(await focused(),'© OpenStreetMap contributors');
  await key('Tab');
  assert.equal(await focused(),'ODbL');
  await key('Tab');
  assert.equal(await page.evaluate(() => document.activeElement.tagName),'SUMMARY');
  await key('Shift+Tab');
  assert.equal(await focused(),'ODbL');
  assert.deepEqual(await page.evaluate(() => __twin.getCam()),cam);
}

async function check(browser,id,width,height) {
  const mobile = width < 640;
  const page = await browser.newPage({viewport:{width,height},isMobile:mobile,hasTouch:mobile});
  const errors = [];
  page.on('pageerror',e => errors.push(e.message));
  await page.route('**/*',route => {
    const url = new URL(route.request().url()), file = path.resolve(root,'.'+url.pathname);
    if (url.origin !== origin || !file.startsWith(root+path.sep) ||
        !/\.(html|js|jpg|json)$/.test(file)) return route.abort();
    return route.fulfill({path:file});
  });
  const open = async locator => {
    if (mobile) await locator.tap();
    else { await locator.focus(); await page.keyboard.press('Enter'); }
  };
  try {
    await page.goto(origin+'/viewer/index.html?twin='+id);
    await page.waitForFunction(() => window.__ready);
    const credit = page.locator('#osm-credit');
    if (id !== 'vertiv-027') {
      assert.equal(await credit.innerText(),'© OpenStreetMap contributors · ODbL');
      assert.equal(await credit.getAttribute('href'),'https://www.openstreetmap.org/copyright');
      assert.ok(await credit.evaluate(el => {
        const b = el.getBoundingClientRect();
        return b.left >= 0 && b.right <= innerWidth && b.bottom <= innerHeight &&
          document.elementFromPoint(b.left+8,b.top+8) === el;
      }));
    }
    if (mobile) await page.tap('#mobile-controls');
    const snapshot = () => page.evaluate(() => JSON.stringify([TWIN,THERMAL_MODELS.twins[TWIN.id],
      window.__model,__twin.getCam()]));
    const before = await snapshot();
    if (id === 'vertiv-027') {
      assert.ok(await credit.isHidden());
      assert.ok(await page.locator('#kcfg').isHidden());
      assert.equal(await page.locator('#input-rows > div').count(),0);
      await checkRows(page);
    } else {
      await open(page.locator('#kcfg > summary'));
      const rows = page.locator('#input-rows > div:visible');
      const filter = page.locator('#input-filter');
      const config = await page.evaluate(() => TWIN.meta.config);
      assert.equal(await rows.count(),config.length);
      assert.match(await page.innerText('#kcfg'),/separate field evidence/);
      for (const opt of await filter.locator('option').allTextContents()) {
        const key = opt.split(' (')[0].toLowerCase();
        const expected = config.filter(x => key === 'all inputs' ||
          (key === 'no source link' ? !x.url : x.basis === key));
        await filter.selectOption({label:opt});
        assert.ok(opt.endsWith('('+expected.length+')'));
        assert.deepEqual(await rows.evaluateAll(els => els.map(e => e.querySelector('summary').firstChild.textContent)),
          expected.map(x => id === 'vantage-va2' && x.url === 'https://www.pecva.org/' ?
            'Gas turbines (modeled main power)' : x.element));
      }
      const [option,name,expected] = {
        'aws-new-carlisle-in':['Assumed (1)','Roof exhaust fans',['6706','91 dB(A) Lw each','one fan per 49 m2','IDEM','sound power at the source']],
        'martin-santa-clara-ca':['Known (6)','Transformers',['2','two 100 MVA','2-to-make-1','Final EIR §3.3.1']],
        'related-oracle-saline-mi':['Reported (3)','Diesel emergency generators',['14 diesel generators','1 diesel fire pump','111 dB(A)','2 to 3 MW','Consent judgment §3(t)','daylight hours','at most once per week','Actual operation and testing are unverified']],
        'aws-wilmington-oh':['Known (2)','Local noise limit',['60 day / 55 night','dB(A) at receiving residential land']],
        'xai-southaven-colonial-hills':['Known (4)','Cooling units',['none','119 air-cooled chillers']],
        'vantage-va2':['Known (3)','Gas turbines',['Piedmont Environmental Council (PEC) homepage','Current operation is unverified']],
        'dataone-vineland':['Known (3)','Natural-gas generator sets',['NJBIZ · secondary reporting','September 2026 inventory']],
        'cyrusone-aurora-il':['No source link (3)','Generator wall',['7 m high','No source link']]
      }[id];
      await filter.selectOption({label:option});
      const row = rows.filter({has:page.locator('summary',{hasText:name})}).first();
      await open(row.locator('summary'));
      const text = await row.innerText();
      for (const fact of expected) assert.ok(text.toLowerCase().includes(fact.toLowerCase()),fact);
      if (id === 'related-oracle-saline-mi') {
        assert.doesNotMatch(text + await row.getAttribute('title'),/they run only|weekly daylight tests|off in normal/i);
        assert.match(await row.getAttribute('title'),/Actual operation and testing are unverified/);
        assert.match(await row.locator('a').innerText(),/Township FAQ/);
      }
      if (id === 'vantage-va2' || id === 'dataone-vineland') {
        assert.doesNotMatch(await row.locator('a').innerText(),/DEQ permit|NJDEP|Governor/i);
      }
      assert.ok(await page.locator('#left').evaluate(p => p.scrollWidth <= p.clientWidth));
      if (id === 'aws-new-carlisle-in') {
        await page.waitForFunction(() => {
          const link = document.querySelector('#input-rows details[open] a').getBoundingClientRect();
          const panel = document.querySelector('#left').getBoundingClientRect();
          return link.bottom <= panel.bottom && link.top >= panel.top;
        },null,{timeout:4000});
        await filter.selectOption({label:'Known (2)'});
        const gens = rows.filter({hasText:'SBN100'});
        await open(gens.locator('summary'));
        assert.match(await gens.innerText(),/234[\s\S]*2,750 kW each/);
      }
      await filter.selectOption('0');
      assert.equal(await rows.count(),config.length);
      assert.ok(await row.locator('.input-note').isVisible());
      const pair = {
        'related-oracle-saline-mi':['Power supply','ENR','MPSC release 2025-12-18'],
        'aws-wilmington-oh':['Local noise limit','Port Authority deck, slide 11','AWS noise study p.3'],
        'xai-southaven-colonial-hills':['Cooling units','SemiAnalysis','Mississippi Free Press (reported)']
      }[id];
      if (pair) {
        const [element,label,other] = pair;
        const original = config.find(x => x.element === element);
        const entry = rows.nth(config.indexOf(original));
        if (!await entry.locator('.input-note').isVisible()) await open(entry.locator('summary'));
        assert.equal(await entry.locator('a').innerText(),label);
        assert.equal(await entry.locator('a').getAttribute('href'),new URL(original.url).href);
        assert.equal(await entry.locator('.unlinked-source').innerText(),other+' · not linked in this entry');
        assert.equal(await entry.getAttribute('title'),original.note);
        assert.ok((await entry.innerText()).includes(original.note));
        assert.ok(await page.locator('#left').evaluate(p => p.scrollWidth <= p.clientWidth));
      }
      if (id === 'aws-new-carlisle-in') await checkKeyboard(page);
    }
    assert.ok(await snapshot() === before,'scene, camera or thermal state changed');
    if (id === 'aws-new-carlisle-in') {
      if (mobile) await page.keyboard.press('Escape');
      await page.evaluate(() => document.activeElement.blur());
      const cam = await page.evaluate(() => __twin.getCam());
      await page.keyboard.press('ArrowDown');
      assert.notDeepEqual(await page.evaluate(() => __twin.getCam()),cam,'camera keys outside evidence panel');
    }
    assert.deepEqual(errors,[]);
    console.log(id,width+'×'+height,'passed');
  } finally { await page.close(); }
}

(async () => {
  const browser = await chromium.launch({
    ...(process.env.CHROME_PATH ? {executablePath:process.env.CHROME_PATH} : {channel:'chrome'}),
    args:['--use-angle=swiftshader']
  });
  try {
    await check(browser,'aws-new-carlisle-in',1366,900);
    await check(browser,'aws-new-carlisle-in',320,640);
    await check(browser,'related-oracle-saline-mi',1366,900);
    await check(browser,'related-oracle-saline-mi',390,844);
    for (const id of ['aws-wilmington-oh','xai-southaven-colonial-hills']) {
      await check(browser,id,1366,900);
      await check(browser,id,320,640);
    }
    await check(browser,'vantage-va2',390,844);
    await check(browser,'dataone-vineland',1366,900);
    await check(browser,'martin-santa-clara-ca',390,844);
    await check(browser,'cyrusone-aurora-il',390,844);
    await check(browser,'vertiv-027',1366,900);
  } finally { await browser.close(); }
})().catch(e => { console.error(e); process.exitCode=1; });
