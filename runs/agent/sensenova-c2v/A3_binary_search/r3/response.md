

改动：大幅提升了 lo/mid/hi 指针的可见度（使用彩色标签+箭头+背景色），确保每帧中三个指针都清晰可辨，同时微调了布局间距。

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
  position: absolute; top: 36px; left: 48px;
  font-size: 22px; color: #8899aa; letter-spacing: 1px;
}
#title {
  position: absolute; top: 68px; left: 48px;
  font-size: 64px; font-weight: 700; color: #fff;
}
#subtitle {
  position: absolute; top: 148px; left: 48px;
  font-size: 30px; color: #aabbcc;
}
#subtitle .red { color: #ff4d4d; font-weight: 600; }
#search-info {
  position: absolute; top: 155px; right: 60px;
  font-size: 28px; color: #7ec8e3; background: rgba(126,200,227,0.1);
  padding: 10px 24px; border-radius: 10px; border: 1px solid rgba(126,200,227,0.3);
}
#search-info b { color: #fff; font-size: 32px; }
#grid {
  position: absolute; top: 230px; left: 50%; transform: translateX(-50%);
  display: grid; grid-template-columns: repeat(4, 220px); gap: 12px;
}
.cell {
  width: 220px; height: 96px;
  display: flex; flex-direction: column; align-items: center; justify-content: center;
  border-radius: 14px;
  background: #1e3040; border: 2px solid #2a4a5e;
  font-size: 44px; font-weight: 700; color: #fff;
  position: relative;
  transition: none;
}
.cell .idx {
  font-size: 14px; font-weight: 400; color: #668899; margin-top: 2px;
}
.cell.gray {
  background: #1a2028; border-color: #222a30; color: #445566; opacity: 0.25;
}
.cell.mid {
  background: #0a3040; border-color: #00e5ff; color: #00e5ff;
  box-shadow: 0 0 24px rgba(0,229,255,0.35);
}
.cell.found {
  background: #0a4020; border-color: #00ff88; color: #00ff88;
  box-shadow: 0 0 36px rgba(0,255,136,0.45);
}
.cell.found::after {
  content: ''; position: absolute; inset: -4px; border-radius: 16px;
  border: 3px solid rgba(0,255,136,0.5);
}
/* Pointer section */
#pointers {
  position: absolute; top: 648px; left: 50%; transform: translateX(-50%);
  width: 922px; height: 140px;
}
.ptr-container {
  position: absolute; width: 220px; text-align: center;
  display: flex; flex-direction: column; align-items: center; gap: 2px;
}
.ptr-arrow {
  width: 0; height: 0;
  border-left: 10px solid transparent;
  border-right: 10px solid transparent;
}
.ptr-arrow.lo { border-bottom: 14px solid #ffab40; }
.ptr-arrow.mid { border-bottom: 14px solid #00e5ff; }
.ptr-arrow.hi { border-bottom: 14px solid #ff4d6d; }
.ptr-label {
  padding: 4px 14px; border-radius: 8px;
  font-size: 22px; font-weight: 700;
  letter-spacing: 0.5px;
}
.ptr-label.lo { background: rgba(255,171,64,0.15); color: #ffab40; border: 1px solid #ffab40; }
.ptr-label.mid { background: rgba(0,229,255,0.12); color: #00e5ff; border: 1px solid #00e5ff; }
.ptr-label.hi { background: rgba(255,77,109,0.12); color: #ff4d6d; border: 1px solid #ff4d6d; }
#step-info {
  position: absolute; top: 810px; left: 50%; transform: translateX(-50%);
  text-align: center; width: 900px;
}
#step-num {
  font-size: 50px; font-weight: 700; color: #fff; margin-bottom: 12px;
}
#step-desc {
  font-size: 30px; color: #aabbcc; line-height: 1.6;
}
#step-desc .hl { color: #00e5ff; font-weight: 600; }
#step-desc .red { color: #ff4d6d; font-weight: 600; }
#step-desc .green { color: #00ff88; font-weight: 600; }
#formula-box {
  position: absolute; top: 960px; left: 50%; transform: translateX(-50%);
  background: rgba(30,48,64,0.8); border: 1px solid #2a4a5e;
  border-radius: 14px; padding: 18px 36px;
  font-size: 26px; color: #99bbcc; font-family: "Courier New", monospace;
}
#formula-box .op { color: #ffab40; font-weight: 700; }
#formula-box .res { color: #00e5ff; font-weight: 700; }
#formula-box .target { color: #ff4d6d; font-weight: 700; }
#formula-box .hit { color: #00ff88; font-weight: 700; }
#legend {
  position: absolute; bottom: 46px; left: 50%; transform: translateX(-50%);
  display: flex; gap: 30px; font-size: 22px; color: #8899aa;
}
.legend-item { display: flex; align-items: center; gap: 8px; }
.legend-dot { width: 16px; height: 16px; border-radius: 50%; }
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

<div id="pointers">
  <div class="ptr-container" id="ptr-lo" style="opacity:0;"><div class="ptr-arrow lo"></div><div class="ptr-label lo"></div></div>
  <div class="ptr-container" id="ptr-mid" style="opacity:0;"><div class="ptr-arrow mid"></div><div class="ptr-label mid"></div></div>
  <div class="ptr-container" id="ptr-hi" style="opacity:0;"><div class="ptr-arrow hi"></div><div class="ptr-label hi"></div></div>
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
  cell.innerHTML = DATA[i] + '<div class="idx">[' + i + ']</div>';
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
const PITCH = 232;

function getX(idx) { return idx * PITCH; }

function resetAll() {
  for (let i = 0; i < N; i++) {
    const c = document.getElementById('cell-' + i);
    c.className = 'cell';
    c.style.transform = '';
  }
  const pl = document.getElementById('ptr-lo');
  const pm = document.getElementById('ptr-mid');
  const ph = document.getElementById('ptr-hi');
  [pl, pm, ph].forEach(p => { p.style.opacity = '0'; p.style.left = '0px'; });
  document.getElementById('step-num').textContent = '';
  document.getElementById('step-desc').innerHTML = '';
  document.getElementById('formula-box').innerHTML = '';
}

function showPtr(el, idx, label) {
  el.style.opacity = '1';
  el.style.left = getX(idx) + 'px';
  el.querySelector('.ptr-label').textContent = label;
}

window.seek = async (t) => {
  resetAll();

  if (t < START) {
    showPtr(document.getElementById('ptr-lo'), 0, 'lo = 0');
    showPtr(document.getElementById('ptr-hi'), 15, 'hi = 15');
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

  // Always show lo and hi pointers
  showPtr(document.getElementById('ptr-lo'), si.lo, 'lo = ' + si.lo);
  showPtr(document.getElementById('ptr-hi'), si.hi, 'hi = ' + si.hi);

  // Show mid pointer after brief delay
  if (timeInStep > 0.1) {
    showPtr(document.getElementById('ptr-mid'), si.mid, 'mid = ' + si.mid);
  }

  // Apply cumulative gray from all previous steps
  for (let s = 0; s < currentStep; s++) {
    stepInfo[s].grayIdx.forEach(idx => {
      document.getElementById('cell-' + idx).classList.add('gray');
    });
  }

  // Mid cell highlight
  if (timeInStep > 0.1) {
    const midCell = document.getElementById('cell-' + si.mid);
    if (isLast) {
      if (timeInStep > 0.5) {
        midCell.classList.add('found');
      } else {
        midCell.classList.add('mid');
      }
    } else {
      midCell.classList.add('mid');
    }
  }

  // Gray out excluded half
  if (!isLast && timeInStep > 0.8) {
    si.grayIdx.forEach((idx, j) => {
      const delay = j * 0.03;
      if (timeInStep > 0.8 + delay) {
        document.getElementById('cell-' + idx).classList.add('gray');
      }
    });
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