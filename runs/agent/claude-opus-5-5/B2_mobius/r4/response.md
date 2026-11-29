改动：放大「起点（正面）/此刻在背面」标签，加粗并延长穿过带子的法向虚线；第一圈停留期间，在背面小点处加一个可透过带子看见的橙色虚线环，让“停在背面”一眼可辨。

```html
<!DOCTYPE html>
<html lang="zh">
<head>
<meta charset="utf-8">
<title>05 莫比乌斯带</title>
<style>
  html,body{margin:0;padding:0;width:1080px;height:1440px;overflow:hidden;background:#140f22;}
  #stage{position:relative;width:1080px;height:1440px;overflow:hidden;
    background:radial-gradient(ellipse at 50% 48%,#2e2350 0%,#1b1430 55%,#100b1c 100%);
    font-family:"PingFang SC","Noto Sans SC","Microsoft YaHei","Hiragino Sans GB",sans-serif;color:#f3eeff;}
  canvas{position:absolute;left:0;top:0;width:1080px;height:1440px;display:block;}
  .hud{position:absolute;left:0;top:0;width:100%;height:100%;pointer-events:none;}
  #tag{position:absolute;left:72px;top:64px;font-size:26px;letter-spacing:3px;color:#b9a9e0;opacity:.9;}
  #title{position:absolute;left:72px;top:112px;font-size:96px;font-weight:800;letter-spacing:6px;color:#fbf8ff;}
  #sub{position:absolute;left:76px;top:236px;font-size:38px;color:#d8cdf3;letter-spacing:2px;}
  #sub b{color:#ff4a4a;font-weight:800;}
  #lap{position:absolute;left:0;width:100%;top:1150px;text-align:center;font-size:44px;color:#e9e1ff;letter-spacing:3px;}
  #note{position:absolute;left:0;width:100%;top:1218px;text-align:center;font-size:34px;color:#ffb36b;letter-spacing:2px;}
  #big{position:absolute;left:0;width:100%;top:1160px;text-align:center;font-size:150px;font-weight:900;color:#ff9a3c;
    text-shadow:0 0 40px rgba(255,140,40,.7);letter-spacing:8px;opacity:0;}
  #counter{position:absolute;right:72px;top:250px;font-size:30px;color:#ffb36b;font-variant-numeric:tabular-nums;}
</style>
<script type="importmap">{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js","three/addons/":"https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/"}}</script>
</head>
<body>
<div id="stage">
  <div class="hud">
    <div id="tag">05 — 测试 · 数学概念</div>
    <div id="title">莫比乌斯带</div>
    <div id="sub">只有<b>一个面</b>，走两圈才回到原处</div>
    <div id="counter">0.00 圈</div>
    <div id="lap"></div>
    <div id="note"></div>
    <div id="big">2 圈</div>
  </div>
</div>
<script type="module">
import * as THREE from 'three';

window.DUR = 10;
const W = 1080, H = 1440;
const stage = document.getElementById('stage');
const renderer = new THREE.WebGLRenderer({antialias:true, alpha:true, preserveDrawingBuffer:true});
renderer.setPixelRatio(1);
renderer.setSize(W, H);
renderer.setClearColor(0x000000, 0);
stage.insertBefore(renderer.domElement, stage.firstChild);

const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(40, W/H, 0.1, 100);
camera.position.set(0, 5.4, 9.6);
camera.lookAt(0, -0.25, 0);

scene.add(new THREE.AmbientLight(0xcbb8ff, 0.35));
scene.add(new THREE.HemisphereLight(0xeee4ff, 0x2a1f48, 0.9));
const d1 = new THREE.DirectionalLight(0xe2d4ff, 1.6); d1.position.set(4, 8, 6); scene.add(d1);
const d2 = new THREE.DirectionalLight(0xa58cff, 0.8); d2.position.set(-6, -3, -4); scene.add(d2);
const d3 = new THREE.DirectionalLight(0xffe6f4, 0.4); d3.position.set(0, 2, -8); scene.add(d3);

const world = new THREE.Group();
scene.add(world);

const R = 2.0, HW = 0.68, OFF = 0.045;
function P(u, v){
  const r = R + v*HW*Math.cos(u/2);
  return new THREE.Vector3(r*Math.cos(u), v*HW*Math.sin(u/2), r*Math.sin(u));
}
function N(u){
  const du = new THREE.Vector3(-R*Math.sin(u), 0, R*Math.cos(u));
  const dv = new THREE.Vector3(HW*Math.cos(u/2)*Math.cos(u), HW*Math.sin(u/2), HW*Math.cos(u/2)*Math.sin(u));
  return new THREE.Vector3().crossVectors(du, dv).normalize();
}
function pathPt(u){ return P(u,0).add(N(u).multiplyScalar(OFF)); }

const NU = 480, NV = 24;
const pos = [], idx = [];
for (let i=0;i<=NU;i++){
  const u = i/NU*Math.PI*2;
  for (let j=0;j<=NV;j++){
    const v = -1 + 2*j/NV;
    const p = P(u,v); pos.push(p.x,p.y,p.z);
  }
}
for (let i=0;i<NU;i++) for (let j=0;j<NV;j++){
  const a=i*(NV+1)+j, b=(i+1)*(NV+1)+j;
  idx.push(a,b,a+1, b,b+1,a+1);
}
const bandGeo = new THREE.BufferGeometry();
bandGeo.setAttribute('position', new THREE.Float32BufferAttribute(pos,3));
bandGeo.setIndex(idx);
bandGeo.computeVertexNormals();
const bandMat = new THREE.MeshStandardMaterial({color:0xc9b6f2, roughness:0.55, metalness:0.05, side:THREE.DoubleSide});
const band = new THREE.Mesh(bandGeo, bandMat);
world.add(band);

const edgePts = [];
for (let i=0;i<=600;i++){ edgePts.push(P(i/600*Math.PI*4, 1)); }
const edge = new THREE.Mesh(
  new THREE.TubeGeometry(new THREE.CatmullRomCurve3(edgePts,true), 600, 0.018, 6, true),
  new THREE.MeshStandardMaterial({color:0x8f78d6, roughness:0.4})
);
world.add(edge);

const TS = 900, RS = 8;
const tp = [];
for (let i=0;i<=TS;i++) tp.push(pathPt(i/TS*Math.PI*4));
const trailGeo = new THREE.TubeGeometry(new THREE.CatmullRomCurve3(tp,false), TS, 0.034, RS, false);
const trail = new THREE.Mesh(trailGeo, new THREE.MeshBasicMaterial({color:0xff8a2a}));
world.add(trail);

const startPos = pathPt(0), startN = N(0), base0 = P(0,0);
const ring = new THREE.Mesh(new THREE.TorusGeometry(0.13, 0.022, 10, 40),
  new THREE.MeshBasicMaterial({color:0xffffff}));
ring.position.copy(startPos);
ring.lookAt(startPos.clone().add(startN));
world.add(ring);

// normal connector through the band (thick dashed tube segments, drawn on top)
const CL = 0.75;
const connMat = new THREE.MeshBasicMaterial({color:0xffffff, transparent:true, opacity:0, depthTest:false});
const conn = new THREE.Group();
for (let i=0;i<12;i++){
  const a = -CL + (2*CL)*i/12, b = a + (2*CL)/12*0.55;
  const pa = base0.clone().add(startN.clone().multiplyScalar(a));
  const pb = base0.clone().add(startN.clone().multiplyScalar(b));
  const seg = new THREE.Mesh(new THREE.CylinderGeometry(0.014,0.014,pa.distanceTo(pb),6), connMat);
  seg.position.copy(pa).add(pb).multiplyScalar(0.5);
  seg.quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0), startN.clone());
  seg.renderOrder = 12;
  conn.add(seg);
}
world.add(conn);

// back-side x-ray marker (dashed orange ring visible through the band)
const backMat = new THREE.MeshBasicMaterial({color:0xffa040, transparent:true, opacity:0, depthTest:false});
const backMark = new THREE.Group();
for (let i=0;i<12;i++){
  const arc = new THREE.Mesh(new THREE.TorusGeometry(0.2, 0.02, 6, 8, Math.PI*2/12*0.6), backMat);
  arc.rotation.z = i*Math.PI*2/12;
  arc.renderOrder = 12;
  backMark.add(arc);
}
const backPos = pathPt(Math.PI*2);
backMark.position.copy(backPos);
backMark.lookAt(backPos.clone().add(N(Math.PI*2)));
world.add(backMark);

function textSprite(txt, color){
  const c = document.createElement('canvas'); c.width=768; c.height=160;
  const g = c.getContext('2d');
  g.font = 'bold 84px "PingFang SC","Noto Sans SC","Microsoft YaHei",sans-serif';
  g.textAlign='center'; g.textBaseline='middle';
  g.lineWidth = 14; g.strokeStyle='rgba(20,12,36,0.9)'; g.strokeText(txt,384,80);
  g.fillStyle=color; g.fillText(txt,384,80);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
  const s = new THREE.Sprite(new THREE.SpriteMaterial({map:t, transparent:true, depthTest:false, opacity:0}));
  s.scale.set(2.5,0.52,1); s.renderOrder = 13;
  return s;
}
const lblTop = textSprite('起点（正面）', '#ffffff');
lblTop.position.copy(base0.clone().add(startN.clone().multiplyScalar(CL+0.3)));
world.add(lblTop);
const lblBot = textSprite('此刻在背面', '#ffb36b');
lblBot.position.copy(base0.clone().add(startN.clone().multiplyScalar(-CL-0.3)));
world.add(lblBot);

function glowTex(){
  const c = document.createElement('canvas'); c.width=c.height=128;
  const g = c.getContext('2d');
  const gr = g.createRadialGradient(64,64,0,64,64,64);
  gr.addColorStop(0,'rgba(255,255,240,1)');
  gr.addColorStop(0.25,'rgba(255,200,120,0.85)');
  gr.addColorStop(0.6,'rgba(255,130,40,0.25)');
  gr.addColorStop(1,'rgba(255,120,30,0)');
  g.fillStyle=gr; g.fillRect(0,0,128,128);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}
const dot = new THREE.Mesh(new THREE.SphereGeometry(0.075, 24, 16), new THREE.MeshBasicMaterial({color:0xfffbe8}));
world.add(dot);
const glow = new THREE.Sprite(new THREE.SpriteMaterial({map:glowTex(), blending:THREE.AdditiveBlending, depthTest:false, transparent:true}));
glow.scale.set(0.75,0.75,1);
glow.renderOrder = 10;
world.add(glow);
const pulse = new THREE.Sprite(new THREE.SpriteMaterial({map:glowTex(), blending:THREE.AdditiveBlending, depthTest:false, transparent:true, opacity:0}));
pulse.renderOrder = 11;
world.add(pulse);

const lapEl = document.getElementById('lap'), noteEl = document.getElementById('note'),
      bigEl = document.getElementById('big'), cntEl = document.getElementById('counter');

const clamp=(x,a,b)=>Math.max(a,Math.min(b,x));
const smooth=(e0,e1,x)=>{const k=clamp((x-e0)/(e1-e0),0,1);return k*k*(3-2*k);};
const T0 = 0.8, TA = 4.5, TB = 5.9, T1 = 8.6;
const ray = new THREE.Raycaster();

const ease = k => k - Math.sin(2*Math.PI*k)/(2*Math.PI)*0.6;
function progress(t){
  if (t <= T0) return 0;
  if (t < TA) return 0.5*ease((t-T0)/(TA-T0));
  if (t < TB) return 0.5;
  if (t < T1) return 0.5 + 0.5*ease((t-TB)/(T1-TB));
  return 1;
}

function render(t){
  world.rotation.y = -0.55 + t*0.22;
  world.rotation.z = 0.08*Math.sin(t*0.6);
  world.updateMatrixWorld(true);

  const p = progress(t);
  const u = p*Math.PI*4;
  const dp = pathPt(u);
  dot.position.copy(dp);
  glow.position.copy(dp);
  dot.visible = glow.visible = t >= T0-0.4;
  const dIn = smooth(T0-0.4, T0, t);
  dot.scale.setScalar(Math.max(0.001,dIn));

  const wp = dp.clone().applyMatrix4(world.matrixWorld);
  const dir = wp.clone().sub(camera.position);
  const dist = dir.length(); dir.normalize();
  ray.set(camera.position, dir); ray.far = dist - 0.08;
  const hidden = ray.intersectObject(band, false).length > 0;
  glow.material.opacity = (hidden ? 0.35 : 1.0) * Math.max(dIn,0.001);
  const s = (hidden ? 0.55 : 0.7) + 0.08*Math.sin(t*9);
  glow.scale.set(s,s,1);

  trail.geometry.setDrawRange(0, Math.floor(p*TS)*RS*6);

  const ann = smooth(TA-0.1, TA+0.3, t) * (1 - smooth(TB-0.2, TB+0.2, t));
  connMat.opacity = ann*0.95;
  lblTop.material.opacity = ann;
  lblBot.material.opacity = ann;
  backMat.opacity = ann;
  backMark.scale.setScalar(1 + 0.12*Math.sin(t*6));
  backMark.rotation.z += 0; // orientation set via lookAt

  let pa = 0, ps = 0.6;
  if (t > TA-0.1 && t < TA+1.0){ const k=(t-TA+0.1)/1.1; pa = Math.sin(Math.PI*k)*(hidden?0.5:1); ps = 0.6+1.2*k; }
  if (t > T1-0.05){ const k=clamp((t-T1+0.05)/1.2,0,1); pa = Math.max(pa, Math.sin(Math.PI*Math.min(k,1))); ps = 0.6+1.4*k; }
  pulse.position.copy(dp);
  pulse.material.opacity = pa*0.9;
  pulse.scale.set(ps,ps,1);

  const laps = p*2;
  cntEl.textContent = laps.toFixed(2) + ' 圈';
  cntEl.style.opacity = smooth(T0-0.5, T0, t);
  let lap='', note='';
  if (t >= T0-0.3 && t < TA){ lap='第 1 圈'; note='沿中线出发（白圈为起点）'; }
  else if (t >= TA && t < TB){ lap='第 1 圈结束'; note='没回到起点，而是到了它的「背面」！'; }
  else if (t >= TB && t < T1){ lap='第 2 圈'; note='同一个面，继续前进'; }
  lapEl.textContent = lap; noteEl.textContent = note;
  const showLap = t < T1 ? smooth(T0-0.4,T0,t) : 1 - smooth(T1, T1+0.3, t);
  lapEl.style.opacity = showLap; noteEl.style.opacity = showLap;

  const bk = smooth(T1, T1+0.5, t);
  bigEl.style.opacity = bk;
  bigEl.style.transform = `scale(${0.7+0.3*bk + 0.03*Math.sin(Math.max(0,t-T1)*4)*bk})`;

  ring.scale.setScalar(1 + 0.15*Math.sin(t*4));
  renderer.render(scene, camera);
}

window.seek = async (t) => { render(clamp(t,0,window.DUR)); };

(async () => {
  try { await document.fonts.ready; } catch(e){}
  render(0);
  window.READY = true;
})();
</script>
</body>
</html>
```