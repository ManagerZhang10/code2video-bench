// Fast feedback for the agent loop: same render contract, n key frames + errors + a determinism check, ~1 s.
// usage: node preview.mjs <dir with index.html> <out dir> [n=6]
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path';
import { chromium } from 'playwright';
const [dir, outDir, n] = [path.resolve(process.argv[2]), path.resolve(process.argv[3]), +(process.argv[4] || 6)];
fs.mkdirSync(outDir, { recursive: true });
const server = http.createServer((req, res) => {
  const p = path.join(dir, decodeURIComponent(req.url.split('?')[0]));
  if (!p.startsWith(dir) || !fs.existsSync(p) || fs.statSync(p).isDirectory()) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { 'Content-Type': p.endsWith('.html') ? 'text/html; charset=utf-8' : 'application/octet-stream' }); fs.createReadStream(p).pipe(res);
});
await new Promise(r => server.listen(0, '127.0.0.1', r));
const rep = { ready: false, errors: [], frames: [] };
const fin = c => { fs.writeFileSync(path.join(outDir, 'preview.json'), JSON.stringify(rep, null, 1)); process.exit(c); };
const browser = await chromium.launch({ channel: process.env.PW_CHANNEL || undefined, args: (process.env.GL_ARGS || '--use-angle=metal --ignore-gpu-blocklist --enable-gpu-rasterization').split(' ') });
const page = await browser.newPage({ viewport: { width: 1080, height: 1440 } });
page.on('pageerror', e => rep.errors.length < 15 && rep.errors.push('pageerror: ' + String(e).slice(0, 300)));
page.on('console', m => m.type() === 'error' && !/favicon/.test(m.text()) && rep.errors.length < 15 && rep.errors.push('console.error: ' + m.text().slice(0, 300)));
try {
  await page.goto(`http://127.0.0.1:${server.address().port}/index.html`, { timeout: 45000 });
  await page.waitForFunction(() => window.READY === true && typeof window.seek === 'function', null, { timeout: 45000 });
  rep.ready = true;
} catch (e) { rep.errors.push('页面没有就绪（45 秒内未设置 window.READY=true 或缺少 window.seek）: ' + String(e).slice(0, 150)); await browser.close(); server.close(); fin(0); }
const dur = Math.min(10, +(await page.evaluate(() => window.DUR)) || 10); rep.dur = dur;
for (let k = 0; k < n; k++) {
  const t = +(dur * (k + 0.5) / n).toFixed(2);
  try { await page.evaluate(async t => { await window.seek(t); }, t); } catch (e) { rep.errors.push(`seek(${t}) 抛错: ` + String(e).slice(0, 200)); }
  const f = path.join(outDir, `f${k}.jpg`);
  await page.screenshot({ path: f, type: 'jpeg', quality: 85 });
  rep.frames.push({ t, file: f });
}
// Same t reached from two different previous seeks must give the same pixels (seek is a pure function of t)
try {
  const t = +(dur * 0.6).toFixed(2);
  await page.evaluate(async t => { await window.seek(0); await window.seek(t); }, t); const a = await page.screenshot({ type: 'png' });
  await page.evaluate(async ([t, t0]) => { await window.seek(t0); await window.seek(t); }, [t, dur * 0.1]); const b = await page.screenshot({ type: 'png' });
  rep.deterministic = Buffer.compare(a, b) === 0;
} catch { }
await browser.close(); server.close(); fin(0);
