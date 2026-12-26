// Headless benchmark & smoke test across published twins in twins/catalog.json.
// Zero npm packages: uses Node's built-in WebSocket and fetch over Chrome DevTools Protocol.
//
//   node tools/bench_twins.mjs [--out research/bench-baseline.json] [--port 9378] [--twins id1,id2]
//
import { spawn } from 'node:child_process';
import { mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf(k); return i >= 0 && i + 1 < args.length ? args[i + 1] : d; };

const outPath = resolve(ROOT, opt('--out', 'research/bench-baseline.json'));
const port = Number(opt('--port', 9378));
const twinsFilter = opt('--twins', '')
  .split(',')
  .map(s => s.trim())
  .filter(Boolean);

const CHROME = process.env.CHROME || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const VIEWPORT = { width: 1280, height: 720, deviceScaleFactor: 1 };
const ORBIT_FRAMES = 40;
const IDLE_MS = 300;
const LOAD_TIMEOUT_MS = 30000;

const catalog = JSON.parse(readFileSync(join(ROOT, 'twins', 'catalog.json'), 'utf8'));
let targets = catalog.filter(t => t.published);
if (twinsFilter.length > 0) {
  const want = new Set(twinsFilter);
  targets = targets.filter(t => want.has(t.id));
  const found = new Set(targets.map(t => t.id));
  const missing = twinsFilter.filter(id => !found.has(id));
  if (missing.length) {
    console.error('Unknown or unpublished twin(s):', missing.join(', '));
    process.exit(1);
  }
}

const viewerBase = pathToFileURL(join(ROOT, 'viewer', 'index.html')).href;
const profile = mkdtempSync(join(process.env.TWIN_TMP || tmpdir(), 'twin-bench-'));
const sleep = ms => new Promise(r => setTimeout(r, ms));
const round1 = v => (Number.isFinite(v) ? Math.round(v * 10) / 10 : null);

function percentile(values, p) {
  if (!values.length) return 0;
  const s = values.slice().sort((a, b) => a - b);
  const idx = (p / 100) * (s.length - 1);
  const lo = Math.floor(idx);
  const hi = Math.ceil(idx);
  if (lo === hi) return s[lo];
  return s[lo] + (s[hi] - s[lo]) * (idx - lo);
}

const chrome = spawn(CHROME, [
  '--headless=new',
  `--remote-debugging-port=${port}`,
  `--user-data-dir=${profile}`,
  `--window-size=${VIEWPORT.width},${VIEWPORT.height}`,
  '--hide-scrollbars',
  '--no-first-run',
  '--no-default-browser-check',
  '--allow-file-access-from-files',
  '--autoplay-policy=no-user-gesture-required',
  'about:blank',
], { stdio: 'ignore' });

async function connect() {
  for (let i = 0; i < 60; i++) {
    try {
      const list = await (await fetch(`http://127.0.0.1:${port}/json`)).json();
      const pg = list.find(t => t.type === 'page');
      if (pg) return pg.webSocketDebuggerUrl;
    } catch { /* not ready yet */ }
    await sleep(250);
  }
  throw new Error('Chrome did not start');
}

let ws;
let seq = 0;
const pending = new Map();
let activeConsoleErrors = [];
let activePageErrors = [];

const send = (method, params = {}) => new Promise((res, rej) => {
  const id = ++seq;
  pending.set(id, { res, rej });
  ws.send(JSON.stringify({ id, method, params }));
});

const evaluate = async (expression, awaitPromise = false) => {
  const r = await send('Runtime.evaluate', { expression, awaitPromise, returnByValue: true });
  if (r.exceptionDetails) {
    throw new Error(r.exceptionDetails.exception?.description || r.exceptionDetails.text);
  }
  return r.result.value;
};

function fmtConsoleArg(a) {
  if (a.value !== undefined) return String(a.value);
  if (a.description) return a.description;
  return a.type || '';
}

async function benchTwin(entry) {
  const url = `${viewerBase}?twin=${encodeURIComponent(entry.id)}`;
  activeConsoleErrors = [];
  activePageErrors = [];

  await send('Emulation.setDeviceMetricsOverride', {
    width: VIEWPORT.width,
    height: VIEWPORT.height,
    deviceScaleFactor: VIEWPORT.deviceScaleFactor,
    mobile: false,
  });

  const t0 = performance.now();
  await send('Page.navigate', { url });

  let ready = false;
  const deadline = t0 + LOAD_TIMEOUT_MS;
  while (performance.now() < deadline) {
    ready = await evaluate('!!window.__ready').catch(() => false);
    if (ready) break;
    await sleep(50);
  }
  const loadMs = performance.now() - t0;

  if (!ready) {
    return {
      id: entry.id,
      title: entry.title,
      ok: false,
      error: `Timed out after ${LOAD_TIMEOUT_MS}ms waiting for window.__ready`,
      loadMs: round1(loadMs),
      partCount: 0,
      typeCount: 0,
      medianFrameMs: null,
      p95FrameMs: null,
      maxFrameMs: null,
      meanFrameMs: null,
      idleRafCount300ms: null,
      idleDrawCalls300ms: null,
      consoleErrors: activeConsoleErrors.slice(),
      pageErrors: activePageErrors.slice(),
    };
  }

  // Let initial frames settle before starting the orbit benchmark.
  await evaluate(`new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))`, true);

  const meta = await evaluate(`({
    partCount: window.TWIN?.parts?.length || 0,
    typeCount: window.TWIN?.types?.length || 0,
    title: window.TWIN?.title || ''
  })`);

  // Initiate a real pointer drag via CDP so cv.setPointerCapture succeeds cleanly.
  await send('Input.dispatchMouseEvent', {
    type: 'mousePressed',
    x: 640,
    y: 360,
    button: 'left',
    clickCount: 1,
  });

  // Instrument WebGL drawArraysInstanced inside the page only to confirm frames actually render.
  const orbit = await evaluate(`new Promise((resolve) => {
    const cv = document.getElementById('c');
    const gl = cv.getContext('webgl2');
    const origDraw = gl ? gl.drawArraysInstanced.bind(gl) : null;
    let drawCalls = 0;
    if (gl) {
      gl.drawArraysInstanced = function(...args) {
        drawCalls++;
        return origDraw(...args);
      };
    }

    const total = ${ORBIT_FRAMES};
    const deltas = [];
    let frame = 0;
    let last = 0;
    let x = 640;

    function tick(now) {
      if (frame === 0) {
        last = now;
      } else {
        deltas.push(now - last);
        last = now;
      }
      if (frame >= total) {
        if (gl) gl.drawArraysInstanced = origDraw;
        resolve({ deltas, drawCalls });
        return;
      }
      frame++;
      // Step pointer horizontally to orbit camera and set dirty = true for the next rAF draw.
      x = 640 + Math.sin(frame * 0.25) * 180;
      cv.dispatchEvent(new PointerEvent('pointermove', {
        pointerId: 1,
        clientX: x,
        clientY: 360,
        bubbles: true,
      }));
      requestAnimationFrame(tick);
    }
    requestAnimationFrame(tick);
  })`, true);

  await send('Input.dispatchMouseEvent', {
    type: 'mouseReleased',
    x: 640,
    y: 360,
    button: 'left',
    clickCount: 1,
  });

  // Idle check: wait 300ms with no input and count both rAF ticks and actual WebGL draw calls.
  const idle = await evaluate(`new Promise((resolve) => {
    const cv = document.getElementById('c');
    const gl = cv.getContext('webgl2');
    const origDraw = gl ? gl.drawArraysInstanced.bind(gl) : null;
    let drawCalls = 0;
    let rafCount = 0;
    let stopped = false;
    if (gl) {
      gl.drawArraysInstanced = function(...args) {
        drawCalls++;
        return origDraw(...args);
      };
    }
    function countRaf() {
      if (stopped) return;
      rafCount++;
      requestAnimationFrame(countRaf);
    }
    requestAnimationFrame(countRaf);
    setTimeout(() => {
      stopped = true;
      if (gl) gl.drawArraysInstanced = origDraw;
      resolve({ rafCount, drawCalls });
    }, ${IDLE_MS});
  })`, true);

  const deltas = orbit.deltas || [];
  const meanFrameMs = deltas.length ? deltas.reduce((a, b) => a + b, 0) / deltas.length : 0;

  return {
    id: entry.id,
    title: meta.title || entry.title,
    ok: true,
    loadMs: round1(loadMs),
    partCount: meta.partCount,
    typeCount: meta.typeCount,
    orbitFrames: deltas.length,
    orbitDrawCalls: orbit.drawCalls,
    medianFrameMs: round1(percentile(deltas, 50)),
    p95FrameMs: round1(percentile(deltas, 95)),
    maxFrameMs: round1(Math.max(0, ...deltas)),
    meanFrameMs: round1(meanFrameMs),
    idleRafCount300ms: idle.rafCount,
    idleDrawCalls300ms: idle.drawCalls,
    consoleErrors: activeConsoleErrors.slice(),
    pageErrors: activePageErrors.slice(),
  };
}

function padL(s, n) { s = String(s); return s.length >= n ? s : ' '.repeat(n - s.length) + s; }
function padR(s, n) { s = String(s); return s.length >= n ? s : s + ' '.repeat(n - s.length); }

const results = [];
try {
  ws = new WebSocket(await connect());
  await new Promise((r, j) => { ws.onopen = r; ws.onerror = j; });
  ws.onmessage = e => {
    const m = JSON.parse(e.data);
    if (m.id !== undefined) {
      const p = pending.get(m.id);
      if (p) {
        pending.delete(m.id);
        m.error ? p.rej(new Error(m.error.message)) : p.res(m.result);
      }
      return;
    }
    if (m.method === 'Runtime.consoleAPICalled' && m.params?.type === 'error') {
      activeConsoleErrors.push((m.params.args || []).map(fmtConsoleArg).join(' '));
    } else if (m.method === 'Runtime.exceptionThrown') {
      const ex = m.params?.exceptionDetails;
      activePageErrors.push(ex?.exception?.description || ex?.text || 'Uncaught exception');
    }
  };

  await send('Page.enable');
  await send('Runtime.enable');

  for (const entry of targets) {
    process.stdout.write(`Benchmarking ${entry.id} ... `);
    const row = await benchTwin(entry);
    results.push(row);
    const errN = row.consoleErrors.length + row.pageErrors.length;
    if (row.ok) {
      console.log(`load=${row.loadMs}ms parts=${row.partCount} med=${row.medianFrameMs}ms p95=${row.p95FrameMs}ms max=${row.maxFrameMs}ms draws=${row.orbitDrawCalls} idleDraws=${row.idleDrawCalls300ms} errs=${errN}`);
    } else {
      console.log(`FAILED: ${row.error}`);
    }
  }

  const okRows = results.filter(r => r.ok);
  const loads = okRows.map(r => r.loadMs);
  const meds = okRows.map(r => r.medianFrameMs);
  const p95s = okRows.map(r => r.p95FrameMs);
  const maxs = okRows.map(r => r.maxFrameMs);

  const summary = {
    totalTwins: results.length,
    okTwins: okRows.length,
    failedTwins: results.length - okRows.length,
    totalConsoleErrors: results.reduce((s, r) => s + r.consoleErrors.length, 0),
    totalPageErrors: results.reduce((s, r) => s + r.pageErrors.length, 0),
    medianLoadMs: round1(percentile(loads, 50)),
    p95LoadMs: round1(percentile(loads, 95)),
    maxLoadMs: round1(Math.max(0, ...loads)),
    medianOfMedianFrameMs: round1(percentile(meds, 50)),
    p95OfMedianFrameMs: round1(percentile(meds, 95)),
    medianOfP95FrameMs: round1(percentile(p95s, 50)),
    p95OfP95FrameMs: round1(percentile(p95s, 95)),
    maxFrameMs: round1(Math.max(0, ...maxs)),
  };

  const report = {
    timestamp: new Date().toISOString(),
    viewport: VIEWPORT,
    orbitFrames: ORBIT_FRAMES,
    idleMs: IDLE_MS,
    summary,
    twins: results,
  };

  mkdirSync(dirname(outPath), { recursive: true });
  writeFileSync(outPath, JSON.stringify(report, null, 2) + '\n');

  console.log('\n' + padR('Twin ID', 30) + padL('Parts', 7) + padL('Load(ms)', 10) + padL('Med(ms)', 9) + padL('P95(ms)', 9) + padL('Max(ms)', 9) + padL('Draws', 7) + padL('IdleD', 7) + padL('Errs', 6));
  console.log('-'.repeat(94));
  for (const r of results) {
    const errN = r.consoleErrors.length + r.pageErrors.length;
    console.log(
      padR(r.id, 30) +
      padL(r.partCount, 7) +
      padL(r.loadMs ?? '-', 10) +
      padL(r.medianFrameMs ?? '-', 9) +
      padL(r.p95FrameMs ?? '-', 9) +
      padL(r.maxFrameMs ?? '-', 9) +
      padL(r.orbitDrawCalls ?? '-', 7) +
      padL(r.idleDrawCalls300ms ?? '-', 7) +
      padL(errN, 6)
    );
  }
  console.log('-'.repeat(94));
  console.log(`Summary (${summary.okTwins}/${summary.totalTwins} ok): medianLoad=${summary.medianLoadMs}ms p95Load=${summary.p95LoadMs}ms | medianFrame(med/p95)=${summary.medianOfMedianFrameMs}/${summary.p95OfMedianFrameMs}ms | p95Frame(med/p95)=${summary.medianOfP95FrameMs}/${summary.p95OfP95FrameMs}ms | maxFrame=${summary.maxFrameMs}ms | errors=${summary.totalConsoleErrors} console, ${summary.totalPageErrors} page`);
  console.log(`Wrote ${outPath}`);

  if (summary.failedTwins > 0) process.exitCode = 1;
} catch (e) {
  console.error('benchmark failed:', e.message);
  process.exitCode = 1;
} finally {
  try { ws?.close(); } catch { /* ignore */ }
  chrome.kill();
  await sleep(400);
  try { rmSync(profile, { recursive: true, force: true }); } catch { /* ignore */ }
}
