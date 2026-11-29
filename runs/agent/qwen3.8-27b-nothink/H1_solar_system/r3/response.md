改动：土星轨道半径加大并重新错开各行星起始角，让内圈四行星与土星在多个时刻不再挤成一团或遮挡太阳；轨道环改为分段弧线并加淡填充，提升轨道可读性。

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>22 — 太阳系</title>
<style>
  * { margin: 0; padding: 0; box-sizing: border-box; }
  html, body {
    width: 1080px; height: 1440px; overflow: hidden;
    background: #05060d;
  }
  #scene {
    position: fixed; top: 0; left: 0;
    width: 1080px; height: 1440px;
  }
  .overlay {
    position: fixed; inset: 0;
    pointer-events: none;
    font-family: "PingFang SC", "Microsoft YaHei", "Helvetica Neue", sans-serif;
    color: #eaf0ff;
  }
  .meta {
    position: absolute; top: 44px; left: 52px;
    font-size: 22px; letter-spacing: 2px; color: #7d88b0;
    font-weight: 500;
  }
  .title {
    position: absolute; top: 74px; left: 50px;
    font-size: 82px; font-weight: 800; letter-spacing: 6px;
    text-shadow: 0 4px 30px rgba(0,0,0,.6);
  }
  .sub {
    position: absolute; top: 176px; left: 54px;
    font-size: 30px; color: #b7c0e0; letter-spacing: 1px;
  }
  .sub b { color: #ff5b4d; font-weight: 800; }
  .counter {
    position: absolute; top: 240px; left: 52px;
    font-size: 26px; color: #8fa0cf; letter-spacing: 1px;
  }
  .counter span {
    font-size: 60px; font-weight: 800; color: #fff;
    font-variant-numeric: tabular-nums; letter-spacing: 0;
    margin-left: 8px;
  }
  .planet-label {
    position: absolute;
    transform: translate(-50%, -50%);
    font-size: 22px; font-weight: 600;
    color: #eaf0ff;
    letter-spacing: 1px;
    white-space: nowrap;
    text-shadow: 0 2px 10px rgba(0,0,0,.95), 0 0 2px #000, 0 0 6px #000;
    transition: none;
    padding: 2px 10px;
    background: rgba(5,8,20,0.5);
    border-radius: 10px;
  }
</style>
</head>
<body>
  <div id="scene"></div>
  <div class="overlay">
    <div class="meta">22 — 测试 · 排版与角色</div>
    <div class="title">太阳系</div>
    <div class="sub">1 秒 = <b>36.5 天</b></div>
    <div class="counter">第<span id="day">0</span> 天</div>
    <div id="labels"></div>
  </div>

  <script type="importmap">
  {"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js","three/addons/":"https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/"}}
  </script>
  <script type="module">
  import * as THREE from 'three';

  const sceneEl = document.getElementById('scene');
  const dayEl = document.getElementById('day');
  const labelsEl = document.getElementById('labels');

  // ---------- deterministic star field ----------
  function mulberry32(a){return function(){a|=0;a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(a^a>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296;};}
  const rnd = mulberry32(20240521);
  const starGeo = new THREE.BufferGeometry();
  const N = 1600;
  const pos = new Float32Array(N*3);
  const col = new Float32Array(N*3);
  for (let i=0;i<N;i++){
    const u = rnd(), v = rnd();
    const theta = 2*Math.PI*u, phi = Math.acos(2*v-1);
    const r = 320 + rnd()*160;
    pos[i*3]   = r*Math.sin(phi)*Math.cos(theta);
    pos[i*3+1] = r*Math.cos(phi);
    pos[i*3+2] = r*Math.sin(phi)*Math.sin(theta);
    const w = 0.55 + rnd()*0.45;
    const tint = rnd();
    col[i*3]   = w*(tint>0.85?1.0:0.9);
    col[i*3+1] = w*(tint>0.85?0.85:0.95);
    col[i*3+2] = w;
  }
  starGeo.setAttribute('position', new THREE.BufferAttribute(pos,3));
  starGeo.setAttribute('color', new THREE.BufferAttribute(col,3));
  const stars = new THREE.Points(starGeo, new THREE.PointsMaterial({
    size:1.6, vertexColors:true, sizeAttenuation:true, transparent:true, opacity:0.9,
    depthWrite:false, blending:THREE.AdditiveBlending
  }));

  // ---------- renderer / camera ----------
  const renderer = new THREE.WebGLRenderer({ antialias:true, alpha:true });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio||1, 2));
  renderer.setSize(1080, 1440);
  sceneEl.appendChild(renderer.domElement);

  const scene = new THREE.Scene();
  scene.background = new THREE.Color(0x05060d);
  scene.add(stars);

  const camera = new THREE.PerspectiveCamera(46, 1080/1440, 0.1, 2000);
  camera.position.set(0, 108, 150);
  camera.lookAt(0, 0, 0);

  // ---------- sun ----------
  const sun = new THREE.Mesh(
    new THREE.SphereGeometry(7.5, 48, 48),
    new THREE.MeshBasicMaterial({ color: 0xffd24a })
  );
  scene.add(sun);

  function glowSprite(color, size, opacity){
    const c = document.createElement('canvas');
    c.width = c.height = 128;
    const g = c.getContext('2d');
    const grad = g.createRadialGradient(64,64,0,64,64,64);
    grad.addColorStop(0, 'rgba(255,255,255,1)');
    grad.addColorStop(0.25, color);
    grad.addColorStop(1, 'rgba(0,0,0,0)');
    g.fillStyle = grad; g.fillRect(0,0,128,128);
    const tex = new THREE.CanvasTexture(c);
    const m = new THREE.SpriteMaterial({ map:tex, transparent:true, opacity, depthWrite:false, blending:THREE.AdditiveBlending });
    const s = new THREE.Sprite(m); s.scale.set(size,size,1);
    return s;
  }
  const glow1 = glowSprite('rgba(255,170,60,0.95)', 50, 0.95);
  const glow2 = glowSprite('rgba(255,120,30,0.5)', 95, 0.55);
  const glow3 = glowSprite('rgba(255,90,20,0.25)', 150, 0.3);
  scene.add(glow1, glow2, glow3);

  // ---------- planets ----------
  // 轨道半径适配 3:4 竖屏，周期严格比例（地球 = 10s）
  const planets = [
    { name:'水星',   color:0x9c8e7c, r:17, period:2.41,  size:1.5, start:300 },
    { name:'金星',   color:0xd9a54a, r:24, period:6.15,  size:2.3, start:130 },
    { name:'地球',   color:0x3d7bd9, r:31, period:10.0,  size:2.5, start:0   },
    { name:'火星',   color:0xc25a35, r:39, period:18.8,  size:1.9, start:215 },
    { name:'木星',   color:0xd7b083, r:58, period:118.6, size:5.4, start:95  },
    { name:'土星',   color:0xe0c98a, r:86, period:294.5, size:4.6, ring:true, start:160 },
    { name:'天王星', color:0x9fe0e6, r:102,period:840,   size:3.2, start:250 },
    { name:'海王星', color:0x4a66d0, r:118,period:1648,  size:3.0, start:35  },
  ];

  // orbit rings: dashed arc + faint fill to make the orbit visible on dark bg
  planets.forEach(p=>{
    const seg = 200;
    const pts = [];
    for (let i=0;i<=seg;i++){
      const a = i/seg * Math.PI*2;
      pts.push(new THREE.Vector3(Math.cos(a)*p.r, 0, Math.sin(a)*p.r));
    }
    const geo = new THREE.BufferGeometry().setFromPoints(pts);
    const line = new THREE.Line(geo, new THREE.LineBasicMaterial({ color:0x3a4a80, transparent:true, opacity:0.75 }));
    scene.add(line);

    const fillGeo = new THREE.RingGeometry(p.r-0.35, p.r+0.35, seg);
    fillGeo.rotateX(-Math.PI/2);
    const fill = new THREE.Mesh(fillGeo, new THREE.MeshBasicMaterial({ color:p.color, side:THREE.DoubleSide, transparent:true, opacity:0.04, depthWrite:false }));
    scene.add(fill);
  });

  // planet meshes
  planets.forEach(p=>{
    const mat = new THREE.MeshStandardMaterial({
      color:p.color, roughness:0.85, metalness:0.05,
      emissive:new THREE.Color(p.color), emissiveIntensity:0.22
    });
    const m = new THREE.Mesh(new THREE.SphereGeometry(p.size, 40, 40), mat);
    scene.add(m);
    p.mesh = m;

    if (p.ring){
      const ringGeo = new THREE.RingGeometry(p.size*1.35, p.size*2.2, 64);
      const ring = new THREE.Mesh(ringGeo, new THREE.MeshBasicMaterial({
        color:0xcbb477, side:THREE.DoubleSide, transparent:true, opacity:0.7
      }));
      ring.rotation.x = Math.PI/2 * 0.86;
      ring.rotation.y = 0.22;
      m.add(ring);
    }

    p.label = document.createElement('div');
    p.label.className = 'planet-label';
    p.label.style.color = '#'+p.color.toString(16).padStart(6,'0');
    p.label.textContent = p.name;
    labelsEl.appendChild(p.label);
    p.worldPos = new THREE.Vector3();
  });

  // sun label
  const sunLabel = document.createElement('div');
  sunLabel.className = 'planet-label';
  sunLabel.style.color = '#ffcf5a';
  sunLabel.textContent = '太阳';
  labelsEl.appendChild(sunLabel);

  // light
  const amb = new THREE.AmbientLight(0x404860, 0.7);
  scene.add(amb);
  const point = new THREE.PointLight(0xffe6a0, 2.4, 0, 0.4);
  scene.add(point);
  const dir = new THREE.DirectionalLight(0xffffff, 0.25);
  dir.position.set(0, 60, 20);
  scene.add(dir);

  const W = 1080, H = 1440;
  const tmpV = new THREE.Vector3();
  const TWO_PI = Math.PI*2;

  window.DUR = 10;
  window.seek = async function(t){
    if (t == null || isNaN(t)) t = 0;
    t = Math.max(0, Math.min(window.DUR, t));

    // sun gentle pulse
    const pulse = 1 + 0.05*Math.sin(t*4);
    glow1.scale.set(50*pulse, 50*pulse, 1);
    glow2.scale.set(95*pulse, 95*pulse, 1);
    glow3.scale.set(150*pulse, 150*pulse, 1);
    sun.scale.setScalar(1 + 0.02*Math.sin(t*3));

    // date counter: 1s = 36.5 days -> 10s = 365
    const day = t * 36.5;
    dayEl.textContent = Math.floor(day);

    planets.forEach(p=>{
      const angle = (p.start * Math.PI/180) + (t/p.period)*TWO_PI;
      const x = Math.cos(angle)*p.r;
      const z = Math.sin(angle)*p.r;
      p.mesh.position.set(x, 0, z);
      p.mesh.rotation.y = (t*0.5);
      p.worldPos.set(x, 0, z);
    });

    renderer.render(scene, camera);

    function placeLabel(el, world, offsetY){
      tmpV.set(world.x, world.y + offsetY, world.z).project(camera);
      if (tmpV.z > 1 || tmpV.z < -1){ el.style.display = 'none'; return; }
      el.style.display = 'block';
      el.style.left = ((tmpV.x*0.5+0.5)*W) + 'px';
      el.style.top  = ((-tmpV.y*0.5+0.5)*H) + 'px';
    }
    planets.forEach(p=>{
      placeLabel(p.label, p.worldPos, p.size + 1.8);
    });
    placeLabel(sunLabel, new THREE.Vector3(0,7,0), 11);
  };

  await window.seek(0);
  window.READY = true;
  </script>
</body>
</html>
```