import { chromium } from '@playwright/test';
const t0 = Date.now();
const log = (...a) => console.log(((Date.now() - t0) / 1000).toFixed(1), ...a);
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
log(b.version());
const p = await (await b.newContext({ viewport: { width: 900, height: 620 }, reducedMotion: 'reduce' })).newPage();
p.setDefaultTimeout(100000);
p.on('pageerror', (e) => log('ERR', e.message));
p.on('crash', () => log('CRASH'));
p.on('console', (m) => /ReadPixels/.test(m.text()) || log(m.text().slice(0, 200)));
p.on('requestfinished', (r) => /walnut/.test(r.url()) && log('got', r.url().split('/').pop()));
await p.addInitScript(() => {
  const P = WebGL2RenderingContext.prototype;
  for (const n of Object.getOwnPropertyNames(P)) {
    const d = Object.getOwnPropertyDescriptor(P, n);
    if (typeof d.value !== 'function') continue;
    P[n] = function (...a) {
      const t = performance.now();
      const r = d.value.apply(this, a);
      const ms = performance.now() - t;
      if (ms > 700) console.log('slow gl', n, Math.round(ms));
      return r;
    };
  }
  const c = window.createImageBitmap;
  window.createImageBitmap = async (...a) => {
    const t = performance.now();
    const r = await c.apply(window, a);
    console.log('bitmap', r.width, Math.round(performance.now() - t));
    return r;
  };
  const raf = window.requestAnimationFrame;
  window.requestAnimationFrame = (f) => raf.call(window, (x) => {
    const t = performance.now();
    f(x);
    if (performance.now() - t > 1500) console.log('slow frame', Math.round(performance.now() - t));
  });
});
await p.route('https://fonts.googleapis.com/**', (r) => r.abort());
await p.goto('http://localhost:4173/');
await p.waitForFunction(() => window.walkthrough, null, { timeout: 200000 });
log('open');
await p.evaluate(() => setInterval(() => console.log('alive', window.walkthrough.state.design, document.getElementById('notice').textContent), 5000));
for (const id of ['walk-button', 'rooms-button', 'room-dining']) { await p.locator('#' + id).click(); log(id); }
await p.waitForTimeout(3000);
for (const id of ['design-button', 'design-walnut-cafe']) { await p.locator('#' + id).click(); log(id); }
const until = Date.now() + 240000;
while (Date.now() < until) {
  const d = await Promise.race([p.evaluate(() => window.walkthrough.state.design), new Promise((r) => setTimeout(() => r('no answer'), 10000))]);
  if (d !== 'show-unit') log('state', d);
  if (d === 'walnut-cafe') break;
  await new Promise((r) => setTimeout(r, 1000));
}
await Promise.race([b.close(), new Promise((r) => setTimeout(r, 5000))]);
process.exit();
