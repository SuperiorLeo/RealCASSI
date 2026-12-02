// Headless screenshots + enforced runtime/offline checks for the RealCASSI page.
// Usage: URL=file:///abs/path/index.html CHROME=... NODE_PATH=$(npm root -g) node scripts/screenshot.cjs
// Exits non-zero if sliders fail to initialize, any request fails, any console error
// appears, or the mobile layout overflows horizontally.
const puppeteer = require('puppeteer-core');

(async () => {
  const url = process.env.URL;
  const executablePath = process.env.CHROME;
  let fail = 0;
  const bad = msg => { console.error('FAIL: ' + msg); fail = 1; };

  const browser = await puppeteer.launch({
    executablePath,
    headless: 'new',
    args: ['--allow-file-access-from-files', '--no-sandbox']
  });
  const page = await browser.newPage();
  const failed = [];
  const errs = [];
  page.on('requestfailed', r => failed.push(`${r.url()} :: ${r.failure() && r.failure().errorText}`));
  page.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
  page.on('pageerror', e => errs.push('pageerror: ' + e.message));

  await page.setViewport({ width: 1440, height: 900, deviceScaleFactor: 1 });
  await page.goto(url, { waitUntil: 'networkidle2', timeout: 90000 });
  await new Promise(r => setTimeout(r, 1800));

  await page.screenshot({ path: '.cache/shots/desktop.png', fullPage: true });

  const sliderInfo = await page.$$eval('.twentytwenty-container', els =>
    els.map(e => !!e.querySelector('.twentytwenty-overlay')));
  console.log('slider containers:', sliderInfo.length, 'initialized:', sliderInfo.filter(Boolean).length);
  console.log('failed requests:', failed.length, JSON.stringify(failed));
  console.log('console errors:', errs.length, JSON.stringify(errs));

  if (sliderInfo.length !== 15) bad(`expected 15 slider containers, found ${sliderInfo.length}`);
  if (sliderInfo.filter(Boolean).length !== sliderInfo.length) bad('not all sliders initialized');
  if (failed.length) bad('failed asset requests');
  if (errs.length) bad('console/page errors');

  await page.setViewport({ width: 390, height: 844, deviceScaleFactor: 1 });
  await new Promise(r => setTimeout(r, 400));
  const overflow = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
  console.log('mobile horizontal overflow px:', overflow);
  if (overflow > 1) bad(`horizontal overflow ${overflow}px at 390px width`);
  await page.screenshot({ path: '.cache/shots/mobile.png', fullPage: true });
  console.log('screenshots: .cache/shots/desktop.png .cache/shots/mobile.png');

  await browser.close();
  process.exit(fail);
})().catch(e => { console.error('SCREENSHOT ERROR:', e.message); process.exit(1); });