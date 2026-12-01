```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=1080, height=1440, initial-scale=1.0" />
  <title>03 — 二分查找</title>
  <style>
    * {
      box-sizing: border-box;
      margin: 0;
      padding: 0;
    }

    html, body {
      width: 1080px;
      height: 1440px;
      overflow: hidden;
      background: #F6F3EC;
      color: #18181B;
      font-family: -apple-system, BlinkMacSystemFont, "PingFang SC", "Hiragino Sans GB", "Noto Sans CJK SC", "Microsoft YaHei", sans-serif;
      -webkit-font-smoothing: antialiased;
    }

    .canvas {
      position: relative;
      width: 1080px;
      height: 1440px;
      padding: 68px 72px 64px;
      display: flex;
      flex-direction: column;
      background-color: #F6F3EC;
      background-image:
        linear-gradient(to right, rgba(24, 24, 27, 0.045) 1px, transparent 1px),
        linear-gradient(to bottom, rgba(24, 24, 27, 0.045) 1px, transparent 1px);
      background-size: 48px 48px;
    }

    /* Header */
    .header {
      margin-bottom: 34px;
    }

    .kicker {
      font-size: 22px;
      font-weight: 600;
      letter-spacing: 0.08em;
      color: #71717A;
      margin-bottom: 14px;
    }

    .title {
      font-size: 84px;
      font-weight: 800;
      line-height: 1.06;
      letter-spacing: -0.02em;
      color: #18181B;
      margin-bottom: 14px;
    }

    .subtitle {
      font-size: 36px;
      font-weight: 600;
      line-height: 1.3;
      color: #3F3F46;
    }

    .subtitle .accent {
      color: #DC2626;
      font-weight: 800;
    }

    /* Status / Target Bar */
    .status-bar {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 20px;
      margin-bottom: 36px;
    }

    .target-pill {
      display: inline-flex;
      align-items: center;
      gap: 14px;
      background: #18181B;
      color: #FAF8F5;
      padding: 14px 26px;
      border-radius: 16px;
      font-size: 26px;
      font-weight: 700;
      box-shadow: 0 8px 20px rgba(24, 24, 27, 0.12);
    }

    .target-pill .num {
      display: inline-flex;
      align-items: center;
      justify-content: center;
      background: #DC2626;
      color: #FFFFFF;
      padding: 4px 14px;
      border-radius: 10px;
      font-variant-numeric: tabular-nums;
      font-size: 28px;
      font-weight: 800;
    }

    .compare-pill {
      flex: 1;
      display: flex;
      align-items: center;
      justify-content: center;
      height: 66px;
      background: #FFFFFF;
      border: 2px solid #E4E0D8;
      border-radius: 16px;
      font-size: 26px;
      font-weight: 700;
      color: #27272A;
      font-variant-numeric: tabular-nums;
      box-shadow: 0 4px 12px rgba(24, 24, 27, 0.04);
    }

    .compare-pill.hit {
      background: #FEF2F2;
      border-color: #DC2626;
      color: #B91C1C;
    }

    /* Grid Stage */
    .stage {
      position: relative;
      width: 936px;
      height: 688px;
      margin-bottom: 34px;
    }

    .grid {
      display: grid;
      grid-template-columns: repeat(4, 1fr);
      grid-template-rows: repeat(4, 1fr);
      gap: 22px;
      width: 100%;
      height: 100%;
    }

    .cell {
      position: relative;
      background: #FFFFFF;
      border: 2.5px solid #D6D1C7;
      border-radius: 22px;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      box-shadow: 0 8px 18px rgba(24, 24, 27, 0.05);
      transform-origin: center center;
    }

    .cell-idx {
      position: absolute;
      top: 12px;
      left: 16px;
      font-size: 18px;
      font-weight: 700;
      color: #A1A1AA;
      font-variant-numeric: tabular-nums;
    }

    .cell-val {
      font-size: 56px;
      font-weight: 800;
      line-height: 1;
      color: #18181B;
      font-variant-numeric: tabular-nums;
      margin-top: 8px;
    }

    .cell-tag {
      position: absolute;
      bottom: 10px;
      font-size: 16px;
      font-weight: 700;
      color: #DC2626;
      opacity: 0;
    }

    .cell.is-mid {
      border-color: #D97706;
      background: #FFFBEB;
      box-shadow: 0 12px 26px rgba(217, 119, 6, 0.18);
    }

    .cell.is-mid .cell-val {
      color: #B45309;
    }

    .cell.is-hit {
      border-color: #DC2626;
      border-width: 4px;
      background: #DC2626;
      box-shadow: 0 18px 40px rgba(220, 38, 38, 0.36);
    }

    .cell.is-hit .cell-idx {
      color: rgba(255, 255, 255, 0.78);
    }

    .cell.is-hit .cell-val {
      color: #FFFFFF;
    }

    .cell.is-hit .cell-tag {
      color: #FEF2F2;
      opacity: 1;
    }

    .cell.is-eliminated {
      background: #EAE6DE;
      border-color: #DCD7CD;
      box-shadow: none;
    }

    .cell.is-eliminated .cell-idx {
      color: #C4C0B8;
    }

    .cell.is-eliminated .cell-val {
      color: #A8A29E;
    }

    /* Floating Pointers */
    .pointer {
      position: absolute;
      top: 0;
      left: 0;
      width: 66px;
      height: 34px;
      margin-left: -33px;
      margin-top: -17px;
      border-radius: 999px;
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 20px;
      font-weight: 800;
      letter-spacing: 0.03em;
      color: #FFFFFF;
      box-shadow: 0 6px 14px rgba(0, 0, 0, 0.18);
      pointer-events: none;
      z-index: 10;
    }

    .ptr-lo {
      background: #2563EB;
    }

    .ptr-mid {
      background: #D97706;
    }

    .ptr-hi {
      background: #0D9488;
    }

    /* 1D Strip Overview */
    .strip-card {
      background: #FFFFFF;
      border: 2px solid #E4E0D8;
      border-radius: 20px;
      padding: 20px 24px 22px;
      margin-bottom: 30px;
      box-shadow: 0 4px 12px rgba(24, 24, 27, 0.04);
    }

    .strip-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 14px;
      font-size: 21px;
      font-weight: 700;
      color: #52525B;
    }

    .strip-legend {
      display: flex;
      gap: 18px;
      font-size: 19px;
      font-weight: 700;
    }

    .dot {
      display: inline-block;
      width: 12px;
      height: 12px;
      border-radius: 50%;
      margin-right: 6px;
      vertical-align: middle;
    }

    .strip-cells {
      display: grid;
      grid-template-columns: repeat(16, 1fr);
      gap: 6px;
    }

    .strip-cell {
      height: 44px;
      border-radius: 8px;
      background: #F4F1EA;
      border: 1.5px solid #D6D1C7;
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 18px;
      font-weight: 700;
      color: #18181B;
      font-variant-numeric: tabular-nums;
    }

    .strip-cell.active {
      background: #FFFFFF;
      border-color: #71717A;
    }

    .strip-cell.mid {
      background: #FEF3C7;
      border-color: #D97706;
      color: #B45309;
    }

    .strip-cell.hit {
      background: #DC2626;
      border-color: #DC2626;
      color: #FFFFFF;
    }

    .strip-cell.dead {
      background: #E7E4DC;
      border-color: #E7E4DC;
      color: #B8B2A6;
    }

    /* Bottom Step Bar */
    .footer {
      margin-top: auto;
      display: flex;
      align-items: center;
      justify-content: space-between;
      background: #18181B;
      color: #FAF8F5;
      padding: 24px 34px;
      border-radius: 22px;
      box-shadow: 0 12px 28px rgba(24, 24, 27, 0.14);
    }

    .step-text {
      font-size: 38px;
      font-weight: 800;
      letter-spacing: 0.02em;
      font-variant-numeric: tabular-nums;
    }

    .step-sub {
      font-size: 22px;
      font-weight: 600;
      color: #A1A1AA;
      margin-top: 4px;
    }

    .step-dots {
      display: flex;
      align-items: center;
      gap: 14px;
    }

    .step-dot {
      width: 44px;
      height: 44px;
      border-radius: 50%;
      background: #27272A;
      color: #71717A;
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 22px;
      font-weight: 800;
      border: 2px solid #3F3F46;
    }

    .step-dot.done {
      background: #3F3F46;
      color: #E4E4E7;
      border-color: #52525B;
    }

    .step-dot.current {
      background: #DC2626;
      color: #FFFFFF;
      border-color: #F87171;
    }
  </style>
</head>
<body>
  <div class="canvas">
    <header class="header">
      <div class="kicker">03 — 测试 · 结构图解</div>
      <h1 class="title">二分查找</h1>
      <p class="subtitle">每一步<span class="accent">砍掉一半</span></p>
    </header>

    <div class="status-bar">
      <div class="target-pill">
        <span>查找目标</span>
        <span class="num">47</span>
      </div>
      <div class="compare-pill" id="comparePill">16 个有序数字 · 准备开始</div>
    </div>

    <div class="stage" id="stage">
      <div class="grid" id="grid"></div>
      <div class="pointer ptr-lo" id="ptrLo">lo</div>
      <div class="pointer ptr-mid" id="ptrMid">mid</div>
      <div class="pointer ptr-hi" id="ptrHi">hi</div>
    </div>

    <div class="strip-card">
      <div class="strip-header">
        <span id="rangeLabel">候选区间：[0, 15] · 剩余 16 格</span>
        <div class="strip-legend">
          <span><i class="dot" style="background:#2563EB"></i>lo</span>
          <span><i class="dot" style="background:#D97706"></i>mid</span>
          <span><i class="dot" style="background:#0D9488"></i>hi</span>
        </div>
      </div>
      <div class="strip-cells" id="strip"></div>
    </div>

    <footer class="footer">
      <div>
        <div class="step-text" id="stepText">第 1 步</div>
        <div class="step-sub" id="stepSub">取中间元素与目标比较</div>
      </div>
      <div class="step-dots">
        <div class="step-dot" id="dot1">1</div>
        <div class="step-dot" id="dot2">2</div>
        <div class="step-dot" id="dot3">3</div>
        <div class="step-dot" id="dot4">4</div>
      </div>
    </footer>
  </div>

  <script>
    (() => {
      const VALUES = [3, 6, 9, 13, 17, 20, 24, 27, 31, 35, 39, 43, 47, 52, 56, 61];
      const TARGET = 47;

      const gridEl = document.getElementById('grid');
      const stripEl = document.getElementById('strip');
      const comparePill = document.getElementById('comparePill');
      const rangeLabel = document.getElementById('rangeLabel');
      const stepText = document.getElementById('stepText');
      const stepSub = document.getElementById('stepSub');
      const ptrLo = document.getElementById('ptrLo');
      const ptrMid = document.getElementById('ptrMid');
      const ptrHi = document.getElementById('ptrHi');
      const dots = [
        document.getElementById('dot1'),
        document.getElementById('dot2'),
        document.getElementById('dot3'),
        document.getElementById('dot4')
      ];

      const cells = [];
      const stripCells = [];

      VALUES.forEach((val, idx) => {
        const cell = document.createElement('div');
        cell.className = 'cell';
        cell.innerHTML = `
          <span class="cell-idx">[${idx}]</span>
          <span class="cell-val">${val}</span>
          <span class="cell-tag">命中目标</span>
        `;
        gridEl.appendChild(cell);
        cells.push(cell);

        const sCell = document.createElement('div');
        sCell.className = 'strip-cell active';
        sCell.textContent = val;
        stripEl.appendChild(sCell);
        stripCells.push(sCell);
      });

      // Precompute exact cell top-center anchor coordinates in 936x688 stage
      // 4 cols, 4 rows, gap = 22px
      // cellW = (936 - 3 * 22) / 4 = 217.5
      // cellH = (688 - 3 * 22) / 4 = 155.5
      const CELL_W = (936 - 3 * 22) / 4;
      const CELL_H = (688 - 3 * 22) / 4;
      const GAP = 22;

      function cellAnchor(idx) {
        const col = idx % 4;
        const row = Math.floor(idx / 4);
        return {
          x: col * (CELL_W + GAP) + CELL_W / 2,
          y: row * (CELL_H + GAP) + 4
        };
      }

      function clamp01(v) {
        return Math.max(0, Math.min(1, v));
      }

      function easeInOutCubic(x) {
        return x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;
      }

      function lerp(a, b, t) {
        return a + (b - a) * t;
      }

      // Deterministic timeline (DUR = 9s)
      // Step 1: 0.8 -> 2.8 (lo=0, hi=15, mid=7, val=27 < 47 -> discard 0..7)
      // Step 2: 2.8 -> 4.8 (lo=8, hi=15, mid=11, val=43 < 47 -> discard 8..11)
      // Step 3: 4.8 -> 6.8 (lo=12, hi=15, mid=13, val=52 > 47 -> discard 13..15)
      // Step 4: 6.8 -> 9.0 (lo=12, hi=12, mid=12, val=47 == 47 -> HIT!)
      const STEPS = [
        {
          n: 1,
          start: 0.8,
          cutStart: 1.45,
          cutEnd: 2.25,
          end: 2.8,
          lo: 0,
          hi: 15,
          mid: 7,
          nextLo: 8,
          nextHi: 15,
          compare: 'mid[7] = 27 < 47 · 砍掉左半边',
          sub: '27 小于 47，排除索引 0 ~ 7',
          elimFrom: 0,
          elimTo: 7
        },
        {
          n: 2,
          start: 2.8,
          cutStart: 3.45,
          cutEnd: 4.25,
          end: 4.8,
          lo: 8,
          hi: 15,
          mid: 11,
          nextLo: 12,
          nextHi: 15,
          compare: 'mid[11] = 43 < 47 · 砍掉左半边',
          sub: '43 小于 47，排除索引 8 ~ 11',
          elimFrom: 8,
          elimTo: 11
        },
        {
          n: 3,
          start: 4.8,
          cutStart: 5.45,
          cutEnd: 6.25,
          end: 6.8,
          lo: 12,
          hi: 15,
          mid: 13,
          nextLo: 12,
          nextHi: 12,
          compare: 'mid[13] = 52 > 47 · 砍掉右半边',
          sub: '52 大于 47，排除索引 13 ~ 15',
          elimFrom: 13,
          elimTo: 15
        },
        {
          n: 4,
          start: 6.8,
          cutStart: 7.25,
          cutEnd: 7.9,
          end: 9.0,
          lo: 12,
          hi: 12,
          mid: 12,
          nextLo: 12,
          nextHi: 12,
          compare: 'mid[12] = 47 == 47 · 命中目标！',
          sub: '第 4 步精准命中 47',
          elimFrom: -1,
          elimTo: -1
        }
      ];

      function computePointerTargets(loIdx, midIdx, hiIdx, showMid) {
        // Group pointers sharing the same cell so badges never overlap
        const entries = [
          { key: 'lo', idx: loIdx, visible: true },
          { key: 'mid', idx: midIdx, visible: showMid },
          { key: 'hi', idx: hiIdx, visible: true }
        ];
        const byCell = new Map();
        for (const e of entries) {
          if (!e.visible) continue;
          const k = Math.round(e.idx * 100);
          if (!byCell.has(k)) byCell.set(k, []);
          byCell.get(k).push(e.key);
        }

        const result = {};
        for (const e of entries) {
          const anchor = cellAnchor(e.idx);
          const group = byCell.get(Math.round(e.idx * 100)) || [e.key];
          const posInGroup = group.indexOf(e.key);
          const count = group.length;
          const spacing = 68;
          const offset = (posInGroup - (count - 1) / 2) * spacing;
          result[e.key] = {
            x: anchor.x + offset,
            y: anchor.y,
            visible: e.visible
          };
        }
        return result;
      }

      function renderState(t) {
        const clampedT = Math.max(0, Math.min(9, t));

        // Determine active step
        let activeStep = STEPS[0];
        for (const s of STEPS) {
          if (clampedT >= s.start) activeStep = s;
        }

        const isIntro = clampedT < STEPS[0].start;
        const introP = easeInOutCubic(clamp01(clampedT / 0.6));

        // Determine eliminated mask, current lo/hi/mid, and hit state
        let eliminated = new Array(16).fill(false);
        let loPos = 0;
        let hiPos = 15;
        let midIdx = 7;
        let showMid = false;
        let isHit = false;
        let hitPulse = 0;

        if (isIntro) {
          loPos = 0;
          hiPos = 15;
          showMid = false;
          comparePill.textContent = '16 个有序数字 · 查找目标 47';
          comparePill.classList.remove('hit');
          stepText.textContent = '第 1 步';
          stepSub.textContent = '确定初始范围 [0, 15]';
          rangeLabel.textContent = '候选区间：[0, 15] · 剩余 16 格';
        } else {
          // Mark previously eliminated cells
          for (const s of STEPS) {
            if (clampedT >= s.end && s.elimFrom >= 0) {
              for (let i = s.elimFrom; i <= s.elimTo; i++) eliminated[i] = true;
            }
          }

          const s = activeStep;
          const cutP = easeInOutCubic(clamp01((clampedT - s.cutStart) / (s.cutEnd - s.cutStart)));

          if (s.n < 4) {
            showMid = clampedT >= s.start + 0.15;
            midIdx = s.mid;
            loPos = lerp(s.lo, s.nextLo, cutP);
            hiPos = lerp(s.hi, s.nextHi, cutP);

            if (clampedT >= s.cutStart + 0.12 && s.elimFrom >= 0) {
              for (let i = s.elimFrom; i <= s.elimTo; i++) eliminated[i] = true;
            }

            const curLo = clampedT >= s.cutEnd ? s.nextLo : s.lo;
            const curHi = clampedT >= s.cutEnd ? s.nextHi : s.hi;
            const rem = curHi - curLo + 1;

            comparePill.textContent = clampedT >= s.start + 0.2 ? s.compare : `检查中点 mid = ${s.mid}`;
            comparePill.classList.remove('hit');
            stepText.textContent = `第 ${s.n} 步`;
            stepSub.textContent = s.sub;
            rangeLabel.textContent = `候选区间：[${curLo}, ${curHi}] · 剩余 ${rem} 格`;
          } else {
            // Step 4: Hit!
            showMid = true;
            midIdx = 12;
            loPos = 12;
            hiPos = 12;
            isHit = clampedT >= s.cutStart;
            const postHit = clamp01((clampedT - s.cutStart) / 0.65);
            hitPulse = isHit ? Math.sin(postHit * Math.PI) * 0.06 : 0;

            comparePill.textContent = s.compare;
            comparePill.classList.toggle('hit', isHit);
            stepText.textContent = '第 4 步';
            stepSub.textContent = s.sub;
            rangeLabel.textContent = '候选区间：[12, 12] · 已锁定 47';
          }
        }

        // Update step dots
        const currentStepNum = isIntro ? 1 : activeStep.n;
        dots.forEach((dot, idx) => {
          const num = idx + 1;
          dot.classList.toggle('current', num === currentStepNum);
          dot.classList.toggle('done', num < currentStepNum);
        });

        // Update 16 grid cells & 1D strip
        for (let i = 0; i < 16; i++) {
          const cell = cells[i];
          const sCell = stripCells[i];
          const isElim = eliminated[i];
          const isMidCell = showMid && i === midIdx && !isHit;
          const isHitCell = isHit && i === 12;

          cell.classList.toggle('is-eliminated', isElim);
          cell.classList.toggle('is-mid', isMidCell);
          cell.classList.toggle('is-hit', isHitCell);

          const scale = isIntro
            ? lerp(0.92, 1, introP)
            : isHitCell
              ? 1.05 + hitPulse
              : isElim
                ? 0.96
                : 1;
          const opacity = isIntro ? introP : isElim ? 0.45 : 1;
          cell.style.transform = `scale(${scale.toFixed(4)})`;
          cell.style.opacity = opacity.toFixed(4);

          sCell.className = 'strip-cell';
          if (isHitCell) sCell.classList.add('hit');
          else if (isMidCell) sCell.classList.add('mid');
          else if (isElim) sCell.classList.add('dead');
          else sCell.classList.add('active');
        }

        // Position pointers smoothly
        // Interpolate coordinates for lo/hi during cut transitions
        let loAnchor, hiAnchor, midAnchor;
        if (!isIntro && activeStep.n < 4) {
          const s = activeStep;
          const cutP = easeInOutCubic(clamp01((clampedT - s.cutStart) / (s.cutEnd - s.cutStart)));
          const startTargets = computePointerTargets(s.lo, s.mid, s.hi, showMid);
          const endTargets = computePointerTargets(s.nextLo, s.mid, s.nextHi, showMid);

          loAnchor = {
            x: lerp(startTargets.lo.x, endTargets.lo.x, cutP),
            y: lerp(startTargets.lo.y, endTargets.lo.y, cutP)
          };
          hiAnchor = {
            x: lerp(startTargets.hi.x, endTargets.hi.x, cutP),
            y: lerp(startTargets.hi.y, endTargets.hi.y, cutP)
          };
          midAnchor = startTargets.mid;
        } else {
          const targets = computePointerTargets(loPos, midIdx, hiPos, showMid);
          loAnchor = targets.lo;
          hiAnchor = targets.hi;
          midAnchor = targets.mid;
        }

        ptrLo.style.transform = `translate3d(${loAnchor.x.toFixed(2)}px, ${loAnchor.y.toFixed(2)}px, 0)`;
        ptrLo.style.opacity = isIntro ? introP.toFixed(3) : '1';

        ptrHi.style.transform = `translate3d(${hiAnchor.x.toFixed(2)}px, ${hiAnchor.y.toFixed(2)}px, 0)`;
        ptrHi.style.opacity = isIntro ? introP.toFixed(3) : '1';

        if (showMid && midAnchor) {
          ptrMid.style.transform = `translate3d(${midAnchor.x.toFixed(2)}px, ${midAnchor.y.toFixed(2)}px, 0)`;
          ptrMid.style.opacity = '1';
        } else {
          ptrMid.style.opacity = '0';
        }
      }

      window.DUR = 9;
      window.seek = async (t) => {
        renderState(t);
      };

      // Initial render at t=0 and mark READY
      renderState(0);
      if (document.fonts && document.fonts.ready) {
        document.fonts.ready.then(() => {
          window.READY = true;
        });
      } else {
        window.READY = true;
      }
    })();
  </script>
</body>
</html>
```
