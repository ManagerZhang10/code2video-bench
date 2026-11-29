```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>02 — 哈希链</title>
<style>
  html, body { margin: 0; padding: 0; overflow: hidden; background: #f3efe6; }
  body { width: 1080px; height: 1440px; position: relative;
    font-family: "PingFang SC","Hiragino Sans GB","Noto Sans CJK SC","Noto Sans SC","Source Han Sans SC","Microsoft YaHei","WenQuanYi Micro Hei",sans-serif; }
  #cv { position: absolute; left: 0; top: 0; width: 1080px; height: 1440px; display: block; }
  #head { position: absolute; left: 56px; top: 52px; color: #1c1b19; }
  #tag { font-size: 26px; line-height: 36px; letter-spacing: 2px; color: #8a857b; font-weight: 500; }
  #title { font-size: 124px; line-height: 136px; font-weight: 900; margin-top: 12px; letter-spacing: 4px; }
  #sub { font-size: 44px; line-height: 60px; font-weight: 600; margin-top: 12px; }
  #sub b { color: #e23b2e; font-weight: 800; }
</style>
</head>
<body>
<canvas id="cv" width="1080" height="1440"></canvas>
<div id="head">
  <div id="tag">02 — 测试 · 结构图解</div>
  <div id="title">哈希链</div>
  <div id="sub">改一个字，后面<b>全部失效</b></div>
</div>
<script>
(function () {
  const W = 1080, H = 1440;
  window.DUR = 10;
  const cv = document.getElementById('cv');
  const ctx = cv.getContext('2d');

  const SANS = '"PingFang SC","Hiragino Sans GB","Noto Sans CJK SC","Noto Sans SC","Source Han Sans SC","Microsoft YaHei","WenQuanYi Micro Hei",sans-serif';
  const MONO = '"SF Mono",Menlo,Consolas,"DejaVu Sans Mono","Liberation Mono",monospace';

  const INK = [28, 27, 25], GRAY = [138, 133, 123], RED = [226, 59, 46], GREEN = [30, 158, 106];
  const CARD = [251, 249, 244], CARD_RED = [253, 232, 228], WHITE = [255, 255, 255];

  const c01 = v => v < 0 ? 0 : v > 1 ? 1 : v;
  const eoc = p => 1 - Math.pow(1 - p, 3);
  const eob = p => { const c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.pow(p - 1, 3) + c1 * Math.pow(p - 1, 2); };
  const mix = (a, b, k) => 'rgb(' + Math.round(a[0] + (b[0] - a[0]) * k) + ',' + Math.round(a[1] + (b[1] - a[1]) * k) + ',' + Math.round(a[2] + (b[2] - a[2]) * k) + ')';
  const col = a => mix(a, a, 0);

  // ---------- data ----------
  const N = 5;
  const NAMES = ['李', '明', '王', '赵', '陈'];
  const AMOUNTS = ['30 元', '50 元', '20 元', '80 元', '10 元'];
  const OLD = ['7c1e04ab', 'a3f19c0e', '5d82b7f1', 'e09a4c36', '1b6fd258'];
  const NEW = [null, 'f40b61d9', '93c7e5a0', '2ea8170c', 'c65d3f94'];
  const HEX = '0123456789abcdef';

  // ---------- layout ----------
  const BW = 176, GAP = 36, X0 = 28, BY = 450, BH = 432;
  const bx = i => X0 + i * (BW + GAP);
  const F_DATA = { label: 84, top: 94, h: 100 };
  const F_HASH = { label: 226, top: 236, h: 64 };
  const F_PREV = { label: 332, top: 342, h: 64 };

  // ---------- timing ----------
  const T_FOCUS = 2.4, T_CHANGE = 3.0;
  function timing(i) {
    if (i === 0) return { pulse: 1e9, prevRed: 1e9, hs: 1e9, he: 1e9, x: 1e9 };
    if (i === 1) return { pulse: 1e9, prevRed: 1e9, hs: 3.4, he: 4.3, x: 4.45 };
    const b = 4.7 + (i - 2) * 1.25;
    return { pulse: b, prevRed: b + 0.4, hs: b + 0.5, he: b + 0.95, x: b + 1.0 };
  }
  const TM = []; for (let i = 0; i < N; i++) TM.push(timing(i));

  function rnd(a, b, c) {
    const v = Math.sin(a * 12.9898 + b * 78.233 + c * 37.719) * 43758.5453;
    return v - Math.floor(v);
  }

  function rr(x, y, w, h, r) {
    ctx.beginPath();
    ctx.moveTo(x + r, y);
    ctx.lineTo(x + w - r, y); ctx.arcTo(x + w, y, x + w, y + r, r);
    ctx.lineTo(x + w, y + h - r); ctx.arcTo(x + w, y + h, x + w - r, y + h, r);
    ctx.lineTo(x + r, y + h); ctx.arcTo(x, y + h, x, y + h - r, r);
    ctx.lineTo(x, y + r); ctx.arcTo(x, y, x + r, y, r);
    ctx.closePath();
  }

  // 第 2 块被改的那个字：明 -> 红
  function flipChar(x, base, size, t) {
    const o = 1 - c01((t - (T_CHANGE - 0.12)) / 0.12);
    const n = eob(c01((t - T_CHANGE) / 0.22));
    const cy = base - size * 0.36;
    ctx.textAlign = 'left';
    if (o > 0) {
      ctx.save(); ctx.translate(x, cy); ctx.scale(1, o);
      ctx.fillStyle = col(INK); ctx.fillText('明', 0, size * 0.36); ctx.restore();
    }
    if (t >= T_CHANGE) {
      ctx.save(); ctx.translate(x, cy); ctx.scale(1, Math.max(0.001, n));
      ctx.fillStyle = col(RED); ctx.fillText('红', 0, size * 0.36); ctx.restore();
    }
  }

  function hashString(i, t) {
    const tm = TM[i];
    if (t < tm.hs) return OLD[i];
    if (t >= tm.he) return NEW[i];
    const p = (t - tm.hs) / (tm.he - tm.hs);
    const lock = Math.floor(p * 9);
    const f = Math.floor(t * 24);
    let s = '';
    for (let c = 0; c < 8; c++) s += c < lock ? NEW[i][c] : HEX[Math.floor(rnd(i + 1, c + 1, f) * 16) % 16];
    return s;
  }

  function monoText(str, cx, base, color) {
    let size = 24;
    ctx.font = '700 ' + size + 'px ' + MONO;
    const w = ctx.measureText(str).width;
    const maxW = BW - 44;
    if (w > maxW) { size = size * maxW / w; ctx.font = '700 ' + size + 'px ' + MONO; }
    ctx.textAlign = 'center'; ctx.fillStyle = color;
    ctx.fillText(str, cx, base);
  }

  function drawBlock(i, t) {
    const a = eoc(c01((t - 0.15 - i * 0.18) / 0.5));
    if (a <= 0) return;
    const tm = TM[i];
    const red = c01((t - tm.he) / 0.25);
    let shake = 0;
    if (t >= tm.x) { const d = t - tm.x; shake = Math.sin(d * 60) * 5 * Math.exp(-d * 8); }
    const x = bx(i) + shake, y = BY + (1 - a) * 30;
    ctx.save();
    ctx.globalAlpha = a;

    // card
    ctx.shadowColor = 'rgba(40,30,10,0.10)'; ctx.shadowBlur = 18; ctx.shadowOffsetY = 6;
    rr(x, y, BW, BH, 16); ctx.fillStyle = mix(CARD, CARD_RED, red); ctx.fill();
    ctx.shadowColor = 'transparent'; ctx.shadowBlur = 0; ctx.shadowOffsetY = 0;
    ctx.lineWidth = 3; ctx.strokeStyle = mix(INK, RED, red); ctx.stroke();

    // header
    ctx.textBaseline = 'alphabetic'; ctx.textAlign = 'center';
    ctx.font = '800 28px ' + SANS; ctx.fillStyle = mix(INK, RED, red);
    ctx.fillText('区块 ' + (i + 1), x + BW / 2, y + 40);
    ctx.beginPath(); ctx.moveTo(x + 12, y + 58); ctx.lineTo(x + BW - 12, y + 58);
    ctx.lineWidth = 2; ctx.strokeStyle = mix(INK, RED, red); ctx.globalAlpha = a * 0.25; ctx.stroke();
    ctx.globalAlpha = a;

    const fx = x + 12, fw = BW - 24;

    // --- 数据 ---
    const dataRed = i === 1 ? c01((t - T_CHANGE) / 0.2) : 0;
    ctx.textAlign = 'left'; ctx.font = '600 20px ' + SANS;
    ctx.fillStyle = mix(GRAY, RED, dataRed); ctx.fillText('数据', fx + 2, y + F_DATA.label);
    rr(fx, y + F_DATA.top, fw, F_DATA.h, 10);
    ctx.fillStyle = mix(WHITE, [255, 240, 237], dataRed); ctx.fill();
    ctx.lineWidth = 2; ctx.strokeStyle = mix([200, 195, 184], RED, dataRed); ctx.stroke();
    if (i === 1 && t > T_FOCUS) {
      const fa = c01((t - T_FOCUS) / 0.3) * (1 - c01((t - 3.7) / 0.4));
      if (fa > 0) {
        const pul = 0.5 + 0.5 * Math.sin((t - T_FOCUS) * 9);
        ctx.save(); ctx.globalAlpha = a * fa * (0.55 + 0.45 * pul);
        rr(fx - 6 - pul * 3, y + F_DATA.top - 6 - pul * 3, fw + 12 + pul * 6, F_DATA.h + 12 + pul * 6, 14);
        ctx.lineWidth = 4; ctx.strokeStyle = col(RED); ctx.stroke(); ctx.restore();
      }
    }
    ctx.font = '700 28px ' + SANS;
    const pre = '转给小';
    const wPre = ctx.measureText(pre).width, wCh = ctx.measureText('明').width;
    const lx = x + BW / 2 - (wPre + wCh) / 2;
    const base1 = y + F_DATA.top + 42, base2 = y + F_DATA.top + 80;
    ctx.textAlign = 'left'; ctx.fillStyle = col(INK); ctx.fillText(pre, lx, base1);
    if (i === 1) flipChar(lx + wPre, base1, 28, t);
    else ctx.fillText(NAMES[i], lx + wPre, base1);
    ctx.textAlign = 'center'; ctx.fillStyle = col(INK); ctx.font = '700 28px ' + SANS;
    ctx.fillText(AMOUNTS[i], x + BW / 2, base2);

    // --- 本块哈希 ---
    const hActive = t >= tm.hs ? 1 : 0;
    const scrambling = t >= tm.hs && t < tm.he;
    ctx.textAlign = 'left'; ctx.font = '600 20px ' + SANS;
    ctx.fillStyle = hActive ? col(RED) : col(GRAY);
    ctx.fillText(scrambling ? '本块哈希 · 重算' : '本块哈希', fx + 2, y + F_HASH.label);
    rr(fx, y + F_HASH.top, fw, F_HASH.h, 10);
    ctx.fillStyle = hActive ? 'rgb(255,240,237)' : '#ffffff'; ctx.fill();
    ctx.lineWidth = hActive ? 3 : 2; ctx.strokeStyle = hActive ? col(RED) : 'rgb(200,195,184)'; ctx.stroke();
    monoText(hashString(i, t), x + BW / 2, y + F_HASH.top + 41, hActive ? col(RED) : col(INK));

    // --- 上一块哈希 ---
    const pActive = t >= tm.prevRed ? 1 : 0;
    const flash = pActive ? Math.exp(-(t - tm.prevRed) * 6) : 0;
    ctx.textAlign = 'left'; ctx.font = '600 20px ' + SANS;
    ctx.fillStyle = pActive ? col(RED) : col(GRAY);
    ctx.fillText('上一块哈希', fx + 2, y + F_PREV.label);
    rr(fx, y + F_PREV.top, fw, F_PREV.h, 10);
    ctx.fillStyle = pActive ? mix([255, 240, 237], [250, 170, 160], flash) : '#ffffff'; ctx.fill();
    ctx.lineWidth = pActive ? 3 : 2; ctx.strokeStyle = pActive ? col(RED) : 'rgb(200,195,184)'; ctx.stroke();
    const pstr = i === 0 ? '00000000' : (pActive ? NEW[i - 1] : OLD[i - 1]);
    monoText(pstr, x + BW / 2, y + F_PREV.top + 41, pActive ? col(RED) : (i === 0 ? col(GRAY) : col(INK)));

    ctx.restore();

    // --- badge ✓ / ✗ ---
    const bxc = bx(i) + BW / 2 + shake, byc = BY + BH + 58, R = 34;
    const tb = 1.6 + i * 0.1;
    if (t >= tm.x) {
      const s = 1 + (eob(c01((t - tm.x) / 0.3)) - 1) + 0.8 * (1 - c01((t - tm.x) / 0.18));
      const sa = c01((t - tm.x) / 0.1);
      ctx.save(); ctx.translate(bxc, byc); ctx.scale(s, s); ctx.globalAlpha = sa;
      ctx.beginPath(); ctx.arc(0, 0, R, 0, Math.PI * 2); ctx.fillStyle = col(RED); ctx.fill();
      ctx.lineWidth = 7; ctx.lineCap = 'round'; ctx.strokeStyle = '#fff';
      ctx.beginPath(); ctx.moveTo(-13, -13); ctx.lineTo(13, 13); ctx.moveTo(13, -13); ctx.lineTo(-13, 13); ctx.stroke();
      ctx.restore();
    } else if (t >= tb) {
      const s = eob(c01((t - tb) / 0.35)) * (1 - 0.0);
      const out = 1 - c01((t - (tm.x - 0.12)) / 0.12);
      ctx.save(); ctx.translate(bxc, byc); ctx.scale(Math.max(0.001, s * out), Math.max(0.001, s * out));
      ctx.beginPath(); ctx.arc(0, 0, R, 0, Math.PI * 2); ctx.fillStyle = col(GREEN); ctx.fill();
      ctx.lineWidth = 7; ctx.lineCap = 'round'; ctx.lineJoin = 'round'; ctx.strokeStyle = '#fff';
      ctx.beginPath(); ctx.moveTo(-15, 1); ctx.lineTo(-4, 12); ctx.lineTo(15, -10); ctx.stroke();
      ctx.restore();
    }
  }

  // ---------- arrows ----------
  function arrowPts(j) {
    const x0 = bx(j) + BW - 12, y0 = BY + F_HASH.top + F_HASH.h / 2;
    const x1 = bx(j + 1) + 12 - 10, y1 = BY + F_PREV.top + F_PREV.h / 2;
    const c1x = x0 + 50, c2x = x1 - 50;
    const pts = [];
    const M = 36;
    for (let k = 0; k <= M; k++) {
      const u = k / M, v = 1 - u;
      pts.push([
        v * v * v * x0 + 3 * v * v * u * c1x + 3 * v * u * u * c2x + u * u * u * x1,
        v * v * v * y0 + 3 * v * v * u * y0 + 3 * v * u * u * y1 + u * u * u * y1
      ]);
    }
    return pts;
  }
  const ARROWS = []; for (let j = 0; j < N - 1; j++) ARROWS.push(arrowPts(j));

  function strokePartial(pts, frac) {
    const M = pts.length - 1;
    const f = frac * M, k = Math.floor(f);
    ctx.beginPath(); ctx.moveTo(pts[0][0], pts[0][1]);
    for (let q = 1; q <= Math.min(k, M); q++) ctx.lineTo(pts[q][0], pts[q][1]);
    let end = pts[Math.min(k, M)];
    if (k < M) {
      const r = f - k;
      end = [pts[k][0] + (pts[k + 1][0] - pts[k][0]) * r, pts[k][1] + (pts[k + 1][1] - pts[k][1]) * r];
      ctx.lineTo(end[0], end[1]);
    }
    ctx.stroke();
    return end;
  }

  function arrowHead(pts, color) {
    const e = pts[pts.length - 1];
    ctx.beginPath();
    ctx.moveTo(e[0] + 11, e[1]); ctx.lineTo(e[0] - 4, e[1] - 9); ctx.lineTo(e[0] - 4, e[1] + 9); ctx.closePath();
    ctx.fillStyle = color; ctx.fill();
  }

  function drawArrow(j, t) {
    const pts = ARROWS[j];
    const f = eoc(c01((t - 1.0 - j * 0.18) / 0.4));
    if (f <= 0) return;
    ctx.save();
    ctx.lineCap = 'round'; ctx.lineJoin = 'round';
    // white halo so the arrow reads above the cards
    ctx.lineWidth = 9; ctx.strokeStyle = 'rgba(243,239,230,0.95)'; strokePartial(pts, f);
    ctx.lineWidth = 3.5; ctx.strokeStyle = col(INK); strokePartial(pts, f);
    ctx.beginPath(); ctx.arc(pts[0][0], pts[0][1], 6, 0, Math.PI * 2); ctx.fillStyle = col(INK); ctx.fill();
    if (f >= 1) arrowHead(pts, col(INK));

    // red infection
    const tp = TM[j + 1].pulse;
    const srcRed = j >= 1 ? c01((t - TM[j].he) / 0.2) : 0;
    if (srcRed > 0) { ctx.beginPath(); ctx.arc(pts[0][0], pts[0][1], 6, 0, Math.PI * 2); ctx.fillStyle = col(RED); ctx.fill(); }
    if (j >= 1 && t >= tp) {
      const rf = c01((t - tp) / 0.4);
      ctx.lineWidth = 4.5; ctx.strokeStyle = col(RED);
      const end = strokePartial(pts, rf);
      if (rf >= 1) arrowHead(pts, col(RED));
      else {
        ctx.beginPath(); ctx.arc(end[0], end[1], 16, 0, Math.PI * 2); ctx.fillStyle = 'rgba(226,59,46,0.25)'; ctx.fill();
        ctx.beginPath(); ctx.arc(end[0], end[1], 8, 0, Math.PI * 2); ctx.fillStyle = col(RED); ctx.fill();
      }
    }
    ctx.restore();
  }

  // ---------- captions ----------
  const CAPS = [
    [0.3, 2.4, '每一块，都记着上一块的哈希'],
    [2.4, 3.4, '篡改第 2 块：只改一个字'],
    [3.4, 4.7, '数据一变，本块哈希全变'],
    [4.7, 8.35, '下一块对不上，逐块向后传染'],
    [8.35, 1e9, '第 2～5 块，全部失效']
  ];
  function drawCaptions(t) {
    ctx.textAlign = 'center'; ctx.textBaseline = 'alphabetic';
    ctx.font = '800 46px ' + SANS;
    for (const [s, e, txt] of CAPS) {
      if (t < s || t > e) continue;
      const ai = c01((t - s) / 0.25), ao = 1 - c01((t - (e - 0.18)) / 0.18);
      const a = ai * ao;
      if (a <= 0) continue;
      ctx.save(); ctx.globalAlpha = a;
      ctx.fillStyle = e > 100 ? col(RED) : col(INK);
      ctx.fillText(txt, W / 2, 1076 + (1 - eoc(ai)) * 16);
      ctx.restore();
    }
  }

  // ---------- bottom cards ----------
  function drawCards(t) {
    const a = eoc(c01((t - 1.3) / 0.5));
    if (a <= 0) return;
    ctx.save(); ctx.globalAlpha = a;
    const cy = 1130 + (1 - a) * 24, ch = 230;

    // left: magnified data of block 2
    const hot = c01((t - T_FOCUS) / 0.3);
    rr(28, cy, 640, ch, 18); ctx.fillStyle = col(CARD); ctx.fill();
    ctx.lineWidth = 3; ctx.strokeStyle = mix([200, 195, 184], RED, hot); ctx.stroke();
    ctx.textAlign = 'left'; ctx.font = '600 24px ' + SANS; ctx.fillStyle = mix(GRAY, RED, hot);
    ctx.fillText('第 2 块 · 数据', 58, cy + 46);
    ctx.font = '800 68px ' + SANS;
    const pre = '转给小', wPre = ctx.measureText(pre).width, wCh = ctx.measureText('明').width;
    const base = cy + 138;
    ctx.fillStyle = col(INK); ctx.fillText(pre, 58, base);
    flipChar(58 + wPre, base, 68, t);
    ctx.font = '800 68px ' + SANS; ctx.textAlign = 'left'; ctx.fillStyle = col(INK);
    ctx.fillText(' 50 元', 58 + wPre + wCh, base);
    if (t >= T_FOCUS) {
      const pul = 0.5 + 0.5 * Math.sin((t - T_FOCUS) * 9);
      const settle = c01((t - 3.6) / 0.4);
      const g = (1 - settle) * pul * 4;
      ctx.save(); ctx.globalAlpha = a * hot;
      rr(58 + wPre - 6 - g, base - 66 - g, wCh + 12 + 2 * g, 84 + 2 * g, 10);
      ctx.lineWidth = 4; ctx.strokeStyle = col(RED); ctx.stroke(); ctx.restore();
    }
    if (t >= T_CHANGE) {
      const na = c01((t - T_CHANGE) / 0.3);
      ctx.save(); ctx.globalAlpha = a * na;
      ctx.font = '700 24px ' + SANS; ctx.textAlign = 'left'; ctx.fillStyle = col(RED);
      ctx.fillText('▲ 只改了这 1 个字：明 → 红', 58 + wPre + wCh / 2 - 12, base + 62);
      ctx.restore();
    }

    // right: valid counter
    let bad = 0, last = -10;
    for (let i = 1; i < N; i++) if (t >= TM[i].x) { bad++; last = TM[i].x; }
    const k = bad > 0 ? 1 : 0;
    rr(696, cy, 356, ch, 18); ctx.fillStyle = bad ? col(CARD_RED) : col(CARD); ctx.fill();
    ctx.lineWidth = 3; ctx.strokeStyle = bad ? col(RED) : 'rgb(200,195,184)'; ctx.stroke();
    ctx.textAlign = 'left'; ctx.font = '600 24px ' + SANS; ctx.fillStyle = bad ? col(RED) : col(GRAY);
    ctx.fillText('有效区块', 726, cy + 46);
    const pop = 1 + 0.28 * Math.exp(-(t - last) * 8);
    ctx.save(); ctx.translate(874, cy + 150); ctx.scale(pop, pop);
    ctx.textAlign = 'center'; ctx.font = '900 96px ' + SANS;
    ctx.fillStyle = k ? col(RED) : col(GREEN);
    ctx.fillText((N - bad) + ' / ' + N, 0, 0);
    ctx.restore();
    ctx.textAlign = 'center'; ctx.font = '600 24px ' + SANS; ctx.fillStyle = bad ? col(RED) : col(GRAY);
    ctx.fillText(bad ? '已失效 ' + bad + ' 块' : '全部校验通过', 874, cy + 200);
    ctx.restore();
  }

  // ---------- final bracket ----------
  function drawBracket(t) {
    const f = eoc(c01((t - 8.5) / 0.5));
    if (f <= 0) return;
    const xl = bx(1), xr = bx(4) + BW, y = 426;
    const cx = (xl + xr) / 2, half = (xr - xl) / 2 * f;
    ctx.save();
    ctx.lineWidth = 4; ctx.lineCap = 'round'; ctx.lineJoin = 'round'; ctx.strokeStyle = col(RED);
    ctx.beginPath();
    ctx.moveTo(cx - half, y + 12); ctx.lineTo(cx - half, y); ctx.lineTo(cx + half, y); ctx.lineTo(cx + half, y + 12);
    ctx.stroke();
    ctx.globalAlpha = f;
    ctx.textAlign = 'center'; ctx.font = '800 30px ' + SANS; ctx.fillStyle = col(RED);
    ctx.fillText('✗ 全部失效', cx, y - 16);
    ctx.fillStyle = col(GREEN);
    ctx.fillText('仍有效', bx(0) + BW / 2, y - 16);
    ctx.strokeStyle = col(GREEN);
    ctx.beginPath();
    ctx.moveTo(bx(0), y + 12); ctx.lineTo(bx(0), y); ctx.lineTo(bx(0) + BW, y); ctx.lineTo(bx(0) + BW, y + 12);
    ctx.stroke();
    ctx.restore();
  }

  function draw(t) {
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.globalAlpha = 1;
    ctx.clearRect(0, 0, W, H);
    ctx.fillStyle = '#f3efe6'; ctx.fillRect(0, 0, W, H);
    // subtle dot grid
    ctx.fillStyle = 'rgba(28,27,25,0.06)';
    for (let gy = 372; gy < H; gy += 36) for (let gx = 18; gx < W; gx += 36) ctx.fillRect(gx, gy, 2, 2);

    for (let i = 0; i < N; i++) drawBlock(i, t);
    for (let j = 0; j < N - 1; j++) drawArrow(j, t);
    drawBracket(t);
    drawCaptions(t);
    drawCards(t);
  }

  window.seek = async (t) => {
    t = Math.max(0, Math.min(window.DUR, +t || 0));
    draw(t);
  };

  const ready = () => { draw(0); window.READY = true; };
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(ready, ready);
  else ready();
})();
</script>
</body>
</html>
```