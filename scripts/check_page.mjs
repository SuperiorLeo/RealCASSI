#!/usr/bin/env node
// Headless verification for the RealCASSI page using the Chrome DevTools Protocol.
// No npm packages needed: Node 22+ ships a global WebSocket and we launch Chrome
// ourselves.
//
//   node scripts/check_page.mjs                 # file:// on desktop + mobile
//   URL=http://127.0.0.1:8000/ node scripts/check_page.mjs
//
// Exits non-zero when a slider fails to initialise, a local asset 404s, the page
// logs an error, or the mobile layout overflows horizontally.
import { spawn } from 'node:child_process';
import { mkdirSync, writeFileSync, mkdtempSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, resolve } from 'node:path';
import { pathToFileURL } from 'node:url';

const CHROME = process.env.CHROME ||
  'C:/Program Files/Google/Chrome/Application/chrome.exe';
const PORT = 9333;
const ROOT = resolve(import.meta.dirname, '..');
const URL = process.env.URL || pathToFileURL(join(ROOT, 'index.html')).href;
const SHOTS = join(ROOT, '.cache', 'shots');

const sleep = ms => new Promise(r => setTimeout(r, ms));

class CDP {
  constructor(ws) {
    this.ws = ws;
    this.id = 0;
    this.pending = new Map();
    this.events = [];
    ws.addEventListener('message', ev => {
      const msg = JSON.parse(ev.data);
      if (msg.id && this.pending.has(msg.id)) {
        const { resolve: ok, reject } = this.pending.get(msg.id);
        this.pending.delete(msg.id);
        msg.error ? reject(new Error(msg.error.message)) : ok(msg.result);
      } else if (msg.method) {
        this.events.push(msg);
      }
    });
  }

  send(method, params = {}, sessionId) {
    const id = ++this.id;
    const payload = { id, method, params };
    if (sessionId) payload.sessionId = sessionId;
    return new Promise((ok, reject) => {
      this.pending.set(id, { resolve: ok, reject });
      this.ws.send(JSON.stringify(payload));
    });
  }
}

async function main() {
  mkdirSync(SHOTS, { recursive: true });
  const profile = mkdtempSync(join(tmpdir(), 'realcassi-chrome-'));
  const chrome = spawn(CHROME, [
    '--headless=new', `--remote-debugging-port=${PORT}`, `--user-data-dir=${profile}`,
    '--disable-gpu', '--hide-scrollbars', '--no-first-run', '--no-default-browser-check',
    '--allow-file-access-from-files', 'about:blank',
  ], { stdio: 'ignore' });

  let version;
  for (let i = 0; i < 60 && !version; i++) {
    try {
      version = await (await fetch(`http://127.0.0.1:${PORT}/json/version`)).json();
    } catch { await sleep(250); }
  }
  if (!version) throw new Error('Chrome did not expose the debugging port');

  const ws = new WebSocket(version.webSocketDebuggerUrl);
  await new Promise((ok, bad) => { ws.onopen = ok; ws.onerror = bad; });
  const cdp = new CDP(ws);

  const { targetId } = await cdp.send('Target.createTarget', { url: 'about:blank' });
  const { sessionId } = await cdp.send('Target.attachToTarget', { targetId, flatten: true });
  const send = (m, p) => cdp.send(m, p, sessionId);

  await send('Page.enable');
  await send('Runtime.enable');
  await send('Network.enable');

  let failures = 0;
  const bad = msg => { failures++; console.error(`FAIL: ${msg}`); };

  const loaded = new Promise(ok => {
    const t = setInterval(() => {
      if (cdp.events.some(e => e.method === 'Page.loadEventFired')) { clearInterval(t); ok(); }
    }, 100);
  });

  await send('Emulation.setDeviceMetricsOverride', {
    width: 1440, height: 900, deviceScaleFactor: 1, mobile: false,
  });
  await send('Page.navigate', { url: URL });
  await loaded;
  await sleep(1800);

  const probe = `(() => {
    const containers = [...document.querySelectorAll('.twentytwenty-container')];
    const inited = containers.filter(c => c.querySelector('.twentytwenty-overlay')).length;
    const broken = [...document.images].filter(i => !i.complete || i.naturalWidth === 0)
      .map(i => i.getAttribute('src'));
    return {
      sliders: containers.length,
      inited,
      brokenImages: broken,
      overflow: document.documentElement.scrollWidth - window.innerWidth,
      height: document.documentElement.scrollHeight,
      title: document.title,
    };
  })()`;

  const desktop = (await send('Runtime.evaluate', { expression: probe, returnByValue: true })).result.value;
  console.log('desktop:', JSON.stringify(desktop));
  if (desktop.sliders !== 15) bad(`expected 15 sliders, found ${desktop.sliders}`);
  if (desktop.inited !== desktop.sliders) bad(`${desktop.sliders - desktop.inited} slider(s) not initialised`);
  if (desktop.brokenImages.length) bad(`broken images: ${desktop.brokenImages.join(', ')}`);
  if (desktop.overflow > 1) bad(`desktop overflow ${desktop.overflow}px`);

  const shot = await send('Page.captureScreenshot', { captureBeyondViewport: true, format: 'png' });
  writeFileSync(join(SHOTS, 'desktop.png'), Buffer.from(shot.data, 'base64'));

  // Mobile: real viewport emulation, then check horizontal overflow.
  await send('Emulation.setDeviceMetricsOverride', {
    width: 390, height: 844, deviceScaleFactor: 2, mobile: true,
  });
  await sleep(1200);
  const mobile = (await send('Runtime.evaluate', { expression: probe, returnByValue: true })).result.value;
  console.log('mobile:', JSON.stringify(mobile));
  if (mobile.overflow > 1) bad(`mobile overflow ${mobile.overflow}px at 390px`);

  const mshot = await send('Page.captureScreenshot', { captureBeyondViewport: true, format: 'png' });
  writeFileSync(join(SHOTS, 'mobile.png'), Buffer.from(mshot.data, 'base64'));

  // Optional: crop one element (CSS selector from SHOT_SELECTOR) in the current viewport.
  if (process.env.SHOT_SELECTOR) {
    const sel = JSON.stringify(process.env.SHOT_SELECTOR);
    const rect = (await send('Runtime.evaluate', {
      expression: `(() => { const el = document.querySelector(${sel}); if (!el) return null;
        const r = el.getBoundingClientRect();
        return { x: r.x + window.scrollX, y: r.y + window.scrollY, w: r.width, h: r.height }; })()`,
      returnByValue: true,
    })).result.value;
    if (rect && rect.w > 0) {
      const eshot = await send('Page.captureScreenshot', {
        captureBeyondViewport: true, format: 'png',
        clip: { x: rect.x, y: rect.y, width: rect.w, height: rect.h, scale: 1 },
      });
      writeFileSync(join(SHOTS, 'element.png'), Buffer.from(eshot.data, 'base64'));
      console.log(`element ${process.env.SHOT_SELECTOR}: ${Math.round(rect.w)}x${Math.round(rect.h)} -> .cache/shots/element.png`);
    } else {
      console.log(`element ${process.env.SHOT_SELECTOR}: not found or zero size`);
    }
  }

  const netFails = cdp.events
    .filter(e => e.method === 'Network.loadingFailed' && !e.params.canceled)
    .map(e => e.params.errorText);
  if (netFails.length) bad(`failed requests: ${netFails.join(', ')}`);

  const errs = cdp.events
    .filter(e => e.method === 'Runtime.exceptionThrown')
    .map(e => e.params.exceptionDetails.text);
  if (errs.length) bad(`page errors: ${errs.join('; ')}`);

  await cdp.send('Target.closeTarget', { targetId });
  ws.close();
  chrome.kill();
  console.log(failures ? `\n${failures} check(s) failed` : '\nall checks passed');
  console.log(`screenshots: ${SHOTS}`);
  process.exit(failures ? 1 : 0);
}

main().catch(e => { console.error('CHECK ERROR:', e.message); process.exit(1); });
