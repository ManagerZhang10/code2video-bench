

改动：拉远相机使两球完整入画、加深棋盘格颜色避免过曝、加大并提亮地面焦散亮斑、收紧聚光灯使软阴影更明显、移除多余的漂浮亮板

```html
<!doctype html>
<html lang="zh">
<head>
<meta charset="utf-8">
<title>光线追踪</title>
<style>
html,body{margin:0;padding:0;width:100vw;height:100vh;overflow:hidden;background:#000;}
#stage{position:fixed;left:50%;top:50%;transform:translate(-50%,-50%);width:1080px;height:1440px;overflow:hidden;}
canvas{display:block;width:1080px;height:1440px;}
#ui{position:absolute;left:0;top:0;width:1080px;height:1440px;pointer-events:none;
     font-family:"PingFang SC","Microsoft YaHei",sans-serif;color:#fff;}
.kicker{position:absolute;left:74px;top:72px;font-size:25px;letter-spacing:3px;color:#9aa6b4;}
.title{position:absolute;left:70px;top:124px;font-size:104px;font-weight:800;letter-spacing:8px;
       text-shadow:0 4px 24px rgba(0,0,0,.55);}
.subtitle{position:absolute;left:78px;top:262px;font-size:40px;letter-spacing:6px;color:#e6edf4;
       text-shadow:0 2px 14px rgba(0,0,0,.5);}
.subtitle b{color:#ff3b30;font-weight:700;}
</style>
</head>
<body>
<div id="stage">
  <div id="ui">
    <div class="kicker">11 — 测试 · 光学渲染</div>
    <div class="title">光线追踪</div>
    <div class="subtitle">反射、折射与<b>焦散</b></div>
  </div>
</div>

<script type="importmap">
{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js","three/addons/":"https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/"}}
</script>

<script type="module">
import * as THREE from 'three';
import { RectAreaLightUniformsLib } from 'three/addons/lights/RectAreaLightUniformsLib.js';

const stage = document.getElementById('stage');
const ui    = document.getElementById('ui');

const renderer = new THREE.WebGLRenderer({ antialias:true });
renderer.setPixelRatio(1);
renderer.setSize(1080, 1440);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 0.95;
renderer.setClearColor(0x080c12);
stage.appendChild(renderer.domElement);

RectAreaLightUniformsLib.init();

const scene = new THREE.Scene();
scene.fog = new THREE.Fog(0x080c12, 35, 110);

// Room sphere with painted softboxes for reflections
function roomTexture(){
  const c=document.createElement('canvas'); c.width=2048; c.height=1024;
  const x=c.getContext('2d');
  const g=x.createLinearGradient(0,0,0,1024);
  g.addColorStop(0,'#3a4f66'); g.addColorStop(0.35,'#1c2632'); g.addColorStop(1,'#090c11');
  x.fillStyle=g; x.fillRect(0,0,2048,1024);
  // Main overhead softbox reflection
  x.fillStyle='rgba(255,255,255,0.95)';
  x.beginPath(); x.roundRect(880,140,280,100,20); x.fill();
  // Left blue panel
  x.fillStyle='rgba(120,180,255,0.75)';
  x.beginPath(); x.roundRect(200,350,200,120,16); x.fill();
  // Right warm panel
  x.fillStyle='rgba(255,190,120,0.65)';
  x.beginPath(); x.roundRect(1600,380,180,100,16); x.fill();
  // Extra dim accent lights
  x.fillStyle='rgba(255,200,150,0.3)';
  x.beginPath(); x.roundRect(500,500,80,50,10); x.fill();
  x.fillStyle='rgba(180,220,255,0.25)';
  x.beginPath(); x.roundRect(1350,520,90,55,10); x.fill();
  const t=new THREE.CanvasTexture(c); t.colorSpace=THREE.SRGBColorSpace; return t;
}
const room=new THREE.Mesh(new THREE.SphereGeometry(85,64,32),
  new THREE.MeshBasicMaterial({map:roomTexture(),side:THREE.BackSide,fog:false}));
scene.add(room);

// Darker checkerboard floor
function checkerTexture(){
  const n=8, s=8*n, c=document.createElement('canvas'); c.width=c.height=s;
  const x=c.getContext('2d');
  for(let i=0;i<n;i++)for(let j=0;j<n;j++){
    x.fillStyle=(i+j)%2?'#50555f':'#1a1d24';
    x.fillRect(i*(s/n),j*(s/n),s/n+1,s/n+1);
  }
  const t=new THREE.CanvasTexture(c);
  t.colorSpace=THREE.SRGBColorSpace;
  t.wrapS=t.wrapT=THREE.RepeatWrapping; t.anisotropy=16; return t;
}
const floorTex=checkerTexture(); floorTex.repeat.set(20,20);
const floor=new THREE.Mesh(new THREE.PlaneGeometry(200,200),
  new THREE.MeshStandardMaterial({map:floorTex,roughness:0.28,metalness:0.0,envMapIntensity:0.5}));
floor.rotation.x=-Math.PI/2; floor.receiveShadow=true; scene.add(floor);

// Lights
scene.add(new THREE.HemisphereLight(0x7a8ea6,0x12161c,0.35));

// Key spot light - tight cone for visible soft shadow
const spot=new THREE.SpotLight(0xfff6e6, 1200, 0, Math.PI*0.20, 0.5, 1.4);
spot.position.set(5,12,3);
spot.castShadow=true;
spot.shadow.mapSize.set(4096,4096);
spot.shadow.camera.near=4; spot.shadow.camera.far=35;
spot.shadow.bias=-0.0002; spot.shadow.normalBias=0.015; spot.shadow.radius=5;
scene.add(spot); scene.add(spot.target);
spot.target.position.set(0,0,0);

// Rect area lights for environment reflections on surfaces
const r1=new THREE.RectAreaLight(0xffffff, 15, 8, 4);
r1.position.set(0,11,0); r1.lookAt(0,0,0); scene.add(r1);
const r2=new THREE.RectAreaLight(0x7ab4ff, 6, 5, 5);
r2.position.set(-10,5,-3); r2.lookAt(0,1,0); scene.add(r2);
const r3=new THREE.RectAreaLight(0xffbe80, 5, 4, 4);
r3.position.set(10,4,-2); r3.lookAt(0,1,0); scene.add(r3);

// Visible softbox panel (high, small in frame)
const softbox=new THREE.Mesh(new THREE.PlaneGeometry(8,4),
  new THREE.MeshBasicMaterial({color:0xfff8e8,fog:false}));
softbox.position.set(0,11,0); softbox.lookAt(0,0,0); scene.add(softbox);

// Glass sphere
const glassMat=new THREE.MeshPhysicalMaterial({
  color:0xffffff, transmission:1, thickness:2.0, roughness:0.01, ior:1.52,
  attenuationColor:new THREE.Color(0xc8e4ff), attenuationDistance:7,
  specularIntensity:1.0, envMapIntensity:1.2, clearcoat:1, clearcoatRoughness:0.0
});
const glass=new THREE.Mesh(new THREE.SphereGeometry(1.4,128,96),glassMat);
glass.position.set(-1.5,1.4,0); glass.castShadow=true; glass.receiveShadow=true; scene.add(glass);

// Metal sphere
const metalMat=new THREE.MeshStandardMaterial({
  color:0xffffff, metalness:1.0, roughness:0.025, envMapIntensity:1.6
});
const metal=new THREE.Mesh(new THREE.SphereGeometry(1.0,128,96),metalMat);
metal.position.set(1.4,1.0,-0.2); metal.castShadow=true; metal.receiveShadow=true; scene.add(metal);

// Caustic decal - bright focused light spot under glass ball
function causticTexture(){
  const s=512,c=document.createElement('canvas'); c.width=c.height=s;
  const x=c.getContext('2d'); x.clearRect(0,0,s,s);
  // Intense core
  const g=x.createRadialGradient(256,256,0,256,256,256);
  g.addColorStop(0,'rgba(255,255,252,1)');
  g.addColorStop(0.06,'rgba(255,255,245,1)');
  g.addColorStop(0.15,'rgba(255,252,230,0.95)');
  g.addColorStop(0.30,'rgba(255,245,200,0.7)');
  g.addColorStop(0.50,'rgba(255,235,170,0.35)');
  g.addColorStop(0.75,'rgba(255,225,140,0.08)');
  g.addColorStop(1,'rgba(255,215,120,0)');
  x.fillStyle=g; x.beginPath(); x.arc(256,256,256,0,7); x.fill();
  // Web-like caustic patterns
  x.globalCompositeOperation='lighter';
  function seededRand(seed){let s=seed;return()=>{s=(s*16807)%2147483647;return s/2147483647;};}
  const rand=seededRand(12345);
  for(let i=0;i<24;i++){
    const a=rand()*Math.PI*2;
    const r0=30+rand()*50, r1v=80+rand()*170;
    const ga=x.createLinearGradient(256+Math.cos(a)*r0,256+Math.sin(a)*r0,256+Math.cos(a)*r1v,256+Math.sin(a)*r1v);
    ga.addColorStop(0,'rgba(255,255,245,0.8)');
    ga.addColorStop(0.5,'rgba(255,250,210,0.4)');
    ga.addColorStop(1,'rgba(255,240,180,0)');
    x.strokeStyle=ga; x.lineWidth=1.5+rand()*4;
    const mid=a+(rand()-0.5)*0.6, rm=(r0+r1v)/2*(0.85+rand()*0.4);
    x.beginPath();
    x.moveTo(256+Math.cos(a)*r0, 256+Math.sin(a)*r0);
    x.quadraticCurveTo(256+Math.cos(mid)*rm, 256+Math.sin(mid)*rm,
                       256+Math.cos(a+(rand()-0.5)*0.3)*(r1v+rand()*40),
                       256+Math.sin(a+(rand()-0.5)*0.3)*(r1v+rand()*40));
    x.stroke();
  }
  // Bright inner arcs
  for(let i=0;i<5;i++){
    const start=rand()*Math.PI*2, arc=0.5+rand()*1.2, r=50+rand()*80;
    x.strokeStyle=`rgba(255,255,250,${0.4+rand()*0.3})`;
    x.lineWidth=2+rand()*3;
    x.beginPath(); x.arc(256,256,r,start,start+arc); x.stroke();
  }
  const t=new THREE.CanvasTexture(c); t.colorSpace=THREE.SRGBColorSpace; return t;
}

const causticMat=new THREE.MeshBasicMaterial({map:causticTexture(),transparent:true,
  blending:THREE.AdditiveBlending,depthWrite:false,opacity:1.4,fog:false});
const caustic=new THREE.Mesh(new THREE.PlaneGeometry(4.0,3.0),causticMat);
caustic.rotation.x=-Math.PI/2;
// Light from (5,12,3), glass ball at (-1.5,1.4,0). Caustic below ball, shifted away from light
caustic.position.set(-3.5,0.015,0.6);
scene.add(caustic);

// Secondary glow ring for caustic
const ringMat=new THREE.MeshBasicMaterial({color:0xffecc8, transparent:true,
  blending:THREE.AdditiveBlending, depthWrite:false, opacity:0.3, fog:false});
const ring=new THREE.Mesh(new THREE.RingGeometry(1.1,1.7,64),ringMat);
ring.rotation.x=-Math.PI/2; ring.position.set(-3.0,0.013,0.4); scene.add(ring);

// Environment cube map
const envRT=new THREE.WebGLCubeRenderTarget(512,{type:THREE.HalfFloatType,
  generateMipmaps:true,minFilter:THREE.LinearMipmapLinearFilter});
const envCam=new THREE.CubeCamera(0.1,200,envRT);

(function captureEnv(){
  const gt=glassMat.transmission; glassMat.transmission=0; glassMat.needsUpdate=true;
  caustic.visible=false; ring.visible=false;
  envCam.position.set(0,1.8,0);
  envCam.update(renderer,scene);
  caustic.visible=true; ring.visible=true;
  glassMat.transmission=gt; glassMat.needsUpdate=true;
})();

scene.environment = envRT.texture;

// Camera - further back, slight elevation to see floor/caustic/shadow
const camera=new THREE.PerspectiveCamera(36,1080/1440,0.1,300);
const target=new THREE.Vector3(-0.15,1.5,0);

function placeCamera(t){
  const p=t/window.DUR;
  const a=-1.1 + p*2.2;
  const R=12;
  const y=3.8 + 0.6*Math.sin(p*Math.PI);
  camera.position.set(Math.sin(a)*R, y, Math.cos(a)*R);
  camera.lookAt(target);
}

function render(t){
  placeCamera(t);
  renderer.render(scene,camera);
  ui.style.opacity = Math.min(1, Math.max(0, (t-0.15)/0.7));
}

window.DUR = 10;
window.seek = async (t)=>{ render(t); };
render(0);
window.READY = true;
</script>
</body>
</html>
```