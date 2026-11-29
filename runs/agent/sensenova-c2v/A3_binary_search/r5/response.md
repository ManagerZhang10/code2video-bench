

改动：修复了 `si.lo === si.mid && si.mid === si.hi` 时使用 `.badge:first-child` 选择器导致的 null 错误——改用直接创建并 append 三个小标签；同时增强 `.cell.gray` 的 CSS 覆盖力确保灰掉后不再有 mid 高亮残留。

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<style>
* { margin: 0; padding: 0; box-sizing: border-box; }
body {
  width: 1080px; height: 1440px; overflow: hidden;
  background: #0f1923;
  font-family: -apple-system, "PingFang SC", "Microsoft YaHei", sans-serif;
  color: #e0e0e0;
}
#label {
  position: absolute; top: 30px; left: 48px;
  font-size: 22px; color: #8899aa; letter-spacing: 1px;
}
#title {
  position: absolute; top: 60px; left: 48px;
  font-size: 62px; font-weight: 700; color: #fff;
}
#subtitle {
  position: absolute; top: 138px; left: 48px;
  font-size: 30px; color: #aabbcc;
}
#subtitle .red { color: #ff4d4d; font-weight: 600; }
#search-info {
  position: absolute; top: 145px; right: 60px;
  font-size: 28px; color: #7ec8e3; background: rgba(126,200,227,0.1);
  padding: 10px 24px; border-radius: 10px; border: 1px solid rgba(126,200,227,0.3);
}
#search-info b { color: #fff; font-size: 32px; }

#grid {
  position: absolute; top: 210px; left: 50%; transform: translateX(-50%);
  display: grid; grid-template-columns: repeat(4, 210px); gap: 14px;
}
.cell {
  width: 210px; height: 110px;
  display: flex; flex-direction: column; align-items: center; justify-content: center;
  border-radius: 14px;
  background: #1e3040; border: 2px solid #2a4a5e;
  font-size: 42px; font-weight: 700; color: #fff;
  position: relative;
}
.cell .idx {
  font-size: 14px; font-weight: 400; color: #668899; margin-top: 2px;
}
.cell.gray {
  background: #1a2028 !important; border-color: #222a30 !important;
  color: #445566 !important; opacity: 0.3 !important;
  box-shadow: none !important;
}
.cell.mid {
  background: #0a3040; border-color: #00e5ff; color: #00e5ff;
  box-shadow: 0 0 20px rgba(0,229,255,0.4);
}
.cell.found {
  background: #0a4020; border-color: #00ff88; color: #00ff88;
  box-shadow: 0 0 30px rgba(0,255,136,0.5);
}
/* Pointer badges inside cells */
.badge {
  position: absolute; bottom: -22px; left: 50%; transform: translateX(-50%);
  font-size: 18px; font-weight: 700; padding: 2px 10px; border-radius: 6px;
  white-space: nowrap;
}
.badge.lo { background: #ffab40; color: #1a1a1a; }
.badge.mid { background: #00e5ff; color: #0a2030; }
.badge.hi { background: #ff4d6d; color: #fff; }
.badge.group { font-size: 14px; padding: 2px 8px; }
.badge.group.lo { background: #ffab40; color: #1a1a1a; }
.badge.group.mid { background: #00e5ff; color: #0a2030; }
.badge.group.hi { background: #ff4d6d; color: #fff; }
.badge.combined {
  background: linear-gradient(135deg, #ffab40, #00e5ff 50%, #ff4d6d);
  color: #fff; font-size: 14px; padding: 2px 10px;
}
/* Pointer arrow above cell */
.ptr-arrow {
  position: absolute; top: -24px; left: 50%; transform: translateX(-50%);
  font-size: 20px; font-weight: 700;
}
.ptr-arrow.lo { color: #ffab40; }
.ptr-arrow.mid { color: #00e5ff; }
.ptr-arrow.hi { color: #ff4d6d; }
.ptr-arrow.found { color: #00ff88; }

/* Pointer status bar */
#ptr-bar {
  position: absolute; top: 700px; left: 50%; transform: translateX(-50%);
  display: flex; gap: 24px; align-items: center;
  background: rgba(30,48,64,0.9); border: 1px solid #2a4a5e;
  border-radius: 14px; padding: 16px 32px;
}
.ptr-item {
  display: flex; align-items: center; gap: 10px;
  font-size: 28px; font-weight: 600;
}
.ptr-item .dot { width: 14px; height: 14px; border-radius: 50%; }
.ptr-item .dot.lo { background: #ffab40; }
.ptr-item .dot.mid { background: #00e5ff; }
.ptr-item .dot.hi { background: #ff4d6d; }
.ptr-item.lo { color: #ffab40; }
.ptr-item.mid { color: #00e5ff; }
.ptr-item.hi { color: #ff4d6d; }

#step-info {
  position: absolute; top: 790px; left: 50%; transform: translateX(-50%);
  text-align: center; width: 900px;
}
#step-num {
  font-size: 52px; font-weight: 700; color: #fff; margin-bottom: 14px;
}
#step-desc {
  font-size: 30px; color: #aabbcc; line-height: 1.6;
}
#step-desc .hl { color: #00e5ff; font-weight: 600; }
#step-desc .red { color: #ff4d6d; font-weight: 600; }
#step-desc .green { color: #00ff88; font-weight: 600; }

#formula-box {
  position: absolute; top: 920px; left: 50%; transform: translateX(-50%);
  background: rgba(30,48,64,0.8); border: 1px solid #2a4a5e;
  border-radius: 14px; padding: 18px 32px;
  font-size: 24px; color: #99bbcc; font-family: "Courier New", monospace;
  text-align: center;
}
#formula-box .op { color: #ffab40; font-weight: 700; }
#formula-box .res { color: #00e5ff; font-weight: 700; }
#formula-box .target { color: #ff4d6d; font-weight: 700; }
#formula-box .hit { color: #00ff88; font-weight: 700; }

#legend {
  position: absolute; bottom: 40px; left: 50%; transform: translateX(-50%);
  display: flex; gap: 28px; font-size: 22px; color: #8899aa;
}
.legend-item { display: flex; align-items: center; gap: 8px; }
.legend-dot { width: 14px; height: 14px; border-radius: 50%; }
.legend-dot.lo { background: #ffab40; }
.legend-dot.mid { background: #00e5ff; }
.legend-dot.hi { background: #ff4d6d; }
.legend-dot.gray { background: #445566; }
.legend-dot.found { background: #00ff88; }
</style>
</head>
<body>
<div id="label">03 — 测试 · 结构图解</div>
<div id="title">二分查找</div>
<div id="subtitle">每一步<span class="red">砍掉一半</span></div>
<div id="search-info">目标：查找 <b>47</b></div>

<div id="grid"></div>

<div id="ptr-bar">
  <div class="ptr-item lo"><div class="dot lo"></div><span id="ptr-lo-text">lo = 0</span></div>
  <div class="ptr-item mid"><div class="dot mid"></div><span id="ptr-mid-text">mid = -</span></div>
  <div class="ptr-item hi"><div class="dot hi"></div><span id="ptr-hi-text">hi = 15</span></div>
</div>

<div id="step-info">
  <div id="step-num"></div>
  <div id="step-desc"></div>
</div>

<div id="formula-box"></div>

<div id="legend">
  <div class="legend-item"><div class="legend-dot lo"></div><span>lo</span></div>
  <div class="legend-item"><div class="legend-dot mid"></div><span>mid</span></div>
  <div class="legend-item"><div class="legend-dot hi"></div><span>hi</span></div>
  <div class="legend-item"><div class="legend-dot gray"></div><span>排除</span></div>
  <div class="legend-item"><div class="legend-dot found"></div><span>命中</span></div>
</div>

<script>
const DATA = [3, 7, 11, 15, 19, 23, 28, 32, 37, 42, 47, 50, 53, 56, 59, 61];
const TARGET = 47;
const N = 16;

const grid = document.getElementById('grid');
for (let i = 0; i < N; i++) {
  const cell = document.createElement('div');
  cell.className = 'cell';
  cell.id = 'cell-' + i;
  cell.innerHTML = '<span>' + DATA[i] + '</span><span class="idx">[' + i + ']</span>';
  grid.appendChild(cell);
}

const stepInfo = [];
(function() {
  let lo = 0, hi = 15;
  while (lo <= hi) {
    const sLo = lo, sHi = hi;
    const mid = Math.floor((sLo + sHi) / 2);
    const val = DATA[mid];
    let comparison, grayIdx = [];
    if (val === TARGET) {
      comparison = 'eq';
    } else if (val < TARGET) {
      comparison = 'less';
      for (let i = sLo; i <= mid; i++) grayIdx.push(i);
      lo = mid + 1;
    } else {
      comparison = 'greater';
      for (let i = mid; i <= sHi; i++) grayIdx.push(i);
      hi = mid - 1;
    }
    stepInfo.push({ lo: sLo, hi: sHi, mid, val, comparison, grayIdx });
    if (comparison === 'eq') break;
  }
})();

const START = 0.3;
const STEP_DUR = 2.1;

function resetAll() {
  for (let i = 0; i < N; i++) {
    const c = document.getElementById('cell-' + i);
    c.className = 'cell';
    c.innerHTML = '<span>' + DATA[i] + '</span><span class="idx">[' + i + ']</span>';
  }
  document.getElementById('ptr-lo-text').textContent = 'lo = -';
  document.getElementById('ptr-mid-text').textContent = 'mid = -';
  document.getElementById('ptr-hi-text').textContent = 'hi = -';
  document.getElementById('step-num').textContent = '';
  document.getElementById('step-desc').innerHTML = '';
  document.getElementById('formula-box').innerHTML = '';
}

function addBadge(cellEl, type, text) {
  const badge = document.createElement('div');
  badge.className = 'badge ' + type;
  badge.textContent = text;
  cellEl.appendChild(badge);
}

function addArrow(cellEl, type, text) {
  const arrow = document.createElement('div');
  arrow.className = 'ptr-arrow ' + type;
  arrow.textContent = '▼ ' + text;
  cellEl.appendChild(arrow);
}

window.seek = async (t) => {
  resetAll();

  if (t < START) {
    document.getElementById('step-desc').innerHTML = '准备开始查找 <span class="hl">47</span>...';
    document.getElementById('formula-box').innerHTML = '二分查找：在有序数组中用 <span class="op">O(log n)</span> 时间定位目标值';
    return;
  }

  const elapsed = t - START;
  const currentStep = Math.min(Math.floor(elapsed / STEP_DUR), stepInfo.length - 1);
  const timeInStep = elapsed - currentStep * STEP_DUR;
  const si = stepInfo[currentStep];
  const isLast = (currentStep === stepInfo.length - 1);

  document.getElementById('step-num').textContent = '第 ' + (currentStep + 1) + ' 步';

  // Update pointer bar
  document.getElementById('ptr-lo-text').textContent = 'lo = ' + si.lo;
  document.getElementById('ptr-hi-text').textContent = 'hi = ' + si.hi;
  if (timeInStep > 0.1) {
    document.getElementById('ptr-mid-text').textContent = 'mid = ' + si.mid;
  }

  // Apply cumulative gray from all previous steps
  for (let s = 0; s < currentStep; s++) {
    stepInfo[s].grayIdx.forEach(idx => {
      document.getElementById('cell-' + idx).classList.add('gray');
    });
  }

  // Gray out excluded half in current step
  if (!isLast && timeInStep > 0.8) {
    si.grayIdx.forEach((idx, j) => {
      const delay = j * 0.03;
      if (timeInStep > 0.8 + delay) {
        document.getElementById('cell-' + idx).classList.add('gray');
      }
    });
  }

  // Mid cell highlight
  if (timeInStep > 0.1) {
    const midCell = document.getElementById('cell-' + si.mid);
    if (isLast) {
      if (timeInStep > 0.6) {
        midCell.classList.add('found');
        addArrow(midCell, 'found', '命中!');
      } else {
        midCell.classList.add('mid');
      }
    } else {
      if (!midCell.classList.contains('gray')) {
        midCell.classList.add('mid');
      }
    }
  }

  // Add pointer badges on cells
  if (timeInStep > 0.1) {
    const loCell = document.getElementById('cell-' + si.lo);
    const midCell = document.getElementById('cell-' + si.mid);
    const hiCell = document.getElementById('cell-' + si.hi);

    if (si.lo === si.mid && si.mid === si.hi) {
      // All three pointers on same cell
      const b = document.createElement('div');
      b.className = 'badge combined';
      b.textContent = 'lo · mid · hi';
      loCell.appendChild(b);
    } else if (si.lo === si.mid) {
      if (!loCell.classList.contains('gray')) {
        addArrow(loCell, 'lo', 'lo');
        addArrow(loCell, 'mid', 'mid');
      }
      if (!hiCell.classList.contains('gray') && si.hi !== si.lo) {
        addArrow(hiCell, 'hi', 'hi');
      }
    } else if (si.mid === si.hi) {
      if (!loCell.classList.contains('gray')) {
        addArrow(loCell, 'lo', 'lo');
      }
      if (!midCell.classList.contains('gray')) {
        addArrow(midCell, 'mid', 'mid');
        addArrow(midCell, 'hi', 'hi');
      }
    } else {
      // All three different
      if (!loCell.classList.contains('gray')) {
        addArrow(loCell, 'lo', 'lo');
      }
      if (!midCell.classList.contains('gray')) {
        addArrow(midCell, 'mid', 'mid');
      }
      if (!hiCell.classList.contains('gray')) {
        addArrow(hiCell, 'hi', 'hi');
      }
    }
  }

  // Description
  if (timeInStep > 0.35) {
    const descEl = document.getElementById('step-desc');
    if (isLast) {
      descEl.innerHTML = 'arr[mid] = <span class="hl">' + si.val + '</span> = <span class="red">' + TARGET + '</span> → <span class="green">命中！✓</span>';
    } else if (si.comparison === 'less') {
      descEl.innerHTML = 'arr[mid] = <span class="hl">' + si.val + '</span> < <span class="red">' + TARGET + '</span> → 排除<span class="red">左半部分</span>';
    } else {
      descEl.innerHTML = 'arr[mid] = <span class="hl">' + si.val + '</span> > <span class="red">' + TARGET + '</span> → 排除<span class="red">右半部分</span>';
    }
  }

  // Formula box
  const fBox = document.getElementById('formula-box');
  if (timeInStep > 0.1) {
    const mid = si.mid;
    if (isLast) {
      fBox.innerHTML = 'mid = ⌊(' + si.lo + ' + ' + si.hi + ') / 2⌋ = <span class="res">' + mid + '</span>　arr[' + mid + '] = <span class="hit">' + si.val + '</span> <span class="hit">== ' + TARGET + '</span> ✓';
    } else if (si.comparison === 'less') {
      fBox.innerHTML = 'mid = ⌊(' + si.lo + ' + ' + si.hi + ') / 2⌋ = <span class="res">' + mid + '</span>　arr[' + mid + '] = <span class="op">' + si.val + '</span> <span class="op">&lt;</span> <span class="target">' + TARGET + '</span>　→ lo = ' + (mid + 1);
    } else {
      fBox.innerHTML = 'mid = ⌊(' + si.lo + ' + ' + si.hi + ') / 2⌋ = <span class="res">' + mid + '</span>　arr[' + mid + '] = <span class="op">' + si.val + '</span> <span class="op">&gt;</span> <span class="target">' + TARGET + '</span>　→ hi = ' + (mid - 1);
    }
  }
};

window.DUR = 9;
window.seek(0);
window.READY = true;
</script>
</body>
</html>
```