// Renders stills and a fly-through video of a twin with headless Chrome.
// No npm packages: talks to Chrome over the DevTools Protocol using Node's built-in WebSocket and fetch.
//
//   node tools/render.mjs <twin-id> [--video 24] [--port 9377]
//
// Output goes to renders/<twin-id>/.
import { spawn } from 'node:child_process';
import { mkdirSync, writeFileSync, mkdtempSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const args = process.argv.slice(2);
const twin = args[0];
if (!twin) { console.error('usage: node tools/render.mjs <twin-id> [--video seconds]'); process.exit(1); }
const opt = (k, d) => { const i = args.indexOf(k); return i > 0 ? args[i + 1] : d; };
const videoSec = Number(opt('--video', 0));
const port = Number(opt('--port', 9377));
const page = opt('--page', 'viewer/index.html');
const CHROME = process.env.CHROME || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const out = join(ROOT, 'renders', twin);
mkdirSync(out, { recursive: true });
const profile = mkdtempSync(join(process.env.TWIN_TMP || tmpdir(), 'twin-chrome-'));
const base = pathToFileURL(join(ROOT, page)).href;

const chrome = spawn(CHROME, ['--headless=new', `--remote-debugging-port=${port}`, `--user-data-dir=${profile}`,
  '--window-size=1920,1080', '--hide-scrollbars', '--no-first-run', '--no-default-browser-check',
  '--allow-file-access-from-files', '--autoplay-policy=no-user-gesture-required', 'about:blank'], { stdio: 'ignore' });
const sleep = ms => new Promise(r => setTimeout(r, ms));

async function connect() {
  for (let i = 0; i < 60; i++) {
    try {
      const list = await (await fetch(`http://127.0.0.1:${port}/json`)).json();
      const pg = list.find(t => t.type === 'page');
      if (pg) return pg.webSocketDebuggerUrl;
    } catch { /* not up yet */ }
    await sleep(250);
  }
  throw new Error('Chrome did not start');
}

let ws, seq = 0;
const pending = new Map();
const send = (method, params = {}) => new Promise((res, rej) => { const id = ++seq; pending.set(id, { res, rej }); ws.send(JSON.stringify({ id, method, params })); });
const evaluate = async (expression, awaitPromise = false) => {
  const r = await send('Runtime.evaluate', { expression, awaitPromise, returnByValue: true });
  if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description || r.exceptionDetails.text);
  return r.result.value;
};
async function open(url, w, h, dsf) {
  await send('Emulation.setDeviceMetricsOverride', { width: w, height: h, deviceScaleFactor: dsf, mobile: false });
  await send('Page.navigate', { url });
  for (let i = 0; i < 80; i++) { await sleep(250); if (await evaluate('!!window.__ready').catch(() => false)) return; }
  throw new Error('viewer did not become ready: ' + url);
}
async function shot(name) {
  await sleep(350);
  const r = await send('Page.captureScreenshot', { format: 'png' });
  writeFileSync(join(out, name + '.png'), Buffer.from(r.data, 'base64'));
  console.log('wrote', join('renders', twin, name + '.png'));
}

try {
  ws = new WebSocket(await connect());
  await new Promise((r, j) => { ws.onopen = r; ws.onerror = j; });
  ws.onmessage = e => { const m = JSON.parse(e.data); const p = pending.get(m.id); if (p) { pending.delete(m.id); m.error ? p.rej(new Error(m.error.message)) : p.res(m.result); } };
  await send('Page.enable'); await send('Runtime.enable');

  if (page !== 'viewer/index.html') {           // generic page screenshot (e.g. the supply chain view)
    await send('Emulation.setDeviceMetricsOverride', { width: 1600, height: 1000, deviceScaleFactor: 2, mobile: false });
    await send('Page.navigate', { url: base + (opt('--query', '') ? '?' + opt('--query', '') : '') });
    await sleep(1800);
    const r = await send('Page.captureScreenshot', { format: 'png', captureBeyondViewport: opt('--full', '') === '1' });
    writeFileSync(join(out, opt('--name', 'page') + '.png'), Buffer.from(r.data, 'base64'));
    console.log('wrote', join('renders', twin, opt('--name', 'page') + '.png'));
  } else {
    await open(`${base}?twin=${twin}&ui=0`, 1920, 1080, 2);
    const cams = await evaluate('window.__twin.cams');
    for (const c of cams) { await evaluate(`window.__twin.setCam(${JSON.stringify(c)})`); await shot(c); }
    const sets = JSON.parse(await evaluate('JSON.stringify(window.TWIN.meta.layer_shots || [])'));
    for (const s of sets) { await evaluate(`window.__power && window.__power(${s.power_case ?? -1}); window.__twin.setLayers(${JSON.stringify(s.layers)}); window.__twin.setCam(${JSON.stringify(s.cam)})`); await shot(s.name); }
    await evaluate('window.__power && window.__power(-1)');
    await open(`${base}?twin=${twin}&capture=1`, 1920, 1080, 2);
    await shot('viewer-ui');
    if (videoSec > 0) {
      await open(`${base}?twin=${twin}&ui=0`, 1920, 1080, 1);
      const mime = await evaluate(`['video/mp4;codecs=avc1.640028','video/mp4','video/webm;codecs=vp9','video/webm'].find(m => MediaRecorder.isTypeSupported(m))`);
      const b64 = await evaluate(`window.__twin.record(${videoSec}, ${JSON.stringify(mime)})`, true);
      const file = 'flythrough.' + (mime.startsWith('video/mp4') ? 'mp4' : 'webm');
      writeFileSync(join(out, file), Buffer.from(b64, 'base64'));
      console.log('wrote', join('renders', twin, file), `(${mime})`);
    }
  }
} catch (e) {
  console.error('render failed:', e.message); process.exitCode = 1;
} finally {
  try { ws?.close(); } catch { /* ignore */ }
  chrome.kill();
  await sleep(400);
  try { rmSync(profile, { recursive: true, force: true }); } catch { /* ignore */ }
}
