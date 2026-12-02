#!/usr/bin/env node
// Headless verification for the RealCASSI page using the Chrome DevTools Protocol.
// No npm packages needed: Node 22+ ships a global WebSocket and we launch Chrome
// ourselves.
//
//   node scripts/check_page.mjs                 # file:// on desktop + mobile
//   URL=https://superiorleo.github.io/RealCASSI/ node scripts/check_page.mjs
//   SHOT_SELECTOR=.table-scroll node scripts/check_page.mjs
//
// A page load is retried once when the network drops a request mid-flight (the
// deployed page sits behind a route that occasionally resets connections); a second
// failure is reported as a real error. Exits non-zero when a slider fails to
// initialise, an asset 404s or never loads, a console error appears, or the mobile
// layout overflows horizontally.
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
const EXPECTED_SLIDERS = 15;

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

const PROBE = `(() => {
  const containers = [...document.querySelectorAll('.twentytwenty-container')];
  return {
    sliders: containers.length,
    inited: containers.filter(c => c.querySelector('.twentytwenty-overlay')).length,
    brokenImages: [...document.images].filter(i => !i.complete || i.naturalWidth === 0)
      .map(i => i.getAttribute('src')),
    overflow: document.documentElement.scrollWidth - window.innerWidth,
    height: document.documentElement.scrollHeight,
    title: document.title,
  };
})()`;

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

  const waitForLoad = () => new Promise(ok => {
    const t = setInterval(() => {
      if (cdp.events.some(e => e.method === 'Page.loadEventFired')) { clearInterval(t); ok(); }
    }, 100);
  });

  const probe = async () => {
    const value = (await send('Runtime.evaluate', { expression: PROBE, returnByValue: true })).result.value;
    const netFails = cdp.events
      .filter(e => e.method === 'Network.loadingFailed' && !e.params.canceled)
      .map(e => {
        const req = cdp.events.filter(x => x.method === 'Network.requestWillBeSent' &&
          x.params.requestId === e.params.requestId).pop();
        return `${req ? req.params.request.url : e.params.requestId} :: ${e.params.errorText}`;
      });
    const errs = cdp.events
      .filter(e => e.method === 'Runtime.exceptionThrown')
      .map(e => e.params.exceptionDetails.text);
    return { ...value, netFails, errs };
  };

  const load = async () => {
    cdp.events.length = 0;
    await send('Page.navigate', { url: URL });
    await waitForLoad();
    await sleep(1800);
    return probe();
  };

  const broken = r =>
    r.sliders !== EXPECTED_SLIDERS || r.inited !== r.sliders ||
    r.brokenImages.length > 0 || r.netFails.length > 0 || r.errs.length > 0;

  await send('Emulation.setDeviceMetricsOverride', {
    width: 1440, height: 900, deviceScaleFactor: 1, mobile: false,
  });

  let desktop = await load();
  if (broken(desktop)) {
    console.log('retrying once after a failed load (transient network drop?)');
    desktop = await load();
  }
  console.log('desktop:', JSON.stringify(desktop));

  let failures = 0;
  const bad = msg => { failures++; console.error(`FAIL: ${msg}`); };
  if (desktop.sliders !== EXPECTED_SLIDERS) bad(`expected ${EXPECTED_SLIDERS} sliders, found ${desktop.sliders}`);
  if (desktop.inited !== desktop.sliders) bad(`${desktop.sliders - desktop.inited} slider(s) not initialised`);
  if (desktop.brokenImages.length) bad(`broken images: ${desktop.brokenImages.join(', ')}`);
  if (desktop.netFails.length) bad(`failed requests: ${desktop.netFails.join(', ')}`);
  if (desktop.errs.length) bad(`page errors: ${desktop.errs.join('; ')}`);
  if (desktop.overflow > 1) bad(`desktop overflow ${desktop.overflow}px`);

  const shot = await send('Page.captureScreenshot', { captureBeyondViewport: true, format: 'png' });
  writeFileSync(join(SHOTS, 'desktop.png'), Buffer.from(shot.data, 'base64'));

  // Mobile: real viewport emulation, then check horizontal overflow.
  await send('Emulation.setDeviceMetricsOverride', {
    width: 390, height: 844, deviceScaleFactor: 2, mobile: true,
  });
  await sleep(1200);
  const mobile = await probe();
  console.log('mobile:', JSON.stringify(mobile));
  if (mobile.overflow > 1) bad(`mobile overflow ${mobile.overflow}px at 390px`);

  const mshot = await send('Page.captureScreenshot', { captureBeyondViewport: true, format: 'png' });
  writeFileSync(join(SHOTS, 'mobile.png'), Buffer.from(mshot.data, 'base64'));

  // Navigation and the wavelength viewer are JS-driven; exercise both.
  const ui = (await send('Runtime.evaluate', {
    expression: `(async () => {
      const nav = document.querySelectorAll('.sitenav a[href^="#"]').length;
      const tabs = document.querySelectorAll('.wl-tab');
      const strip = document.getElementById('wl-strip');
      const img = document.getElementById('wl-image');
      if (!tabs.length || !strip || !img) return { nav, ok: false };
      tabs[1].click();
      await new Promise(r => setTimeout(r, 60));
      const scene3 = [...strip.querySelectorAll('button')].find(b => b.textContent.trim() === 'Scene 3');
      if (scene3) scene3.click();
      await new Promise(r => setTimeout(r, 80));
      return { nav, ok: true, src: img.getAttribute('src'),
               caption: (document.getElementById('wl-caption') || {}).textContent || '',
               buttons: strip.querySelectorAll('button').length };
    })()`,
    awaitPromise: true,
    returnByValue: true,
  })).result.value;
  console.log('ui:', JSON.stringify(ui));
  if (!ui.nav || ui.nav < 6) bad(`navigation has ${ui.nav || 0} links, expected >= 6`);
  if (!ui.ok) bad('wavelength viewer elements missing');
  else {
    if (!/wl_real_3\.webp$/.test(ui.src || '')) bad(`wavelength viewer did not switch to real scene 3 (src=${ui.src})`);
    if (ui.buttons !== 4) bad(`wavelength viewer shows ${ui.buttons} scene buttons, expected 4`);
    if (!/real-world scene 3/.test(ui.caption)) bad(`wavelength caption not updated: ${ui.caption.trim()}`);
  }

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

  // Optional: report the geometry of matching elements (spacing QA).
  if (process.env.MEASURE_SELECTOR) {
    await send('Emulation.setDeviceMetricsOverride', {
      width: 1440, height: 900, deviceScaleFactor: 1, mobile: false,
    });
    await sleep(400);
    const sel = JSON.stringify(process.env.MEASURE_SELECTOR);
    const boxes = (await send('Runtime.evaluate', {
      expression: `[...document.querySelectorAll(${sel})].map(el => {
        const r = el.getBoundingClientRect();
        return { tag: el.tagName.toLowerCase(), cls: el.className.split(' ').slice(0, 2).join('.'),
                 top: Math.round(r.top + window.scrollY), height: Math.round(r.height),
                 bottom: Math.round(r.bottom + window.scrollY), width: Math.round(r.width),
                 left: Math.round(r.left) };
      })`,
      returnByValue: true,
    })).result.value;
    boxes.forEach(b => console.log(`  ${b.tag}.${b.cls}  top=${b.top} bottom=${b.bottom} h=${b.height} w=${b.width} left=${b.left}`));
    for (let i = 1; i < boxes.length; i++) {
      console.log(`  gap ${boxes[i - 1].tag}.${boxes[i - 1].cls} -> ${boxes[i].tag}.${boxes[i].cls}: ${boxes[i].top - boxes[i - 1].bottom}px`);
    }
  }

  await cdp.send('Target.closeTarget', { targetId });
  ws.close();
  chrome.kill();
  console.log(failures ? `\n${failures} check(s) failed` : '\nall checks passed');
  console.log(`screenshots: ${SHOTS}`);
  process.exit(failures ? 1 : 0);
}

main().catch(e => { console.error('CHECK ERROR:', e.message); process.exit(1); });
