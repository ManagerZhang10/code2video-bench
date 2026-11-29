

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
  display: flex; flex-direction: column; align-items: center;
}
#label {
  position: absolute; top: 36px; left: 48px;
  font-size: 22px; color: #8899aa; letter-spacing: 1px;
}
#title {
  position: absolute; top: 70px; left: 48px;
  font-size: 64px; font-weight: 700; color: #fff;
}
#subtitle {
  position: absolute; top: 150px; left: 48px;
  font-size: 30px; color: #aabbcc;
}
#subtitle .red { color: #ff4d4d; font-weight: 600; }
#search-info {
  position: absolute; top: 200px; right: 48px;
  font-size: 26px; color: #7ec8e3; background: rgba(126,200,227,0.1);
  padding: 8px 20px; border-radius: 8px; border: 1px solid rgba(126,200,227,0.3);
}
#grid {
  position: absolute; top: 280px; left: 50%; transform: translateX(-50%);
  display: grid; grid-template-columns: repeat(4, 1fr); gap: 14px;
  width: 940px;
}
.cell {
  width: 220px; height: 100px;
  display: flex; flex-direction: column; align-items: center; justify-content: center;
  border-radius: 14px;
  background: #1e3040; border: 2px solid #2a4a5e;
  font-size: 42px; font-weight: 700; color: #fff;
  position: relative; transition: none;
}
.cell .idx {
  font-size: 14px; font-weight: 400; color: #668899; margin-top: 2px;
}
.cell.gray {
  background: #1a2028; border-color: #222a30; color: #445566; opacity: 0.4;
}
.cell.mid {
  background: #1a3a4a; border-color: #00e5ff; color: #00e5ff;
  box-shadow: 0 0 20px rgba(0,229,255,0.3);
}
.cell.found {
  background: #1a4a2a; border-color: #00ff88; color: #00ff88;
  box-shadow: 0 0 30px rgba(0,255,136,0.4);
  transform: scale(1.08);
}
.pointer-row {
  position: relative; width: 940px; height: 70px;
  margin-top: 10px;
}
.pointer {
  position: absolute; top: 0; width: 220px; text-align: center;
  font-size: 20px; font-weight: 700; transition: none;
}
.pointer .arrow {
  font-size: 26px; line-height: 1;
}
.pointer.lo { color: #ffab40; }
.pointer.mid-p { color: #00e5ff; }
.pointer.hi { color: #ff4d6d; }

#step-info {
  position: absolute; bottom: 280px; left: 50%; transform: translateX(-50%);
  text-align: center; width: 940px;
}
#step-num {
  font-size: 38px; font-weight: 700; color: #fff; margin-bottom: 8px;
}
#step-desc {
  font-size: 24px; color: #8899aa; line-height: 1.6;
}
#step-desc .hl { color: #00e5ff; font-weight: 600; }
#step-desc .red { color: #ff4d6d; font-weight: 600; }
#step-desc .green { color: #00ff88; font-weight: 600; }

#legend {
  position: absolute; bottom: 50px; left: 50%; transform: translateX(-50%);
  display: flex; gap: 40px; font-size: 20px;
}
.legend-item { display: flex; align-items: center; gap: 8px; }
.legend-dot {
  width: 16px; height: 16px; border-radius: 50%;
}
.legend-dot.lo { background: #ffab40; }
.legend-dot.mid { background: #00e5ff; }
.legend-dot.hi { background: #ff4d6d; }
.legend-dot.gray { background: #445566; }
.legend-dot.found { background: #00ff88; }
</style>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.12.5/dist/gsap.min.js"></script>
</head>
<body>
<div id="label">03 — 测试 · 结构图解</div>
<div id="title">二分查找</div>
<div id="subtitle">每一步<span class="red">砍掉一半</span></div>
<div id="search-info">目标：查找 <b>47</b></div>

<div id="grid"></div>
<div id="pointer-area" style="position:absolute;top:710px;left:50%;transform:translateX(-50%);">
  <div class="pointer-row" id="prow-lo">
    <div class="pointer lo" id="ptr-lo"></div>
  </div>
</div>

<div id="step-info">
  <div id="step-num"></div>
  <div id="step-desc"></div>
</div>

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

// Build grid
const grid = document.getElementById('grid');
for (let i = 0; i < N; i++) {
  const cell = document.createElement('div');
  cell.className = 'cell';
  cell.id = 'cell-' + i;
  cell.innerHTML = DATA[i] + '<div class="idx">[' + i + ']</div>';
  grid.appendChild(cell);
}

// Pointer overlays
const pointerArea = document.getElementById('pointer-area');
function makePointer(cls, id) {
  const row = document.createElement('div');
  row.className = 'pointer-row';
  row.style.marginTop = '0';
  row.style.position = 'absolute';
  row.style.top = cls === 'lo' ? '0px' : cls === 'mid-p' ? '24px' : '48px';
  row.style.width = '940px';
  row.style.height = '24px';
  const p = document.createElement('div');
  p.className = 'pointer ' + cls;
  p.id = id;
  p.innerHTML = '';
  row.appendChild(p);
  pointerArea.appendChild(row);
}
makePointer('lo', 'ptr-lo');
makePointer('mid-p', 'ptr-mid');
makePointer('hi', 'ptr-hi');
pointerArea.style.height = '80px';
pointerArea.style.overflow = 'visible';

// Precompute steps
const steps = [];
let lo = 0, hi = 15;
let stepNum = 0;
let graySet = new Set();

while (lo <= hi) {
  stepNum++;
  const mid = Math.floor((lo + hi) / 2);
  const val = DATA[mid];
  let comparison;
  let newGray = [];
  if (val === TARGET) {
    comparison = 'eq';
  } else if (val < TARGET) {
    comparison = 'less';
    for (let i = lo; i <= mid; i++) newGray.push(i);
    lo = mid + 1;
  } else {
    comparison = 'greater';
    for (let i = mid; i <= hi; i++) newGray.push(i);
    hi = mid - 1;
  }
  steps.push({ step: stepNum, lo: steps.length > 0 ? (comparison === 'less' ? mid + 1 : comparison === 'greater' ? lo : lo) : lo,
    loStart: steps.length === 0 ? 0 : (stepNum === 2 ? 8 : stepNum === 3 ? 8 : 10),
    mid, hi: hi, val, comparison, newGray });
  // Recalculate lo/hi for next step start
  if (comparison === 'less') {
    lo = mid + 1;
  } else if (comparison === 'greater') {
    hi = mid - 1;
  } else {
    break;
  }
}

// Recalculate proper lo/hi for display at each step
const stepInfo = [];
let _lo = 0, _hi = 15;
for (let s = 0; s < steps.length; s++) {
  const mid = Math.floor((_lo + _hi) / 2);
  const val = DATA[mid];
  stepInfo.push({ lo: _lo, mid, hi: _hi, val, stepNum: s + 1 });
  if (val === TARGET) break;
  else if (val < TARGET) _lo = mid + 1;
  else _hi = mid - 1;
}

// Build GSAP timeline
window.DUR = 9;
const tl = gsap.timeline({ paused: true });

// Track cumulative gray
const allGray = [];
let cumulativeGray = [];
for (let s = 0; s < stepInfo.length; s++) {
  const si = stepInfo[s];
  const { val } = si;
  let newG = [];
  if (val < TARGET) newG = Array.from({length: si.mid - si.lo + 1}, (_, i) => si.lo + i);
  else if (val > TARGET) newG = Array.from({length: si.hi - si.mid + 1}, (_, i) => si.mid + i);
  allGray.push(newG);
}

// Animation for each step
const STEP_DUR = 2.0;
const START = 0.4;

for (let s = 0; s < stepInfo.length; s++) {
  const si = stepInfo[s];
  const t0 = START + s * STEP_DUR;

  // Show step number and description
  tl.call(() => {
    document.getElementById('step-num').textContent = '第 ' + si.stepNum + ' 步';
    const cells = document.querySelectorAll('.cell');
    // Reset non-gray cells
    cells.forEach((c, i) => {
      if (!graySet.has(i) && s > 0) {
        c.classList.remove('mid');
        c.classList.remove('found');
      }
    });
  }, null, t0);

  tl.set('#step-num', { opacity: 1 }, t0);

  // Animate pointers to positions
  const loX = si.lo * 234;
  const midX = si.mid * 234;
  const hiX = si.hi * 234;

  tl.to('#ptr-lo', { left: loX + 'px', width: '220px', duration: 0.3, ease: 'power2.out' }, t0 + 0.1);
  tl.set('#ptr-lo', { innerHTML: '↓ lo=' + si.lo }, t0 + 0.1);

  tl.to('#ptr-mid', { left: midX + 'px', width: '220px', duration: 0.3, ease: 'power2.out' }, t0 + 0.3);
  tl.set('#ptr-mid', { innerHTML: '↓ mid=' + si.mid }, t0 + 0.3);

  tl.to('#ptr-hi', { left: hiX + 'px', width: '220px', duration: 0.3, ease: 'power2.out' }, t0 + 0.1);
  tl.set('#ptr-hi', { innerHTML: '↓ hi=' + si.hi }, t0 + 0.1);

  // Highlight mid cell
  tl.to('#cell-' + si.mid, { duration: 0.3 }, t0 + 0.4);

  // Gray out cells
  const grayCells = allGray[s];
  if (grayCells.length > 0) {
    grayCells.forEach((idx, j) => {
      tl.to('#cell-' + idx, { opacity: 0.35, color: '#445566', duration: 0.4, ease: 'power1.out' }, t0 + 1.0 + j * 0.03);
    });
  }

  // Description
  const midVal = DATA[si.mid];
  let desc = '';
  if (s < stepInfo.length - 1) {
    if (midVal < TARGET) {
      desc = 'arr[mid] = <span class="hl">' + midVal + '</span> < <span class="red">' + TARGET + '</span> → 排除<span class="red">左半部分</span>';
    } else {
      desc = 'arr[mid] = <span class="hl">' + midVal + '</span> > <span class="red">' + TARGET + '</span> → 排除<span class="red">右半部分</span>';
    }
  } else {
    desc = 'arr[mid] = <span class="hl">' + midVal + '</span> = <span class="red">' + TARGET + '</span> → <span class="green">命中！✓</span>';
  }
  tl.call(() => {
    document.getElementById('step-desc').innerHTML = desc;
    // Apply gray class
    grayCells.forEach(idx => {
      document.getElementById('cell-' + idx).classList.add('gray');
      graySet.add(idx);
    });
    document.getElementById('cell-' + si.mid).classList.add('mid');
    if (s === stepInfo.length - 1) {
      document.getElementById('cell-' + si.mid).classList.remove('mid');
      document.getElementById('cell-' + si.mid).classList.add('found');
    }
  }, null, t0 + 0.6);
}

// Final celebration pulse
tl.to('#cell-' + stepInfo[stepInfo.length-1].mid, {
  scale: 1.15, duration: 0.3, ease: 'back.out(2)'
}, START + (stepInfo.length - 1) * STEP_DUR + 0.8);

tl.to('#cell-' + stepInfo[stepInfo.length-1].mid, {
  scale: 1.08, duration: 0.3, ease: 'power2.out'
}, START + (stepInfo.length - 1) * STEP_DUR + 1.2);

// Initial pointer positions
function setPointerPositions(step) {
  const si = stepInfo[step];
  const ptrLo = document.getElementById('ptr-lo');
  const ptrMid = document.getElementById('ptr-mid');
  const ptrHi = document.getElementById('ptr-hi');

  if (step === -1) {
    // Before start
    ptrLo.innerHTML = '↓ lo=0';
    ptrLo.style.left = '0px';
    ptrLo.style.width = '220px';
    ptrMid.innerHTML = '';
    ptrHi.innerHTML = '↓ hi=15';
    ptrHi.style.left = (15 * 234) + 'px';
    ptrHi.style.width = '220px';
    document.getElementById('step-num').textContent = '';
    document.getElementById('step-desc').innerHTML = '准备开始查找...';
  } else {
    ptrLo.innerHTML = '↓ lo=' + si.lo;
    ptrLo.style.left = (si.lo * 234) + 'px';
    ptrLo.style.width = '220px';

    ptrMid.innerHTML = '↓ mid=' + si.mid;
    ptrMid.style.left = (si.mid * 234) + 'px';
    ptrMid.style.width = '220px';

    ptrHi.innerHTML = '↓ hi=' + si.hi;
    ptrHi.style.left = (si.hi * 234) + 'px';
    ptrHi.style.width = '220px';

    document.getElementById('step-num').textContent = '第 ' + si.stepNum + ' 步';

    const midVal = DATA[si.mid];
    let desc = '';
    if (step < stepInfo.length - 1) {
      if (midVal < TARGET) {
        desc = 'arr[mid] = <span class="hl">' + midVal + '</span> < <span class="red">' + TARGET + '</span> → 排除<span class="red">左半部分</span>';
      } else {
        desc = 'arr[mid] = <span class="hl">' + midVal + '</span> > <span class="red">' + TARGET + '</span> → 排除<span class="red">右半部分</span>';
      }
    } else {
      desc = 'arr[mid] = <span class="hl">' + midVal + '</span> = <span class="red">' + TARGET + '</span> → <span class="green">命中！✓</span>';
    }
    document.getElementById('step-desc').innerHTML = desc;
  }
}

function resetVisual() {
  const cells = document.querySelectorAll('.cell');
  cells.forEach((c, i) => {
    c.classList.remove('gray', 'mid', 'found');
    c.style.opacity = '';
    c.style.color = '';
    c.style.transform = '';
  });
  graySet = new Set();
  document.getElementById('ptr-lo').innerHTML = '';
  document.getElementById('ptr-mid').innerHTML = '';
  document.getElementById('ptr-hi').innerHTML = '';
  document.getElementById('step-num').textContent = '';
  document.getElementById('step-desc').innerHTML = '';
}

window.seek = async (t) => {
  resetVisual();

  // Determine which step we're in
  const STEP_DUR = 2.0;
  const START = 0.4;
  let currentStep = -1;

  if (t >= START) {
    const elapsed = t - START;
    currentStep = Math.min(Math.floor(elapsed / STEP_DUR), stepInfo.length - 1);
  }

  // Apply all gray from previous steps
  for (let s = 0; s < currentStep; s++) {
    const grayCells = allGray[s];
    grayCells.forEach(idx => {
      const cell = document.getElementById('cell-' + idx);
      cell.classList.add('gray');
      cell.style.opacity = '0.35';
      graySet.add(idx);
    });
    // Show mid of previous step briefly
  }

  // Apply gray for current step based on progress within the step
  if (currentStep >= 0) {
    const si = stepInfo[currentStep];
    const timeInStep = t - (START + currentStep * STEP_DUR);

    setPointerPositions(currentStep);

    // Mid highlight after 0.4s into step
    if (timeInStep > 0.4) {
      const midCell = document.getElementById('cell-' + si.mid);
      if (currentStep === stepInfo.length - 1) {
        midCell.classList.add('found');
      } else {
        midCell.classList.add('mid');
      }
    }

    // Gray out after 1.0s into step
    const grayCells = allGray[currentStep];
    if (grayCells.length > 0 && timeInStep > 1.0) {
      const grayProgress = Math.min((timeInStep - 1.0) / 0.4, 1);
      grayCells.forEach((idx, j) => {
        const cellDelay = j * 0.03;
        if (timeInStep > 1.0 + cellDelay) {
          const cell = document.getElementById('cell-' + idx);
          const p = Math.min((timeInStep - 1.0 - cellDelay) / 0.4, 1);
          cell.classList.add('gray');
          cell.style.opacity = String(1 - 0.65 * p);
          graySet.add(idx);
        }
      });
    }

    // Description shown after 0.6s
    if (timeInStep > 0.6) {
      const midVal = DATA[si.mid];
      let desc = '';
      if (currentStep < stepInfo.length - 1) {
        if (midVal < TARGET) {
          desc = 'arr[mid] = <span class="hl">' + midVal + '</span> < <span class="red">' + TARGET + '</span> → 排除<span class="red">左半部分</span>';
        } else {
          desc = 'arr[mid] = <span class="hl">' + midVal + '</span> > <span class="red">' + TARGET + '</span> → 排除<span class="red">右半部分</span>';
        }
      } else {
        desc = 'arr[mid] = <span class="hl">' + midVal + '</span> = <span class="red">' + TARGET + '</span> → <span class="green">命中！✓</span>';
      }
      document.getElementById('step-desc').innerHTML = desc;
    }

    // Final pulse for found
    if (currentStep === stepInfo.length - 1 && timeInStep > 0.8) {
      const midCell = document.getElementById('cell-' + si.mid);
      const pulse = Math.max(0, 1 - (timeInStep - 0.8) / 0.6);
      const scale = 1.08 + 0.07 * pulse;
      midCell.style.transform = 'scale(' + scale + ')';
    }
  } else {
    // Before any step
    setPointerPositions(-1);
    document.getElementById('step-desc').innerHTML = '准备开始查找...';
  }
};

// Initialize
window.seek(0);
window.READY = true;
</script>
</body>
</html>
```