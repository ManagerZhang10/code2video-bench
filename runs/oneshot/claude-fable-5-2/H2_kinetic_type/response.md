```html
<!DOCTYPE html>
<html lang="zh">
<head>
<meta charset="utf-8">
<title>23 — SIGNAL</title>
<style>
  html, body { margin: 0; padding: 0; background: #000; overflow: hidden; }
  body { width: 1080px; height: 1440px; position: relative; }
  #stage { position: absolute; left: 0; top: 0; width: 1080px; height: 1440px; display: block; }
  #head {
    position: absolute; left: 64px; top: 56px; color: #fff; z-index: 2;
    font-family: "PingFang SC", "Noto Sans CJK SC", "Noto Sans SC", "Microsoft YaHei", "Helvetica Neue", Arial, sans-serif;
  }
  #head .tag { font-size: 26px; letter-spacing: 2px; color: #8a8a8a; }
  #head .title { font-size: 84px; font-weight: 900; line-height: 1.1; margin-top: 14px; letter-spacing: 2px; }
  #head .sub { font-size: 34px; margin-top: 10px; color: #d0d0d0; letter-spacing: 2px; }
  #head .sub b { color: #ff2a2a; font-weight: 700; }
</style>
</head>
<body>
<canvas id="stage" width="1080" height="1440"></canvas>
<div id="head">
  <div class="tag">23 — 测试 · 排版与角色</div>
  <div class="title">SIGNAL</div>
  <div class="sub"><b>故障</b>风片头</div>
</div>
<script>
(function () {
  const W = 1080, H = 1440;
  window.DUR = 8;

  const cv = document.getElementById('stage');
  const ctx = cv.getContext('2d');

  // 三个通道的离屏层
  const layers = ['#ff0000', '#00ff00', '#0000ff'].map(c => {
    const el = document.createElement('canvas');
    el.width = W; el.height = H;
    return { el, c: el.getContext('2d'), color: c };
  });

  // 低分辨率噪点
  const NW = 270, NH = 360;
  const ncv = document.createElement('canvas');
  ncv.width = NW; ncv.height = NH;
  const nctx = ncv.getContext('2d');
  const nimg = nctx.createImageData(NW, NH);

  const BIG_FONT = '900 100px "Arial Black", "Helvetica Neue", Helvetica, Arial, "Liberation Sans", "DejaVu Sans", sans-serif';
  const MONO = '"SF Mono", Menlo, Consolas, "DejaVu Sans Mono", "Liberation Mono", monospace';
  const SUBTXT = 'code is the camera';
  const YS = 1.3;            // 纵向拉伸
  const BASE_Y = 820;        // SIGNAL 基线
  const SUB_Y = 930;
  let bigScale = 1, subX = 0;

  const clamp = (x, a, b) => Math.max(a, Math.min(b, x));
  const smooth = (a, b, x) => { const k = clamp((x - a) / (b - a), 0, 1); return k * k * (3 - 2 * k); };
  const hash = (a, b) => { const s = Math.sin(a * 127.1 + b * 311.7 + 17.13) * 43758.5453; return s - Math.floor(s); };
  function mulberry(seed) {
    let a = seed >>> 0;
    return function () {
      a = (a + 0x6D2B79F5) >>> 0;
      let t = a;
      t = Math.imul(t ^ (t >>> 15), t | 1);
      t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }

  function measure() {
    ctx.font = BIG_FONT;
    const w = ctx.measureText('SIGNAL').width || 400;
    bigScale = 940 / w;
    ctx.font = '500 42px ' + MONO;
    try { ctx.letterSpacing = '6px'; } catch (e) {}
    const sw = ctx.measureText(SUBTXT).width;
    try { ctx.letterSpacing = '0px'; } catch (e) {}
    subX = (W - sw) / 2 + 3;
  }

  function drawLayer(L, t, textAlpha) {
    const c = L.c;
    c.setTransform(1, 0, 0, 1, 0, 0);
    c.clearRect(0, 0, W, H);
    c.fillStyle = L.color;
    c.globalAlpha = textAlpha;
    // SIGNAL
    c.save();
    c.translate(W / 2, BASE_Y);
    c.scale(bigScale, bigScale * YS);
    c.font = BIG_FONT;
    c.textAlign = 'center';
    c.textBaseline = 'alphabetic';
    c.fillText('SIGNAL', 0, 0);
    c.restore();
    // 小字（打字机）
    const n = Math.floor(clamp((t - 3.3) / 1.0, 0, 1) * SUBTXT.length + 1e-6);
    if (t >= 3.3) {
      c.font = '500 42px ' + MONO;
      try { c.letterSpacing = '6px'; } catch (e) {}
      c.textAlign = 'left';
      c.textBaseline = 'alphabetic';
      const s = SUBTXT.slice(0, n);
      c.fillText(s, subX, SUB_Y);
      // 光标
      if (t < 5.3) {
        const blink = n < SUBTXT.length ? 1 : (Math.floor(t * 4) % 2 === 0 ? 1 : 0);
        if (blink) {
          const cw = c.measureText(s).width;
          c.fillRect(subX + cw + 2, SUB_Y - 34, 22, 40);
        }
      }
      try { c.letterSpacing = '0px'; } catch (e) {}
    }
    c.globalAlpha = 1;
  }

  function render(t) {
    t = clamp(t, 0, window.DUR);
    const step = Math.floor(t * 20 + 1e-6);

    // —— 包络 ——
    const endFade = 1 - smooth(6.4, 6.9, t);                 // 结尾全部归零
    let g1 = t < 3.0 ? (1 - smooth(0.8, 3.0, t)) * (0.3 + 0.7 * hash(step, 1)) : 0;
    let g2 = (t >= 5.5 && t < 6.6) ? Math.pow(1 - (t - 5.5) / 1.1, 1.5) * smooth(5.5, 5.6, t) * (0.45 + 0.55 * hash(step, 2)) : 0;
    let g3 = (t >= 4.7 && t < 4.82) ? 0.28 : 0;
    const g = clamp(Math.max(g1, g2, g3), 0, 1);

    let textAlpha = 1;
    if (t < 0.3) textAlpha = 0;
    else if (t < 1.1) textAlpha = hash(step, 3) > 0.35 ? 1 : 0.25;

    const noiseA = clamp(
      0.9 * (1 - smooth(0.25, 1.3, t)) +
      0.07 +
      ((t >= 5.5 && t < 6.6) ? 0.65 * Math.sin(Math.PI * clamp((t - 5.5) / 0.9, 0, 1)) : 0), 0, 1) * endFade;
    const scanA = 0.38 * endFade;
    const chroma = 4 * endFade * smooth(0.3, 1.0, t);

    // —— 文字层 ——
    for (const L of layers) drawLayer(L, t, textAlpha);

    // —— 主画面 ——
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.globalCompositeOperation = 'source-over';
    ctx.globalAlpha = 1;
    ctx.fillStyle = '#000';
    ctx.fillRect(0, 0, W, H);

    // 切片
    const bands = [];
    if (g > 0.001) {
      let y = 0, i = 0;
      while (y < H) {
        const h = Math.round(18 + hash(step, 10 + i) * 130);
        let off = 0;
        if (hash(step, 200 + i) < 0.25 + 0.45 * g) off = (hash(step, 400 + i) - 0.5) * 2 * g * 190;
        bands.push([y, Math.min(h, H - y), Math.round(off)]);
        y += h; i++;
      }
    } else bands.push([0, H, 0]);

    const jumpY = g > 0.4 && hash(step, 5) > 0.6 ? Math.round((hash(step, 6) - 0.5) * 40 * g) : 0;
    const cx = chroma + g * (10 + 46 * hash(step, 7));
    const cy = g * (hash(step, 8) - 0.5) * 16;
    const chOff = [[-cx, cy], [0, 0], [cx, -cy]];

    ctx.globalCompositeOperation = 'lighter';
    for (let k = 0; k < 3; k++) {
      const el = layers[k].el;
      for (const b of bands) {
        ctx.drawImage(el, 0, b[0], W, b[1], Math.round(b[2] + chOff[k][0]), Math.round(b[0] + chOff[k][1] + jumpY), W, b[1]);
      }
    }

    // 色块伪影
    if (g > 0.2) {
      const cols = ['#ffffff', '#00ffff', '#ff00ff', '#ff2a2a'];
      const cnt = Math.floor(g * 9);
      ctx.globalCompositeOperation = 'source-over';
      for (let i = 0; i < cnt; i++) {
        const w = 60 + hash(step, 600 + i) * 460;
        const h = 3 + hash(step, 700 + i) * 22;
        const x = hash(step, 800 + i) * (W + 200) - 100 - w / 2;
        const y = 380 + hash(step, 900 + i) * 760;
        ctx.globalAlpha = 0.35 + 0.5 * hash(step, 1000 + i);
        ctx.fillStyle = cols[Math.floor(hash(step, 1100 + i) * cols.length) % cols.length];
        ctx.fillRect(x, y, w, h);
      }
      ctx.globalAlpha = 1;
    }

    // 噪点
    if (noiseA > 0.002) {
      const rnd = mulberry(Math.floor(t * 30 + 1e-6) * 7919 + 13);
      const d = nimg.data;
      for (let i = 0; i < d.length; i += 4) {
        const v = (rnd() * 255) | 0;
        d[i] = d[i + 1] = d[i + 2] = v; d[i + 3] = 255;
      }
      nctx.putImageData(nimg, 0, 0);
      ctx.imageSmoothingEnabled = false;
      ctx.globalCompositeOperation = noiseA > 0.3 ? 'source-over' : 'lighter';
      ctx.globalAlpha = noiseA;
      ctx.drawImage(ncv, 0, 0, NW, NH, 0, 0, W, H);
      ctx.imageSmoothingEnabled = true;
      ctx.globalAlpha = 1;
      ctx.globalCompositeOperation = 'source-over';
      // 开场/转场时保证顶部版式可读
      const grd = ctx.createLinearGradient(0, 0, 0, 380);
      grd.addColorStop(0, 'rgba(0,0,0,' + (0.9 * Math.min(1, noiseA * 2)) + ')');
      grd.addColorStop(0.75, 'rgba(0,0,0,' + (0.9 * Math.min(1, noiseA * 2)) + ')');
      grd.addColorStop(1, 'rgba(0,0,0,0)');
      ctx.fillStyle = grd;
      ctx.fillRect(0, 0, W, 380);
    }

    // 扫描线
    ctx.globalCompositeOperation = 'source-over';
    if (scanA > 0.002) {
      ctx.fillStyle = 'rgba(0,0,0,' + scanA + ')';
      for (let y = 0; y < H; y += 4) ctx.fillRect(0, y, W, 2);
      const by = ((t * 420) % (H + 300)) - 150;
      const bg = ctx.createLinearGradient(0, by - 90, 0, by + 90);
      const ba = 0.09 * endFade;
      bg.addColorStop(0, 'rgba(255,255,255,0)');
      bg.addColorStop(0.5, 'rgba(255,255,255,' + ba + ')');
      bg.addColorStop(1, 'rgba(255,255,255,0)');
      ctx.fillStyle = bg;
      ctx.fillRect(0, by - 90, W, 180);
    }

    // 底部 HUD
    const status = t < 1.1 ? 'NO SIGNAL' : (t < 3.0 ? 'SYNCING' + '.'.repeat(1 + Math.floor(t * 4) % 3) : (t >= 5.5 && t < 6.6 ? 'RESYNC' : 'LOCKED'));
    const fr = Math.floor(t * 30 + 1e-6);
    const tc = '00:0' + Math.floor(fr / 30) + ':' + String(fr % 30).padStart(2, '0');
    ctx.font = '500 24px ' + MONO;
    ctx.textBaseline = 'alphabetic';
    ctx.fillStyle = 'rgba(255,255,255,0.5)';
    ctx.textAlign = 'left';
    ctx.fillText('CH-23  /  ' + status, 64, H - 64);
    ctx.textAlign = 'right';
    ctx.fillText(tc, W - 64, H - 64);
    const locked = t >= 3.0 && !(t >= 5.5 && t < 6.6);
    ctx.fillStyle = locked ? '#ff2a2a' : (Math.floor(t * 6) % 2 ? '#ff2a2a' : 'rgba(255,42,42,0.15)');
    ctx.beginPath(); ctx.arc(W - 64 - 150, H - 72, 7, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = 'rgba(255,255,255,0.18)';
    ctx.fillRect(64, H - 110, W - 128, 1);
  }

  window.seek = async (t) => { render(+t || 0); };

  const boot = () => { measure(); render(0); window.READY = true; };
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(boot, boot);
  else boot();
})();
</script>
</body>
</html>
```