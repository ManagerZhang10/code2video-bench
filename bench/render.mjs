// Unified renderer (adapted from the capture.mjs in SenseNova's code-video skill). Every model's HTML goes through this file.
// Page errors are recorded, not fatal; duration = window.DUR capped at 10 s; READY must appear within 60 s; 30 fps, 1080x1440.
// GL_ARGS picks the WebGL backend. Default: Metal (macOS). On Linux without a GPU use:
//   GL_ARGS='--use-gl=angle --use-angle=swiftshader --enable-unsafe-swiftshader --ignore-gpu-blocklist'
// usage: node render.mjs <dir containing index.html> <out.mp4>
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path'; import { spawn } from 'node:child_process';
import { chromium } from 'playwright';
const [dir, out] = [path.resolve(process.argv[2]), path.resolve(process.argv[3])];
const W = 1080, H = 1440, fps = 30, MAXDUR = 10;
const server = http.createServer((req, res) => {
  const p = path.join(dir, decodeURIComponent(req.url.split('?')[0]));
  if (!p.startsWith(dir) || !fs.existsSync(p) || fs.statSync(p).isDirectory()) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { 'Content-Type': p.endsWith('.html') ? 'text/html; charset=utf-8' : 'application/octet-stream' });
  fs.createReadStream(p).pipe(res);
});
await new Promise(r => server.listen(0, '127.0.0.1', r));
const report = { ok: false, errors: [], frames: 0 };
const done = (code) => { fs.writeFileSync(out.replace(/\.mp4$/, '.render.json'), JSON.stringify(report, null, 1)); process.exit(code); };
const browser = await chromium.launch({ channel: process.env.PW_CHANNEL || undefined, args: (process.env.GL_ARGS||'--use-angle=metal --ignore-gpu-blocklist --enable-gpu-rasterization').split(' ') });
const page = await browser.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 1 });
page.on('pageerror', e => report.errors.length < 20 && report.errors.push('pageerror: ' + String(e).slice(0, 300)));
page.on('console', m => m.type() === 'error' && !/favicon/.test(m.text()) && report.errors.length < 20 && report.errors.push('console: ' + m.text().slice(0, 300)));
try {
  await page.goto(`http://127.0.0.1:${server.address().port}/index.html`, { timeout: 60000 });
  await page.waitForFunction(() => window.READY === true && typeof window.seek === 'function', null, { timeout: 60000 });
} catch (e) { report.stage = 'ready'; report.errors.push('not ready: ' + String(e).slice(0, 200)); await browser.close(); server.close(); done(2); }
const dur = Math.min(MAXDUR, +(await page.evaluate(() => window.DUR)) || MAXDUR);
report.dur = dur; const total = Math.round(dur * fps);
fs.mkdirSync(path.dirname(out), { recursive: true });
const ff = spawn(process.env.FFMPEG || 'ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-framerate', String(fps), '-i', '-',
  '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '20', '-preset', 'veryfast', '-movflags', '+faststart', '-an', out], { stdio: ['pipe', 'inherit', 'inherit'] });
const t0 = Date.now();
for (let i = 0; i < total; i++) {
  try { await page.evaluate(async t => { await window.seek(t); }, i / fps); }
  catch (e) { if (report.errors.length < 20) report.errors.push(`seek(${(i / fps).toFixed(2)}): ` + String(e).slice(0, 200)); }
  const buf = await page.screenshot({ type: 'jpeg', quality: 92 });
  if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
  report.frames = i + 1;
}
ff.stdin.end(); await new Promise(r => ff.on('close', r));
report.ms_per_frame = Math.round((Date.now() - t0) / total); report.ok = true;
await browser.close(); server.close(); done(0);
