改动：调整远侧腿与脚踏图层至后轮前方以消除轮辐遮挡，将海面太阳反光改为柔和径向渐变，并补充路面边缘标线以增强层次与速度感。
```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=1080, height=1440, initial-scale=1.0" />
  <title>25 — 鹈鹕骑自行车</title>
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
      background: #8fd3f4;
      font-family: "PingFang SC", "Noto Sans CJK SC", "Microsoft YaHei", "Hiragino Sans GB", -apple-system, BlinkMacSystemFont, sans-serif;
      -webkit-font-smoothing: antialiased;
    }
    #stage {
      position: relative;
      width: 1080px;
      height: 1440px;
      overflow: hidden;
    }
    svg#scene {
      display: block;
      width: 1080px;
      height: 1440px;
    }
    .header-overlay {
      position: absolute;
      top: 56px;
      left: 64px;
      z-index: 10;
      pointer-events: none;
    }
    .eyebrow {
      font-size: 24px;
      font-weight: 600;
      letter-spacing: 0.08em;
      color: rgba(15, 38, 66, 0.78);
      line-height: 1.2;
    }
    .title {
      margin-top: 14px;
      font-size: 86px;
      font-weight: 900;
      letter-spacing: -0.01em;
      color: #0e223d;
      line-height: 1.08;
      text-shadow: 0 2px 0 rgba(255, 255, 255, 0.45);
    }
    .subtitle {
      margin-top: 16px;
      font-size: 36px;
      font-weight: 600;
      letter-spacing: 0.02em;
      color: #244166;
      line-height: 1.25;
    }
    .subtitle .accent {
      color: #e63946;
      font-weight: 800;
    }
  </style>
</head>
<body>
  <div id="stage">
    <div class="header-overlay">
      <div class="eyebrow">25 — 测试 · 排版与角色</div>
      <div class="title">鹈鹕骑自行车</div>
      <div class="subtitle">脚蹬<span class="accent">踏板</span>，沿路骑行</div>
    </div>

    <svg id="scene" viewBox="0 0 1080 1440" xmlns="http://www.w3.org/2000/svg">
      <defs>
        <linearGradient id="skyGrad" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stop-color="#6cc3f0" />
          <stop offset="48%" stop-color="#a8e0fa" />
          <stop offset="82%" stop-color="#dcf4ff" />
          <stop offset="100%" stop-color="#fff4d6" />
        </linearGradient>

        <radialGradient id="sunGlow" cx="50%" cy="50%" r="50%">
          <stop offset="0%" stop-color="#fff9d6" stop-opacity="1" />
          <stop offset="35%" stop-color="#ffe57f" stop-opacity="0.7" />
          <stop offset="100%" stop-color="#ffe57f" stop-opacity="0" />
        </radialGradient>

        <radialGradient id="sunWaterGlow" cx="50%" cy="45%" r="50%">
          <stop offset="0%" stop-color="#fff4b8" stop-opacity="0.32" />
          <stop offset="55%" stop-color="#ffe98a" stop-opacity="0.12" />
          <stop offset="100%" stop-color="#ffe98a" stop-opacity="0" />
        </radialGradient>

        <linearGradient id="seaGrad" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stop-color="#1e88c8" />
          <stop offset="45%" stop-color="#2ea3dc" />
          <stop offset="100%" stop-color="#5cc5eb" />
        </linearGradient>

        <linearGradient id="roadGrad" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stop-color="#56606e" />
          <stop offset="35%" stop-color="#48515e" />
          <stop offset="100%" stop-color="#363e49" />
        </linearGradient>

        <linearGradient id="sandGrad" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stop-color="#f7dfa6" />
          <stop offset="100%" stop-color="#e5c57e" />
        </linearGradient>

        <linearGradient id="beakGrad" x1="0" y1="0" x2="1" y2="0.2">
          <stop offset="0%" stop-color="#f7b733" />
          <stop offset="65%" stop-color="#fc8c2b" />
          <stop offset="100%" stop-color="#e84a27" />
        </linearGradient>

        <linearGradient id="pouchGrad" x1="0" y1="0" x2="0.2" y2="1">
          <stop offset="0%" stop-color="#ffbc6b" />
          <stop offset="55%" stop-color="#ff9950" />
          <stop offset="100%" stop-color="#f0723b" />
        </linearGradient>

        <linearGradient id="bodyGrad" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stop-color="#ffffff" />
          <stop offset="70%" stop-color="#f4f2ec" />
          <stop offset="100%" stop-color="#dfd9cd" />
        </linearGradient>

        <linearGradient id="wingGrad" x1="0" y1="0" x2="0.3" y2="1">
          <stop offset="0%" stop-color="#eef2f6" />
          <stop offset="55%" stop-color="#cbd5e1" />
          <stop offset="100%" stop-color="#94a3b8" />
        </linearGradient>

        <linearGradient id="frameGrad" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0%" stop-color="#f44336" />
          <stop offset="100%" stop-color="#c62828" />
        </linearGradient>
      </defs>

      <!-- Sky -->
      <rect x="0" y="0" width="1080" height="780" fill="url(#skyGrad)" />

      <!-- Sun -->
      <g id="sun-group" transform="translate(875, 210)">
        <circle cx="0" cy="0" r="155" fill="url(#sunGlow)" />
        <circle cx="0" cy="0" r="56" fill="#fff3b0" />
        <circle cx="0" cy="0" r="44" fill="#ffe066" />
      </g>

      <!-- Parallax Layer 1: Clouds -->
      <g id="clouds-layer"></g>

      <!-- Distant Headland / Coastline -->
      <g id="coast-layer">
        <path d="M0 720 Q180 675 380 715 T760 705 T1080 718 L1080 760 L0 760 Z" fill="#8bb9d9" opacity="0.55" />
      </g>

      <!-- Ocean & Sun Path -->
      <rect x="0" y="745" width="1080" height="235" fill="url(#seaGrad)" />
      <!-- Soft sun reflection glow on sea -->
      <ellipse cx="875" cy="845" rx="190" ry="105" fill="url(#sunWaterGlow)" />
      <!-- Sparkling waves layer -->
      <g id="sea-sparkles"></g>
      <!-- Distant sailboats -->
      <g id="sailboats-layer"></g>

      <!-- Beach / Sand Strip -->
      <rect x="0" y="965" width="1080" height="55" fill="url(#sandGrad)" />
      <path d="M0 968 Q90 958 180 968 T360 968 T540 968 T720 968 T900 968 T1080 968 L1080 976 L0 976 Z" fill="#ffffff" opacity="0.65" />

      <!-- Parallax Layer 2: Palm Trees -->
      <g id="palms-layer"></g>

      <!-- Sidewalk / Promenade Edge -->
      <rect x="0" y="1015" width="1080" height="40" fill="#d9d2c5" />
      <rect x="0" y="1015" width="1080" height="6" fill="#ebe5da" />

      <!-- Parallax Layer 3: Coastal Guardrail -->
      <g id="guardrail-layer"></g>

      <!-- Road Curb & Asphalt -->
      <rect x="0" y="1055" width="1080" height="16" fill="#b8b2a6" />
      <rect x="0" y="1071" width="1080" height="369" fill="url(#roadGrad)" />
      <rect x="0" y="1086" width="1080" height="6" fill="#f7c948" opacity="0.72" />

      <!-- Road Markings (Parallax 1:1 with wheels) -->
      <g id="road-markings"></g>

      <!-- Ground Shadow under Bike -->
      <ellipse id="bike-shadow" cx="535" cy="1192" rx="225" ry="20" fill="#1e242c" opacity="0.34" />

      <!-- Main Hero Rig: Bicycle + Pelican -->
      <g id="hero-rig">
        <!-- Rear Wheel -->
        <g id="rear-wheel" transform="translate(360, 1080)">
          <circle cx="0" cy="0" r="108" fill="none" stroke="#1e293b" stroke-width="20" />
          <circle cx="0" cy="0" r="95" fill="none" stroke="#cbd5e1" stroke-width="6" />
          <g id="rear-spokes"></g>
          <circle cx="0" cy="0" r="16" fill="#94a3b8" stroke="#475569" stroke-width="3" />
        </g>

        <!-- Front Wheel -->
        <g id="front-wheel" transform="translate(720, 1080)">
          <circle cx="0" cy="0" r="108" fill="none" stroke="#1e293b" stroke-width="20" />
          <circle cx="0" cy="0" r="95" fill="none" stroke="#cbd5e1" stroke-width="6" />
          <g id="front-spokes"></g>
          <circle cx="0" cy="0" r="14" fill="#94a3b8" stroke="#475569" stroke-width="3" />
        </g>

        <!-- Far Leg (in front of rear wheel, behind bike frame) -->
        <g id="far-leg">
          <path id="far-thigh" d="" stroke="#e8e2d5" stroke-width="26" stroke-linecap="round" fill="none" />
          <path id="far-shin" d="" stroke="#e07a22" stroke-width="14" stroke-linecap="round" fill="none" />
          <g id="far-foot"></g>
        </g>

        <!-- Far Pedal Crank Arm -->
        <line id="far-crank" x1="500" y1="1074" x2="500" y2="1074" stroke="#64748b" stroke-width="10" stroke-linecap="round" />
        <rect id="far-pedal" x="-18" y="-6" width="36" height="12" rx="4" fill="#334155" />

        <!-- Drive Chain & Rear Cog -->
        <g id="drivetrain">
          <circle id="rear-cog" cx="360" cy="1080" r="19" fill="#64748b" stroke="#334155" stroke-width="3" />
          <!-- Upper & lower chain lines -->
          <line id="chain-top" x1="360" y1="1061" x2="500" y2="1038" stroke="#334155" stroke-width="6" stroke-dasharray="10 6" stroke-linecap="round" />
          <line id="chain-bot" x1="360" y1="1099" x2="500" y2="1110" stroke="#334155" stroke-width="6" stroke-dasharray="10 6" stroke-linecap="round" />
        </g>

        <!-- Bicycle Frame -->
        <g id="bike-frame" stroke-linecap="round" stroke-linejoin="round">
          <!-- Rear stays -->
          <line x1="360" y1="1080" x2="500" y2="1074" stroke="url(#frameGrad)" stroke-width="11" />
          <line x1="360" y1="1080" x2="435" y2="922" stroke="url(#frameGrad)" stroke-width="10" />
          <!-- Seat tube -->
          <line x1="500" y1="1074" x2="435" y2="922" stroke="url(#frameGrad)" stroke-width="14" />
          <!-- Down tube -->
          <line x1="500" y1="1074" x2="668" y2="950" stroke="url(#frameGrad)" stroke-width="15" />
          <!-- Top tube -->
          <line x1="435" y1="922" x2="650" y2="900" stroke="url(#frameGrad)" stroke-width="13" />
          <!-- Head tube & Fork -->
          <line x1="650" y1="900" x2="668" y2="950" stroke="#b71c1c" stroke-width="17" />
          <line x1="668" y1="950" x2="720" y2="1080" stroke="url(#frameGrad)" stroke-width="12" />

          <!-- Seat post & Saddle -->
          <line x1="435" y1="922" x2="424" y2="892" stroke="#cbd5e1" stroke-width="10" />
          <path d="M390 888 Q428 880 462 889 Q466 898 452 902 L396 900 Q384 896 390 888 Z" fill="#1e293b" />

          <!-- Stem & Handlebar -->
          <line x1="650" y1="900" x2="638" y2="848" stroke="#cbd5e1" stroke-width="10" />
          <path d="M638 848 Q640 830 612 834 L596 838" fill="none" stroke="#94a3b8" stroke-width="10" stroke-linecap="round" />
          <rect x="586" y="828" width="28" height="14" rx="7" transform="rotate(-12 600 835)" fill="#1e293b" />

          <!-- Front fender / mudguard accent -->
          <path d="M635 995 A118 118 0 0 1 790 985" fill="none" stroke="#e2e8f0" stroke-width="7" stroke-linecap="round" opacity="0.85" />
          <!-- Rear fender accent -->
          <path d="M262 1005 A118 118 0 0 1 428 985" fill="none" stroke="#e2e8f0" stroke-width="7" stroke-linecap="round" opacity="0.85" />
        </g>

        <!-- Chainring (Front Gear) -->
        <g id="chainring" transform="translate(500, 1074)">
          <circle cx="0" cy="0" r="36" fill="#cbd5e1" stroke="#475569" stroke-width="4" />
          <circle cx="0" cy="0" r="24" fill="none" stroke="#64748b" stroke-width="3" />
          <g id="chainring-spokes"></g>
          <circle cx="0" cy="0" r="10" fill="#334155" />
        </g>

        <!-- Pelican Body & Head -->
        <g id="pelican-upper">
          <!-- Tail feathers -->
          <path d="M388 848 L322 820 L338 845 L318 854 L350 866 L334 878 L394 878 Z" fill="#cbd5e1" stroke="#94a3b8" stroke-width="2" stroke-linejoin="round" />

          <!-- Plump Torso -->
          <path d="M380 862 C368 805 416 748 486 750 C542 752 574 795 560 850 C545 902 478 914 425 902 C396 895 385 880 380 862 Z" fill="url(#bodyGrad)" />

          <!-- Subtle belly shadow -->
          <path d="M398 872 C425 902 512 904 548 862 C522 888 432 890 398 872 Z" fill="#d6cfc2" opacity="0.6" />

          <!-- Neck & Head Group (subtle bob) -->
          <g id="pelican-head-group">
            <!-- S-shaped Neck -->
            <path d="M510 778 C528 730 515 660 546 616 C560 596 588 594 598 618 C606 638 584 685 574 745 C566 785 554 810 538 820 Z" fill="url(#bodyGrad)" />
            <!-- Neck back shading -->
            <path d="M510 778 C525 732 516 668 544 622 C532 668 538 732 526 784 Z" fill="#e2dcd0" opacity="0.7" />

            <!-- Head & Crest -->
            <path d="M538 625 C536 588 566 568 598 578 C622 586 632 612 618 636 C604 658 566 658 546 644 Z" fill="#ffffff" />
            <!-- Swept-back crest feather -->
            <path d="M548 592 C526 576 510 582 504 590 C520 592 532 600 540 608 Z" fill="#f1efe9" />

            <!-- Iconic Large Throat Pouch (behind lower rim) -->
            <g id="pouch-group" transform-origin="640 622">
              <path d="M598 626 C606 686 655 724 714 704 C758 688 784 646 798 628 L600 618 Z" fill="url(#pouchGrad)" />
              <!-- Pouch inner fold & highlight -->
              <path d="M622 634 C636 672 674 694 716 682 C742 674 762 652 778 632" fill="none" stroke="#ffd8a8" stroke-width="5" stroke-linecap="round" opacity="0.65" />
              <path d="M645 696 C672 706 704 702 728 688" fill="none" stroke="#d95b26" stroke-width="4" stroke-linecap="round" opacity="0.45" />
            </g>

            <!-- Long Upper Mandible -->
            <path d="M604 596 L798 620 C808 622 810 634 800 644 C794 649 790 644 790 636 L602 624 Z" fill="url(#beakGrad)" />
            <!-- Upper beak ridge highlight -->
            <path d="M610 603 L792 624" stroke="#ffe28a" stroke-width="4" stroke-linecap="round" opacity="0.7" />
            <!-- Nostril slit -->
            <ellipse cx="628" cy="607" rx="6" ry="2.2" fill="#b35314" opacity="0.6" />

            <!-- Eye Ring & Expressive Eye -->
            <circle cx="585" cy="605" r="12" fill="#ffe0b2" />
            <circle cx="586" cy="605" r="7.5" fill="#1e293b" />
            <circle cx="588.5" cy="602.5" r="2.6" fill="#ffffff" />
          </g>

          <!-- Folded Wing & Forewing Reaching Handlebar -->
          <g id="pelican-wing">
            <!-- Main folded wing on torso -->
            <path d="M438 784 C478 762 536 778 552 818 C560 840 538 868 492 872 C446 876 392 864 388 838 C385 816 410 798 438 784 Z" fill="url(#wingGrad)" stroke="#94a3b8" stroke-width="2" />
            <!-- Wing feather scallops -->
            <path d="M412 838 Q436 854 462 842 Q488 854 514 838 Q534 844 546 824" fill="none" stroke="#94a3b8" stroke-width="3" stroke-linecap="round" opacity="0.75" />
            <!-- Wingtip / arm extending to grip handlebar -->
            <path d="M522 794 C554 796 582 814 600 834" fill="none" stroke="#e2e8f0" stroke-width="18" stroke-linecap="round" />
            <path d="M524 794 C554 796 582 814 600 834" fill="none" stroke="#cbd5e1" stroke-width="8" stroke-linecap="round" />
            <!-- Wingtip feathers around grip -->
            <ellipse cx="601" cy="835" rx="13" ry="9" transform="rotate(-15 601 835)" fill="#cbd5e1" stroke="#94a3b8" stroke-width="2" />
          </g>
        </g>

        <!-- Near Leg (in front of frame) -->
        <g id="near-leg">
          <path id="near-thigh" d="" stroke="#ffffff" stroke-width="28" stroke-linecap="round" fill="none" />
          <path id="near-shin" d="" stroke="#f5821f" stroke-width="15" stroke-linecap="round" fill="none" />
          <g id="near-foot"></g>
        </g>

        <!-- Near Crank Arm & Pedal -->
        <line id="near-crank" x1="500" y1="1074" x2="500" y2="1074" stroke="#cbd5e1" stroke-width="11" stroke-linecap="round" />
        <line id="near-crank-core" x1="500" y1="1074" x2="500" y2="1074" stroke="#64748b" stroke-width="4" stroke-linecap="round" />
        <rect id="near-pedal" x="-20" y="-6" width="40" height="12" rx="4" fill="#1e293b" stroke="#64748b" stroke-width="1.5" />
      </g>
    </svg>
  </div>

  <script>
    (function () {
      const DUR = 8;
      window.DUR = DUR;

      const SVG_NS = 'http://www.w3.org/2000/svg';
      function el(tag, attrs, parent) {
        const node = document.createElementNS(SVG_NS, tag);
        if (attrs) {
          for (const [k, v] of Object.entries(attrs)) {
            node.setAttribute(k, v);
          }
        }
        if (parent) parent.appendChild(node);
        return node;
      }

      // Deterministic PRNG (Mulberry32)
      function mulberry32(seed) {
        let a = seed >>> 0;
        return function () {
          a |= 0;
          a = (a + 0x6d2b79f5) | 0;
          let t = Math.imul(a ^ (a >>> 15), 1 | a);
          t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
          return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
        };
      }
      const rand = mulberry32(202625);

      // Motion constants
      const CRANK_REV_PER_SEC = 1.15;
      const OMEGA = CRANK_REV_PER_SEC * Math.PI * 2;
      const GEAR_RATIO = 1.28;
      const WHEEL_RADIUS = 108;
      const CRANK_X = 500;
      const CRANK_Y = 1074;
      const CRANK_R = 46;
      const HIP_X = 432;
      const HIP_Y = 880;
      const THIGH_LEN = 132;
      const SHIN_LEN = 132;

      // 1. Build Wheel Spokes
      function buildSpokes(group) {
        const count = 12;
        for (let i = 0; i < count; i++) {
          const ang = (i * Math.PI * 2) / count;
          const x2 = Math.cos(ang) * 92;
          const y2 = Math.sin(ang) * 92;
          el('line', {
            x1: 0,
            y1: 0,
            x2: x2.toFixed(1),
            y2: y2.toFixed(1),
            stroke: '#e2e8f0',
            'stroke-width': '2.5',
            opacity: '0.9'
          }, group);
        }
        // Valve stem marker so wheel rotation is unmistakable
        el('rect', {
          x: -3,
          y: -93,
          width: 6,
          height: 12,
          rx: 2,
          fill: '#ef4444'
        }, group);
      }
      buildSpokes(document.getElementById('rear-spokes'));
      buildSpokes(document.getElementById('front-spokes'));

      // Chainring spokes
      const crSpokes = document.getElementById('chainring-spokes');
      for (let i = 0; i < 5; i++) {
        const ang = (i * Math.PI * 2) / 5;
        el('line', {
          x1: 0,
          y1: 0,
          x2: (Math.cos(ang) * 32).toFixed(1),
          y2: (Math.sin(ang) * 32).toFixed(1),
          stroke: '#64748b',
          'stroke-width': '4',
          'stroke-linecap': 'round'
        }, crSpokes);
      }

      // 2. Build Parallax Clouds
      const cloudsLayer = document.getElementById('clouds-layer');
      const cloudDefs = [
        { x: 140, y: 310, s: 1.0, speed: 0.035 },
        { x: 540, y: 245, s: 0.82, speed: 0.028 },
        { x: 960, y: 365, s: 1.15, speed: 0.042 },
        { x: 1320, y: 280, s: 0.9, speed: 0.035 }
      ];
      const CLOUD_WRAP = 1560;
      const cloudEls = cloudDefs.map((c) => {
        const g = el('g', {}, cloudsLayer);
        el('path', {
          d: 'M-85 20 C-105 20 -118 4 -108 -14 C-100 -28 -80 -30 -68 -22 C-62 -48 -32 -60 -6 -48 C14 -66 48 -60 62 -36 C82 -40 104 -26 106 -6 C118 4 112 20 92 20 Z',
          fill: '#ffffff',
          opacity: '0.88',
          transform: `scale(${c.s})`
        }, g);
        return { el: g, base: c };
      });

      // 3. Build Sea Sparkles & Sailboats
      const sparklesLayer = document.getElementById('sea-sparkles');
      const sparkles = [];
      for (let i = 0; i < 42; i++) {
        const sx = rand() * 1080;
        const sy = 762 + rand() * 188;
        const w = 14 + rand() * 34;
        const h = 3 + rand() * 3;
        const freq = 2.2 + rand() * 3.5;
        const phase = rand() * Math.PI * 2;
        const speed = 0.06 + (sy - 760) * 0.0005;
        const rect = el('rect', {
          x: 0,
          y: 0,
          width: w.toFixed(1),
          height: h.toFixed(1),
          rx: (h / 2).toFixed(1),
          fill: '#fff9d6'
        }, sparklesLayer);
        sparkles.push({ el: rect, x: sx, y: sy, freq, phase, speed });
      }

      const boatsLayer = document.getElementById('sailboats-layer');
      const boats = [
        { x: 260, y: 760, s: 0.72, speed: 0.055 },
        { x: 740, y: 778, s: 0.92, speed: 0.072 }
      ].map((b) => {
        const g = el('g', {}, boatsLayer);
        const inner = el('g', { transform: `scale(${b.s})` }, g);
        el('path', { d: 'M-24 0 L24 0 L16 10 L-18 10 Z', fill: '#e63946' }, inner);
        el('line', { x1: 0, y1: 0, x2: 0, y2: -46, stroke: '#1e293b', 'stroke-width': '2' }, inner);
        el('path', { d: 'M2 -44 L22 -6 L2 -6 Z', fill: '#ffffff' }, inner);
        el('path', { d: 'M-2 -38 L-16 -8 L-2 -8 Z', fill: '#f1f5f9' }, inner);
        return { el: g, base: b };
      });

      // 4. Build Palm Trees (Parallax Midground)
      const palmsLayer = document.getElementById('palms-layer');
      const PALM_WRAP = 1620;
      const palmDefs = [
        { x: 160, h: 320, lean: 24, s: 0.95 },
        { x: 560, h: 360, lean: -18, s: 1.05 },
        { x: 980, h: 300, lean: 30, s: 0.9 },
        { x: 1380, h: 345, lean: -12, s: 1.0 }
      ];
      const palmEls = palmDefs.map((p, idx) => {
        const g = el('g', {}, palmsLayer);
        const baseY = 1018;
        const topX = p.lean;
        const topY = -p.h;
        // Curved trunk
        el('path', {
          d: `M-14 ${baseY} Q${topX * 0.45 - 8} ${baseY - p.h * 0.52} ${topX - 6} ${baseY + topY} L${topX + 6} ${baseY + topY} Q${topX * 0.45 + 10} ${baseY - p.h * 0.52} 14 ${baseY} Z`,
          fill: '#8d6e63'
        }, g);
        // Trunk rings
        for (let r = 1; r <= 7; r++) {
          const tFrac = r / 8;
          const ry = baseY + topY * tFrac;
          const rx = topX * Math.pow(tFrac, 1.3);
          el('line', {
            x1: rx - 10,
            y1: ry,
            x2: rx + 10,
            y2: ry + 2,
            stroke: '#6d4c41',
            'stroke-width': '2.5',
            opacity: '0.6'
          }, g);
        }
        // Crown (animated sway)
        const crown = el('g', { transform: `translate(${topX}, ${baseY + topY})` }, g);
        const frondAngles = [-145, -105, -55, -15, 25, 165];
        frondAngles.forEach((ang, fIdx) => {
          const rad = (ang * Math.PI) / 180;
          const len = (fIdx % 2 === 0 ? 118 : 96) * p.s;
          const ex = Math.cos(rad) * len;
          const ey = Math.sin(rad) * len + 34;
          const cx1 = Math.cos(rad) * (len * 0.55);
          const cy1 = Math.sin(rad) * (len * 0.55) - 22;
          el('path', {
            d: `M0 0 Q${cx1.toFixed(1)} ${cy1.toFixed(1)} ${ex.toFixed(1)} ${ey.toFixed(1)} Q${(cx1 * 0.8).toFixed(1)} ${(cy1 + 26).toFixed(1)} 0 6 Z`,
            fill: fIdx % 2 === 0 ? '#2e9e5b' : '#3cb86c'
          }, crown);
        });
        // Coconuts
        el('circle', { cx: -6, cy: 6, r: 9, fill: '#5d4037' }, crown);
        el('circle', { cx: 7, cy: 8, r: 8.5, fill: '#4e342e' }, crown);
        return { el: g, crown, base: p, idx };
      });

      // 5. Build Coastal Guardrail
      const railLayer = document.getElementById('guardrail-layer');
      // Continuous horizontal rails
      el('rect', { x: 0, y: 978, width: 1080, height: 10, fill: '#f8fafc', stroke: '#cbd5e1', 'stroke-width': '1.5' }, railLayer);
      el('rect', { x: 0, y: 1002, width: 1080, height: 8, fill: '#e2e8f0' }, railLayer);
      const railPostsGroup = el('g', {}, railLayer);
      const POST_SPACING = 180;
      const POST_COUNT = 8;
      const railPosts = [];
      for (let i = 0; i < POST_COUNT; i++) {
        const pg = el('g', {}, railPostsGroup);
        el('rect', { x: -8, y: 966, width: 16, height: 54, rx: 3, fill: '#f1f5f9', stroke: '#94a3b8', 'stroke-width': '1.5' }, pg);
        el('rect', { x: -8, y: 974, width: 16, height: 8, fill: '#e63946' }, pg);
        railPosts.push(pg);
      }

      // 6. Build Road Markings
      const roadLayer = document.getElementById('road-markings');
      const DASH_SPACING = 240;
      const DASH_COUNT = 7;
      const roadDashes = [];
      for (let i = 0; i < DASH_COUNT; i++) {
        const dash = el('rect', {
          x: 0,
          y: 1245,
          width: 118,
          height: 16,
          rx: 6,
          fill: '#f8fafc',
          opacity: '0.88'
        }, roadLayer);
        roadDashes.push(dash);
      }

      // 7. Build Webbed Pelican Foot Helper
      function populateWebbedFoot(group, isNear) {
        const fill = isNear ? '#ff8c24' : '#d96b14';
        const stroke = isNear ? '#c85a08' : '#a34907';
        el('path', {
          d: 'M-10 -6 L24 -2 C28 -1 30 5 24 7 L-12 7 C-16 6 -16 -5 -10 -6 Z',
          fill,
          stroke,
          'stroke-width': '2',
          'stroke-linejoin': 'round'
        }, group);
      }
      populateWebbedFoot(document.getElementById('near-foot'), true);
      populateWebbedFoot(document.getElementById('far-foot'), false);

      // 2-Bone Inverse Kinematics for Pelican Leg (knee bends forward +x)
      function solveLegIK(hx, hy, ax, ay, L1, L2) {
        const dx = ax - hx;
        const dy = ay - hy;
        const d = Math.min(Math.hypot(dx, dy), L1 + L2 - 1);
        const alpha = Math.atan2(dy, dx);
        const cosBeta = Math.max(-1, Math.min(1, (L1 * L1 + d * d - L2 * L2) / (2 * L1 * d)));
        const beta = Math.acos(cosBeta);
        // Knee bends forward (+x in SVG where y is down -> smaller angle)
        const kneeAngle = alpha - beta;
        const kx = hx + Math.cos(kneeAngle) * L1;
        const ky = hy + Math.sin(kneeAngle) * L1;
        return { kx, ky };
      }

      // Cached DOM references
      const heroRig = document.getElementById('hero-rig');
      const bikeShadow = document.getElementById('bike-shadow');
      const rearWheel = document.getElementById('rear-wheel');
      const frontWheel = document.getElementById('front-wheel');
      const chainring = document.getElementById('chainring');
      const rearCog = document.getElementById('rear-cog');
      const chainTop = document.getElementById('chain-top');
      const chainBot = document.getElementById('chain-bot');

      const nearCrank = document.getElementById('near-crank');
      const nearCrankCore = document.getElementById('near-crank-core');
      const nearPedal = document.getElementById('near-pedal');
      const nearThigh = document.getElementById('near-thigh');
      const nearShin = document.getElementById('near-shin');
      const nearFoot = document.getElementById('near-foot');

      const farCrank = document.getElementById('far-crank');
      const farPedal = document.getElementById('far-pedal');
      const farThigh = document.getElementById('far-thigh');
      const farShin = document.getElementById('far-shin');
      const farFoot = document.getElementById('far-foot');

      const headGroup = document.getElementById('pelican-head-group');
      const pouchGroup = document.getElementById('pouch-group');

      function wrapPos(val, period) {
        return ((val % period) + period) % period;
      }

      function renderAt(tRaw) {
        const t = Math.max(0, Math.min(DUR, tRaw));
        const crankAngle = t * OMEGA;
        const wheelAngle = crankAngle * GEAR_RATIO;
        const dist = wheelAngle * WHEEL_RADIUS;

        // Subtle rightward progression of hero across the frame
        const heroDriftX = -32 + (t / DUR) * 76;
        // Subtle road bump & pitch synced to pedaling
        const bumpY = Math.sin(crankAngle * 2) * 2.4 + Math.sin(t * 9.0) * 0.9;
        const pitchDeg = Math.cos(crankAngle * 2) * 0.45;

        heroRig.setAttribute(
          'transform',
          `translate(${heroDriftX.toFixed(2)}, ${bumpY.toFixed(2)}) rotate(${pitchDeg.toFixed(3)} 520 1080)`
        );
        bikeShadow.setAttribute('cx', (535 + heroDriftX).toFixed(1));
        bikeShadow.setAttribute('rx', (225 - bumpY * 1.6).toFixed(1));

        // 1. Parallax Layers
        const worldDist = dist + heroDriftX;

        cloudEls.forEach((c) => {
          const cx = wrapPos(c.base.x - worldDist * c.base.speed, CLOUD_WRAP) - 180;
          c.el.setAttribute('transform', `translate(${cx.toFixed(1)}, ${c.base.y})`);
        });

        sparkles.forEach((s) => {
          const sx = wrapPos(s.x - worldDist * s.speed, 1140) - 30;
          const shimmer = 0.25 + 0.75 * Math.pow(0.5 + 0.5 * Math.sin(t * s.freq + s.phase), 2);
          s.el.setAttribute('x', sx.toFixed(1));
          s.el.setAttribute('y', s.y.toFixed(1));
          s.el.setAttribute('opacity', shimmer.toFixed(3));
        });

        boats.forEach((b) => {
          const bx = wrapPos(b.base.x - worldDist * b.base.speed, 1240) - 80;
          const bob = Math.sin(t * 2.4 + b.base.x) * 2.2;
          const tilt = Math.cos(t * 2.0 + b.base.x) * 2.0;
          b.el.setAttribute('transform', `translate(${bx.toFixed(1)}, ${(b.base.y + bob).toFixed(1)}) rotate(${tilt.toFixed(2)})`);
        });

        palmEls.forEach((p) => {
          const px = wrapPos(p.base.x - worldDist * 0.44, PALM_WRAP) - 220;
          p.el.setAttribute('transform', `translate(${px.toFixed(1)}, 0)`);
          const sway = Math.sin(t * 2.1 + p.idx * 1.4) * 3.2;
          p.crown.setAttribute('transform', `translate(${p.base.lean}, ${1018 - p.base.h}) rotate(${sway.toFixed(2)})`);
        });

        const railOffset = wrapPos(-worldDist * 0.84, POST_SPACING);
        railPosts.forEach((pg, i) => {
          const px = railOffset + (i - 1) * POST_SPACING;
          pg.setAttribute('transform', `translate(${px.toFixed(1)}, 0)`);
        });

        const roadOffset = wrapPos(-worldDist, DASH_SPACING);
        roadDashes.forEach((dash, i) => {
          const dx = roadOffset + (i - 1) * DASH_SPACING;
          dash.setAttribute('x', dx.toFixed(1));
        });

        // 2. Wheels & Drivetrain Rotation
        const wheelDeg = (wheelAngle * 180) / Math.PI;
        const crankDeg = (crankAngle * 180) / Math.PI;
        rearWheel.setAttribute('transform', `translate(360, 1080) rotate(${wheelDeg.toFixed(2)})`);
        frontWheel.setAttribute('transform', `translate(720, 1080) rotate(${wheelDeg.toFixed(2)})`);
        chainring.setAttribute('transform', `translate(${CRANK_X}, ${CRANK_Y}) rotate(${crankDeg.toFixed(2)})`);
        rearCog.setAttribute('transform', `rotate(${wheelDeg.toFixed(2)} 360 1080)`);

        const chainShift = -(crankAngle * 36) % 16;
        chainTop.setAttribute('stroke-dashoffset', chainShift.toFixed(2));
        chainBot.setAttribute('stroke-dashoffset', (-chainShift).toFixed(2));

        // 3. Pedals & 2-Bone Leg IK
        const nearPx = CRANK_X + Math.cos(crankAngle) * CRANK_R;
        const nearPy = CRANK_Y + Math.sin(crankAngle) * CRANK_R;
        const farAngle = crankAngle + Math.PI;
        const farPx = CRANK_X + Math.cos(farAngle) * CRANK_R;
        const farPy = CRANK_Y + Math.sin(farAngle) * CRANK_R;

        nearCrank.setAttribute('x2', nearPx.toFixed(2));
        nearCrank.setAttribute('y2', nearPy.toFixed(2));
        nearCrankCore.setAttribute('x2', nearPx.toFixed(2));
        nearCrankCore.setAttribute('y2', nearPy.toFixed(2));
        nearPedal.setAttribute('transform', `translate(${nearPx.toFixed(2)}, ${nearPy.toFixed(2)})`);

        farCrank.setAttribute('x2', farPx.toFixed(2));
        farCrank.setAttribute('y2', farPy.toFixed(2));
        farPedal.setAttribute('transform', `translate(${farPx.toFixed(2)}, ${farPy.toFixed(2)})`);

        // Near leg IK
        const nearAnkleX = nearPx - 4;
        const nearAnkleY = nearPy - 8;
        const nearKnee = solveLegIK(HIP_X, HIP_Y, nearAnkleX, nearAnkleY, THIGH_LEN, SHIN_LEN);
        nearThigh.setAttribute('d', `M${HIP_X} ${HIP_Y} L${nearKnee.kx.toFixed(1)} ${nearKnee.ky.toFixed(1)}`);
        nearShin.setAttribute('d', `M${nearKnee.kx.toFixed(1)} ${nearKnee.ky.toFixed(1)} L${nearAnkleX.toFixed(1)} ${nearAnkleY.toFixed(1)}`);
        nearFoot.setAttribute('transform', `translate(${nearAnkleX.toFixed(1)}, ${nearAnkleY.toFixed(1)})`);

        // Far leg IK
        const farAnkleX = farPx - 4;
        const farAnkleY = farPy - 8;
        const farKnee = solveLegIK(HIP_X + 6, HIP_Y - 4, farAnkleX, farAnkleY, THIGH_LEN, SHIN_LEN);
        farThigh.setAttribute('d', `M${HIP_X + 6} ${HIP_Y - 4} L${farKnee.kx.toFixed(1)} ${farKnee.ky.toFixed(1)}`);
        farShin.setAttribute('d', `M${farKnee.kx.toFixed(1)} ${farKnee.ky.toFixed(1)} L${farAnkleX.toFixed(1)} ${farAnkleY.toFixed(1)}`);
        farFoot.setAttribute('transform', `translate(${farAnkleX.toFixed(1)}, ${farAnkleY.toFixed(1)})`);

        // 4. Pelican Head Bob & Throat Pouch Bounce
        const headBobY = Math.sin(crankAngle * 2 - 0.5) * 3.2;
        const headNodDeg = Math.sin(crankAngle * 2 - 0.3) * 1.8;
        headGroup.setAttribute(
          'transform',
          `translate(0, ${headBobY.toFixed(2)}) rotate(${headNodDeg.toFixed(2)} 555 720)`
        );

        const pouchScaleY = 1 + Math.sin(crankAngle * 2 - 0.9) * 0.045;
        pouchGroup.setAttribute('transform', `translate(660, 622) scale(1, ${pouchScaleY.toFixed(4)}) translate(-660, -622)`);
      }

      window.seek = async function (t) {
        renderAt(t);
      };

      // Initialize at t = 0 and mark READY once fonts are settled
      renderAt(0);
      if (document.fonts && document.fonts.ready) {
        document.fonts.ready.then(() => {
          renderAt(0);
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
