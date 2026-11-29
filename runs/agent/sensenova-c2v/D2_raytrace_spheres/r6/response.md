

改动：增亮房间背景与彩色面板使玻璃折射倒像可见，增大焦散亮斑并调整位置使其全程可见，去除玻璃球receiveShadow避免变暗，调整曝光与灯光平衡保证后半程不洗白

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
renderer.toneMappingExposure = 0.55;
renderer.setClearColor(0x05070b);
stage.appendChild(renderer.domElement);

RectAreaLightUniformsLib.init();

const scene = new THREE.Scene();
scene.fog = new THREE.Fog(0x05070b, 35, 95);

// Room sphere — moderately bright with colorful panels for reflections/refraction
function roomTexture(){
  const c=document.createElement('canvas'); c.width=2048; c.height=1024;
  const x=c.getContext('2d');
  const g=x.createLinearGradient(0,0,0,1024);
  g.addColorStop(0,'#25303c'); g.addColorStop(0.4,'#101a24'); g.addColorStop(1,'#060a10');
  x.fillStyle=g; x.fillRect(0,0,2048,1024);
  x.fillStyle='rgba(255,255,255,1)';
  x.beginPath(); x.roundRect(860,70,320,110,18); x.fill();
  x.fillStyle='rgba(50,130,255,1)';
  x.beginPath(); x.roundRect(180,280,260,170,16); x.fill();
  x.fillStyle='rgba(255,140,50,1)';
  x.beginPath(); x.roundRect(1540,300,220,150,16); x.fill();
  x.fillStyle='rgba(40,230,130,0.9)';
  x.beginPath(); x.roundRect(580,330,150,100,12); x.fill();
  x.fillStyle='rgba(255,200,100,0.7)';
  x.beginPath(); x.roundRect(1200,400,120,80,10); x.fill();
  x.fillStyle='rgba(180,100,255,0.75)';
  x.beginPath(); x.roundRect(100,480,130,80,12); x.fill();
  const t=new THREE.CanvasTexture(c); t.colorSpace=THREE.SRGBColorSpace; return t;
}
const room=new THREE.Mesh(new THREE.SphereGeometry(85,64,32),
  new THREE.MeshBasicMaterial({map:roomTexture(),side:THREE.BackSide,fog:false}));
scene.add(room);

// Checkerboard floor (dark for contrast)
function checkerTexture(){
  const n=8, s=8*n, c=document.createElement('canvas'); c.width=c.height=s;
  const x=c.getContext('2d');
  for(let i=0;i<n;i++)for(let j=0;j<n;j++){
    x.fillStyle=(i+j)%2?'#181d24':'#0a0b0e';
    x.fillRect(i*(s/n),j*(s/n),s/n+1,s/n+1);
  }
  const t=new THREE.CanvasTexture(c);
  t.colorSpace=THREE.SRGBColorSpace;
  t.wrapS=t.wrapT=THREE.RepeatWrapping; t.anisotropy=16; return t;
}
const floorTex=checkerTexture(); floorTex.repeat.set(18,18);
const floor=new THREE.Mesh(new THREE.PlaneGeometry(200,200),
  new THREE.MeshStandardMaterial({map:floorTex,roughness:0.30,metalness:0.0,envMapIntensity:0.25}));
floor.rotation.x=-Math.PI/2; floor.receiveShadow=true; scene.add(floor);

// Lights
scene.add(new THREE.HemisphereLight(0x3a4550,0x080a0d,0.05));

const spot=new THREE.SpotLight(0xfff6e6, 300, 0, Math.PI*0.17, 0.4, 1.4);
spot.position.set(4,14,2);
spot.castShadow=true;
spot.shadow.mapSize.set(4096,4096);
spot.shadow.camera.near=4; spot.shadow.camera.far=40;
spot.shadow.bias=-0.0002; spot.shadow.normalBias=0.015; spot.shadow.radius=10;
scene.add(spot); scene.add(spot.target);
spot.target.position.set(0,0,0);

// Rect area lights for environment reflections on metal
const r1=new THREE.RectAreaLight(0xffffff, 3.5, 3.6, 1.8);
r1.position.set(0,12,0); r1.lookAt(0,0,0); scene.add(r1);
const r2=new THREE.RectAreaLight(0x4488ff, 4.0, 3.2, 2.2);
r2.position.set(-8,4,-2); r2.lookAt(0,1,0); scene.add(r2);
const r3=new THREE.RectAreaLight(0xff9944, 3.5, 2.8, 2.4);
r3.position.set(8,3.5,-1); r3.lookAt(0,1,0); scene.add(r3);
const r4=new THREE.RectAreaLight(0x22dd77, 2.2, 2.0, 1.4);
r4.position.set(2,3,9); r4.lookAt(0,1,0); scene.add(r4);

// Visible bright panels — for metal reflections and glass refraction visibility
const panelData = [
  { pos:[0,12,0], size:[3.6,1.8], color:0xfff8e8 },
  { pos:[-8,4,-2], size:[3.2,2.2], color:0x4488ff },
  { pos:[8,3.5,-1], size:[2.8,2.4], color:0xff9944 },
  { pos:[2,3.5,9], size:[2.2,1.5], color:0x22dd77 },
  { pos:[-4,4,9], size:[2.0,1.4], color:0xffffff },
  { pos:[5,5.5,8], size:[1.8,1.2], color:0xffeedd },
  { pos:[-9,3,3], size:[1.6,1.2], color:0x8844ff },
  { pos:[9,5,3], size:[1.5,1.0], color:0xff5533 },
];
panelData.forEach(p => {
  const m = new THREE.Mesh(
    new THREE.PlaneGeometry(p.size[0], p.size[1]),
    new THREE.MeshBasicMaterial({color:p.color, fog:false, side:THREE.DoubleSide})
  );
  m.position.set(...p.pos);
  m.lookAt(0, 1.2, 0);
  scene.add(m);
});

// Glass sphere — transmission for refraction of background panels
const glassMat=new THREE.MeshPhysicalMaterial({
  color:0xffffff, transmission:1.0, thickness:2.8, roughness:0.003, ior:1.5,
  attenuationColor:new THREE.Color(0xccddff), attenuationDistance:15,
  specularIntensity:1.0, envMapIntensity:1.3
});
const glass=new THREE.Mesh(new THREE.SphereGeometry(1.4,128,96),glassMat);
glass.position.set(-1.5,1.4,0);
glass.castShadow=true;
scene.add(glass);

// Metal sphere — mirror reflection of environment
const metalMat=new THREE.MeshStandardMaterial({
  color:0xffffff, metalness:1.0, roughness:0.015, envMapIntensity:2.2
});
const metal=new THREE.Mesh(new THREE.SphereGeometry(1.0,128,96),metalMat);
metal.position.set(1.5,1.0,-0.3); metal.castShadow=true; metal.receiveShadow=true; scene.add(metal);

// Caustic decal — large focused bright patch
function causticTexture(){
  const s=512,c=document.createElement('canvas'); c.width=c.height=s;
  const x=c.getContext('2d'); x.clearRect(0,0,s,s);
  const g=x.createRadialGradient(256,256,0,256,256,256);
  g.addColorStop(0,'rgba(255,255,250,1)');
  g.addColorStop(0.03,'rgba(255,255,248,1)');
  g.addColorStop(0.08,'rgba(255,253,238,0.98)');
  g.addColorStop(0.16,'rgba(255,250,220,0.88)');
  g.addColorStop(0.28,'rgba(255,244,200,0.62)');
  g.addColorStop(0.42,'rgba(255,238,180,0.32)');
  g.addColorStop(0.60,'rgba(255,230,155,0.10)');
  g.addColorStop(0.80,'rgba(255,220,130,0.02)');
  g.addColorStop(1,'rgba(255,220,130,0)');
  x.fillStyle=g; x.beginPath(); x.arc(256,256,256,0,7); x.fill();
  x.globalCompositeOperation='lighter';
  function seededRand(seed){let s=seed;return()=>{s=(s*16807)%2147483647;return s/2147483647;};}
  const rand=seededRand(98765);
  for(let i=0;i<24;i++){
    const a=rand()*Math.PI*2;
    const r0=18+rand()*30, r1v=50+rand()*150;
    const ga=x.createLinearGradient(256+Math.cos(a)*r0,256+Math.sin(a)*r0,256+Math.cos(a)*r1v,256+Math.sin(a)*r1v);
    ga.addColorStop(0,'rgba(255,255,250,0.85)');
    ga.addColorStop(0.4,'rgba(255,250,215,0.4)');
    ga.addColorStop(1,'rgba(255,240,180,0)');
    x.strokeStyle=ga; x.lineWidth=1.5+rand()*3.5;
    const mid=a+(rand()-0.5)*0.6, rm=(r0+r1v)/2*(0.85+rand()*0.4);
    x.beginPath();
    x.moveTo(256+Math.cos(a)*r0, 256+Math.sin(a)*r0);
    x.quadraticCurveTo(256+Math.cos(mid)*rm, 256+Math.sin(mid)*rm,
                       256+Math.cos(a+(rand()-0.5)*0.3)*(r1v+rand()*30),
                       256+Math.sin(a+(rand()-0.5)*0.3)*(r1v+rand()*30));
    x.stroke();
  }
  for(let i=0;i<5;i++){
    const start=rand()*Math.PI*2, arc=0.5+rand()*1.2, r=38+rand()*65;
    x.strokeStyle=`rgba(255,255,250,${0.4+rand()*0.35})`;
    x.lineWidth=2+rand()*3;
    x.beginPath(); x.arc(256,256,r,start,start+arc); x.stroke();
  }
  const t=new THREE.CanvasTexture(c); t.colorSpace=THREE.SRGBColorSpace; return t;
}

const causticMat=new THREE.MeshBasicMaterial({map:causticTexture(),transparent:true,
  blending:THREE.AdditiveBlending,depthWrite:false,opacity:3.5,fog:false});
const caustic=new THREE.Mesh(new THREE.PlaneGeometry(3.2,2.4),causticMat);
caustic.rotation.x=-Math.PI/2;
caustic.position.set(-2.8,0.02,1.0);
scene.add(caustic);

// Environment cube map — captured before render
const envRT=new THREE.WebGLCubeRenderTarget(512,{type:THREE.HalfFloatType,
  generateMipmaps:true,minFilter:THREE.LinearMipmapLinearFilter});
const envCam=new THREE.CubeCamera(0.1,200,envRT);

(function captureEnv(){
  const gt=glassMat.transmission; glassMat.transmission=0; glassMat.needsUpdate=true;
  caustic.visible=false;
  envCam.position.set(0,2.0,0);
  envCam.update(renderer,scene);
  caustic.visible=true;
  glassMat.transmission=gt; glassMat.needsUpdate=true;
})();

scene.environment = envRT.texture;

// Camera — slow half-circle orbit around both spheres
const camera=new THREE.PerspectiveCamera(34,1080/1440,0.1,300);
const target=new THREE.Vector3(-0.2,1.15,0);

function placeCamera(t){
  const p=t/window.DUR;
  const a=-Math.PI/2 + p*Math.PI;
  const R=11.5;
  const y=4.4 + 0.3*Math.sin(p*Math.PI);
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