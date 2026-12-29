// node dev/shot.mjs çıktı.png "sorgu" [gen] [yük] [sayfa]
const { chromium } = await import('/opt/node-tools/node_modules/playwright/index.mjs').catch(() => import('playwright'));
const jobs = process.argv.slice(2).join('\n').split('\n').map(l => l.split(' ')).filter(a => a.length > 1);
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
await Promise.all(jobs.map(async ([out, qs, w = 1100, h = 700, page = 'dev/viewer.html']) => {
  const p = await b.newPage({ viewport: { width: +w, height: +h } }); p.on('console', m => { if (process.env.V && m.type() === 'info') console.log(out.split('/').pop(), m.text()); if (['error', 'warning'].includes(m.type()) && !/GPU stall|swiftshader/i.test(m.text())) console.log(out.split('/').pop(), m.text().slice(0, 1200)); }); let bad; const fail = new Promise(r => bad = r); p.on('pageerror', e => { console.log('HATA', e.message, e.stack?.split('\n')[1]); bad(); });
  await p.goto('http://127.0.0.1:5199/' + page + '?' + qs); await Promise.race([fail, p.waitForFunction(() => document.title === 'ready', null, { timeout: 45000 })]).catch(() => console.log('zaman aşımı', out));
  await p.screenshot({ path: out });
}));
await b.close();
