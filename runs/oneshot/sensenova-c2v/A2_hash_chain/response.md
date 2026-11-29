

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<style>
* { margin: 0; padding: 0; box-sizing: border-box; }
html, body {
  width: 1080px; height: 1440px; overflow: hidden;
  background: #0c0c18;
  font-family: -apple-system, "Microsoft YaHei", "PingFang SC", sans-serif;
}
</style>
</head>
<body>

<div id="header" style="position:absolute;top:32px;left:48px;">
  <div style="font-size:15px;color:#555;font-family:'Courier New',monospace;letter-spacing:1px;">02 — 测试 · 结构图解</div>
  <div style="font-size:54px;color:#fff;font-weight:bold;margin-top:8px;letter-spacing:4px;">哈希链</div>
  <div style="font-size:22px;color:#999;margin-top:10px;">改一个字，后面<span style="color:#ff3333;font-weight:bold;">全部失效</span></div>
</div>

<div id="chain" style="position:absolute;top:200px;left:0;right:0;display:flex;flex-direction:column;align-items:center;gap:0;"></div>

<div id="status" style="position:absolute;bottom:45px;left:0;right:0;text-align:center;font-size:20px;color:#666;font-weight:bold;letter-spacing:2px;"></div>

<script>
const DATA = [
  { data: "正常交易数据", hash: "a3f7c9d2", prev: "00000000" },
  { data: "转账给 Alice", hash: "b8e1d4f6", prev: "a3f7c9d2" },
  { data: "挖矿奖励发放", hash: "c2a5e8f1", prev: "b8e1d4f6" },
  { data: "普通交易记录", hash: "d7b3f5a9", prev: "c2a5e8f1" },
  { data: "验证全部通过", hash: "e9c6a1b8", prev: "d7b3f5a9" },
];

const MOD_DATA = "转账给 A1ice";
const MOD_HASH = "f4b7d1e9";

const chain = document.getElementById('chain');

DATA.forEach((b, i) => {
  if (i > 0) {
    const aw = document.createElement('div');
    aw.id = `arrow-${i}`;
    aw.style.cssText = 'width:40px;height:44px;display:flex;justify-content:center;align-items:center;flex-shrink:0;';
    aw.innerHTML = `<svg width="26" height="44" viewBox="0 0 26 44">
      <line x1="13" y1="2" x2="13" y2="32" id="arrow-line-${i}" stroke="#3a3a5a" stroke-width="3"/>
      <polygon id="arrow-head-${i}" points="5,30 21,30 13,42" fill="#3a3a5a"/>
    </svg>`;
    chain.appendChild(aw);
  }

  const bl = document.createElement('div');
  bl.id = `block-${i}`;
  bl.style.cssText = 'width:900px;background:linear-gradient(135deg,#16162a,#1c1c32);border:2.5px solid #333355;border-radius:12px;padding:14px 24px;position:relative;flex-shrink:0;';
  bl.innerHTML = `
    <div style="font-size:13px;color:#4a4a6a;font-family:'Courier New',monospace;margin-bottom:6px;letter-spacing:1px;">
      <span style="color:#00aaff;font-weight:bold;">#</span> 区块 ${i+1}
    </div>
    <div style="display:flex;align-items:center;margin:4px 0;">
      <span style="color:#666;font-size:14px;width:118px;flex-shrink:0;">数据：</span>
      <span id="data-${i}" style="color:#00ccff;font-family:'Courier New',monospace;font-size:17px;font-weight:bold;">${b.data}</span>
    </div>
    <div style="display:flex;align-items:center;margin:4px 0;">
      <span style="color:#666;font-size:14px;width:118px;flex-shrink:0;">本块哈希：</span>
      <span id="hash-${i}" style="color:#00ccff;font-family:'Courier New',monospace;font-size:17px;font-weight:bold;">${b.hash}</span>
    </div>
    <div style="display:flex;align-items:center;margin:4px 0;">
      <span style="color:#666;font-size:14px;width:118px;flex-shrink:0;">上一块哈希：</span>
      <span id="prev-${i}" style="color:#00ccff;font-family:'Courier New',monospace;font-size:17px;font-weight:bold;">${b.prev}</span>
    </div>
    <div id="cross-${i}" style="position:absolute;top:-16px;right:-16px;font-size:36px;color:#ff3333;opacity:0;">✗</div>
    <div id="mod-badge-${i}" style="position:absolute;top:-10px;right:30px;background:#ff3333;color:#fff;font-size:11px;padding:2px 10px;border-radius:10px;opacity:0;font-weight:bold;">已篡改</div>
  `;
  chain.appendChild(bl);
});

function easeOut3(t) { return 1 - Math.pow(1 - t, 3); }
function easeInOut3(t) { return t < 0.5 ? 4*t*t*t : 1 - Math.pow(-2*t+2, 3)/2; }
function clamp01(v) { return v < 0 ? 0 : v > 1 ? 1 : v; }
function lerp(a, b, t) { return a + (b - a) * t; }
function rgb(r, g, b) { return `rgb(${r|0},${g|0},${b|0})`; }
function lerpRgb(a, b, t) { return [lerp(a[0],b[0],t), lerp(a[1],b[1],t), lerp(a[2],b[2],t)]; }

const CYAN = [0, 204, 255];
const RED = [255, 51, 51];
const BORDER_DARK = [51, 51, 85];
const BORDER_RED = [255, 51, 51];
const ARROW_DARK = [58, 58, 90];
const ARROW_RED = [255, 51, 51];

window.DUR = 10;

window.seek = async (t) => {
  // === RESET ===
  for (let i = 0; i < 5; i++) {
    const data = document.getElementById(`data-${i}`);
    const hash = document.getElementById(`hash-${i}`);
    const prev = document.getElementById(`prev-${i}`);
    const cross = document.getElementById(`cross-${i}`);
    const badge = document.getElementById(`mod-badge-${i}`);
    const block = document.getElementById(`block-${i}`);

    data.textContent = DATA[i].data;
    hash.textContent = DATA[i].hash;
    prev.textContent = DATA[i].prev;

    data.style.color = rgb(...CYAN);
    hash.style.color = rgb(...CYAN);
    prev.style.color = rgb(...CYAN);
    data.style.textDecoration = 'none';

    block.style.borderColor = rgb(...BORDER_DARK);
    block.style.boxShadow = 'none';
    block.style.opacity = 1;
    block.style.transform = 'translateY(0)';

    cross.style.opacity = 0;
    cross.style.transform = 'scale(0.5)';
    badge.style.opacity = 0;
  }

  for (let i = 1; i < 5; i++) {
    document.getElementById(`arrow-line-${i}`).setAttribute('stroke', rgb(...ARROW_DARK));
    document.getElementById(`arrow-head-${i}`).setAttribute('fill', rgb(...ARROW_DARK));
    document.getElementById(`arrow-${i}`).style.opacity = 1;
  }

  // === PHASE 1: Appearance (0 - 2s) ===
  for (let i = 0; i < 5; i++) {
    const block = document.getElementById(`block-${i}`);
    const start = i * 0.3;
    const p = easeOut3(clamp01((t - start) / 0.4));
    block.style.opacity = p;
    block.style.transform = `translateY(${(1 - p) * 18}px)`;
  }
  for (let i = 1; i < 5; i++) {
    const aw = document.getElementById(`arrow-${i}`);
    const start = (i - 1) * 0.3 + 0.35;
    aw.style.opacity = easeOut3(clamp01((t - start) / 0.25));
  }

  // === PHASE 2: Block 2 data modification (t >= 2.0) ===
  if (t >= 2.0) {
    const dp = easeOut3(clamp01((t - 2.0) / 0.3));
    const data1 = document.getElementById('data-1');
    data1.textContent = MOD_DATA;
    data1.style.color = rgb(...lerpRgb(CYAN, RED, dp));
  }

  // Badge on block 2 (t >= 2.1)
  if (t >= 2.1) {
    const bp = easeOut3(clamp01((t - 2.1) / 0.3));
    document.getElementById('mod-badge-1').style.opacity = bp;
  }

  // Block 2 hash recalculates (t >= 2.6)
  if (t >= 2.6) {
    const hp = easeInOut3(clamp01((t - 2.6) / 0.5));
    const hash1 = document.getElementById('hash-1');
    hash1.textContent = MOD_HASH;
    hash1.style.color = rgb(...lerpRgb(CYAN, RED, hp));

    const block1 = document.getElementById('block-1');
    block1.style.borderColor = rgb(...lerpRgb(BORDER_DARK, BORDER_RED, hp));
    if (hp > 0.2) {
      const glow = 0.3 * Math.min(hp, 1);
      block1.style.boxShadow = `0 0 ${12 * hp}px rgba(255,51,51,${glow})`;
    }
  }

  // Block 2 cross (t >= 3.2)
  if (t >= 3.2) {
    const cp = easeOut3(clamp01((t - 3.2) / 0.25));
    const cross1 = document.getElementById('cross-1');
    cross1.style.opacity = cp;
    cross1.style.transform = `scale(${0.5 + 0.7 * cp})`;
  }

  // === PHASE 3: Red spread (t >= 3.7) ===
  const spreadStarts = [3.7, 4.5, 5.3];

  for (let j = 0; j < 3; j++) {
    const arrowIdx = j + 2; // arrows 2,3,4
    const blockIdx = j + 2; // blocks 2,3,4
    const st = spreadStarts[j];

    if (t >= st) {
      // Arrow turns red
      const ap = easeInOut3(clamp01((t - st) / 0.3));
      const ac = lerpRgb(ARROW_DARK, ARROW_RED, ap);
      document.getElementById(`arrow-line-${arrowIdx}`).setAttribute('stroke', rgb(...ac));
      document.getElementById(`arrow-head-${arrowIdx}`).setAttribute('fill', rgb(...ac));

      // Block compromised
      const bs = st + 0.28;
      if (t >= bs) {
        const bp2 = easeInOut3(clamp01((t - bs) / 0.45));

        const prevEl = document.getElementById(`prev-${blockIdx}`);
        prevEl.style.color = rgb(...lerpRgb(CYAN, RED, bp2));

        const hashEl = document.getElementById(`hash-${blockIdx}`);
        hashEl.style.color = rgb(...lerpRgb(CYAN, RED, bp2));

        const blk = document.getElementById(`block-${blockIdx}`);
        blk.style.borderColor = rgb(...lerpRgb(BORDER_DARK, BORDER_RED, bp2));
        if (bp2 > 0.2) {
          blk.style.boxShadow = `0 0 ${12 * bp2}px rgba(255,51,51,${0.3 * Math.min(bp2, 1)})`;
        }

        // Cross mark
        const cs = bs + 0.22;
        if (t >= cs) {
          const cp2 = easeOut3(clamp01((t - cs) / 0.25));
          const cr = document.getElementById(`cross-${blockIdx}`);
          cr.style.opacity = cp2;
          cr.style.transform = `scale(${0.5 + 0.7 * cp2})`;
        }
      }
    }
  }

  // === PHASE 4: Pulse (t >= 6.2) ===
  if (t >= 6.2) {
    const pulsePhase = (t - 6.2) / 0.9;
    const pulse = 0.5 + 0.5 * Math.sin(pulsePhase * Math.PI * 2);
    for (let i = 1; i < 5; i++) {
      const blk = document.getElementById(`block-${i}`);
      blk.style.boxShadow = `0 0 ${12 + 14 * pulse}px rgba(255,51,51,${0.25 + 0.25 * pulse})`;
    }
  }

  // === Status text ===
  const status = document.getElementById('status');
  if (t < 2.0) {
    status.style.color = '#444';
    status.textContent = '✓ 链完整性正常';
  } else if (t < 2.6) {
    status.style.color = '#ffaa00';
    status.textContent = '⚠ 检测到区块 2 数据被修改';
  } else if (t < 3.7) {
    status.style.color = '#ff5555';
    status.textContent = '✗ 区块 2 哈希已失效';
  } else if (t < 6.2) {
    status.style.color = '#ff3333';
    status.textContent = '✗ 哈希链已断裂，后续全部无效';
  } else {
    status.style.color = '#ff3333';
    status.textContent = '✗ 篡改不可逆 — 链已永久损坏';
  }
};

window.READY = true;
</script>
</body>
</html>
```