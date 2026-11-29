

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

// ---------- renderer ----------
const renderer = new THREE.WebGLRenderer({ antialias:true });
renderer.setPixelRatio(1);
renderer.setSize(1080, 1440);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.05;
renderer.setClearColor(0x0b0f15);
stage.appendChild(renderer.domElement);

RectAreaLightUniformsLib.init();

// ---------- scene ----------
const scene = new THREE.Scene();
scene.fog = new THREE.Fog(0x10161f, 45, 120);

// room (gradient sphere) for background / reflections
function roomTexture(){
  const c=document.createElement('canvas'); c.width=8; c.height=512;
  const x=c.getContext('2d');
  const g=x.createLinearGradient(0,0,0,512);
  g.addColorStop(0,'#33465c'); g.addColorStop(0.45,'#1b2531'); g.addColorStop(1,'#0a0e14');
  x.fillStyle=g; x.fillRect(0,0,8,512);
  const t=new THREE.CanvasTexture(c); t.colorSpace=THREE.SRGBColorSpace; return t;
}
const room=new THREE.Mesh(new THREE.SphereGeometry(90,32,16),
  new THREE.MeshBasicMaterial({map:roomTexture(),side:THREE.BackSide,fog:false}));
scene.add(room);

// checkerboard floor
function checkerTexture(){
  const n=8, s=8*n, c=document.createElement('canvas'); c.width=c.height=s;
  const x=c.getContext('2d');
  for(let i=0;i<n;i++)for(let j=0;j<n;j++){
    x.fillStyle=(i+j)%2?'#eaeaea':'#22242a';
    x.fillRect(i*(s/n),j*(s/n),s/n+1,s/n+1);
  }
  const t=new THREE.CanvasTexture(c);
  t.colorSpace=THREE.SRGBColorSpace;
  t.wrapS=t.wrapT=THREE.RepeatWrapping; t.anisotropy=16; return t;
}
const floorTex=checkerTexture(); floorTex.repeat.set(28,28);
const floor=new THREE.Mesh(new THREE.PlaneGeometry(200,200),
  new THREE.MeshStandardMaterial({map:floorTex,roughness:0.4,metalness:0.0,envMapIntensity:0.55}));
floor.rotation.x=-Math.PI/2; floor.receiveShadow=true; scene.add(floor);

// ---------- lights ----------
scene.add(new THREE.HemisphereLight(0x9fb3cc,0x1c2229,0.6));

const spot=new THREE.SpotLight(0xfff3de, 650, 0, Math.PI*0.24, 1.0, 2.0);
spot.position.set(4,10,5);
spot.castShadow=true;
spot.shadow.mapSize.set(2048,2048);
spot.shadow.camera.near=2; spot.shadow.camera.far=40;
spot.shadow.bias=-0.0004; spot.shadow.normalBias=0.03; spot.shadow.radius=3;
scene.add(spot); scene.add(spot.target);

const r1=new THREE.RectAreaLight(0xffffff, 24, 7, 4);
r1.position.set(0,9,2.5); r1.lookAt(0,0,0); scene.add(r1);
const r2=new THREE.RectAreaLight(0xbcd4ff, 9, 6, 6);
r2.position.set(-8,5,-6); r2.lookAt(0,1,0); scene.add(r2);
const r3=new THREE.RectAreaLight(0xffc9a0, 6, 5, 5);
r3.position.set(8,4,-5); r3.lookAt(0,1,0); scene.add(r3);

// visible softboxes (bright panels) so reflections show a light source
function panel(col,pos){
  const p=new THREE.Mesh(new THREE.PlaneGeometry(1,1),new THREE.MeshBasicMaterial({color:col,fog:false}));
  p.position.set(...pos); p.lookAt(0,1,0); scene.add(p); return p;
}
const p1=new THREE.Mesh(new THREE.PlaneGeometry(7,4),new THREE.MeshBasicMaterial({color:0xffffff,fog:false}));
p1.position.set(0,9,2.5); p1.lookAt(0,0,0); scene.add(p1);
panel(0x9ec6ff,[-8,5,-6]);
panel(0xffb877,[8,4,-5]);

// ---------- spheres ----------
const glassMat=new THREE.MeshPhysicalMaterial({
  color:0xffffff, transmission:1, thickness:2.4, roughness:0.02, ior:1.48,
  attenuationColor:new THREE.Color(0xbfe0ff), attenuationDistance:6,
  specularIntensity:1.0, envMapIntensity:1.3, clearcoat:1, clearcoatRoughness:0.02
});
const glass=new THREE.Mesh(new THREE.SphereGeometry(1.5,128,96),glassMat);
glass.position.set(-1.9,1.5,0.2); glass.castShadow=true; glass.receiveShadow=true; scene.add(glass);

const metalMat=new THREE.MeshStandardMaterial({
  color:0xffffff, metalness:1.0, roughness:0.03, envMapIntensity:1.45
});
const metal=new THREE.Mesh(new THREE.SphereGeometry(1.05,128,96),metalMat);
metal.position.set(1.7,1.05,-0.25); metal.castShadow=true; metal.receiveShadow=true; scene.add(metal);

// ---------- caustic decal ----------
function causticTexture(){
  const s=512,c=document.createElement('canvas'); c.width=c.height=s;
  const x=c.getContext('2d'); x.clearRect(0,0,s,s);
  const g=x.createRadialGradient(s/2,s/2,0,s/2,s/2,s/2);
  g.addColorStop(0,'rgba(255,255,255,1)');
  g.addColorStop(0.10,'rgba(255,253,240,0.95)');
  g.addColorStop(0.28,'rgba(255,242,200,0.6)');
  g.addColorStop(0.58,'rgba(255,228,158,0.2)');
  g.addColorStop(1,'rgba(255,214,130,0)');
  x.fillStyle=g; x.beginPath(); x.arc(s/2,s/2,s/2,0,7); x.fill();
  x.globalCompositeOperation='lighter';
  for(let i=0;i<16;i++){
    const a=(i/16)*Math.PI*2;
    const r0=55+(i%3)*18, r1v=190+(i%4)*30;
    const gr=x.createLinearGradient(s/2+Math.cos(a)*r0,s/2+Math.sin(a)*r0,s/2+Math.cos(a)*r1v,s/2+Math.sin(a)*r1v);
    gr.addColorStop(0,'rgba(255,255,245,0.55)');
    gr.addColorStop(1,'rgba(255,240,180,0)');
    x.strokeStyle=gr; x.lineWidth=5;
    const mid=a+0.35, rm=(r0+r1v)/2*1.06;
    x.beginPath();
    x.moveTo(s/2+Math.cos(a)*r0, s/2+Math.sin(a)*r0);
    x.quadraticCurveTo(s/2+Math.cos(mid)*rm, s/2+Math.sin(mid)*rm,
                       s/2+Math.cos(a+0.18)*r1v, s/2+Math.sin(a+0.18)*r1v);
    x.stroke();
  }
  const t=new THREE.CanvasTexture(c); t.colorSpace=THREE.SRGBColorSpace; return t;
}
const caustic=new THREE.Mesh(new THREE.PlaneGeometry(2.5,1.75),
  new THREE.MeshBasicMaterial({map:causticTexture(),transparent:true,
    blending:THREE.AdditiveBlending,depthWrite:false,opacity:0.9,fog:false}));
caustic.rotation.x=-Math.PI/2; caustic.position.set(-2.55,0.014,-0.45); scene.add(caustic);

// ---------- environment cube captures (static scene, done once) ----------
const envRT=new THREE.WebGLCubeRenderTarget(512,{type:THREE.HalfFloatType,
  generateMipmaps:true,minFilter:THREE.LinearMipmapLinearFilter});
const envCam=new THREE.CubeCamera(0.1,200,envRT);
const metalRT=new THREE.WebGLCubeRenderTarget(256,{type:THREE.HalfFloatType,
  generateMipmaps:true,minFilter:THREE.LinearMipmapLinearFilter});
const metalCam=new THREE.CubeCamera(0.1,200,metalRT);

function capture(cam,pos,hideObj){
  cam.position.copy(pos);
  const gt=glassMat.transmission; glassMat.transmission=0; glassMat.needsUpdate=true;
  if(hideObj) hideObj.visible=false;
  cam.update(renderer,scene);
  if(hideObj) hideObj.visible=true;
  glassMat.transmission=gt; glassMat.needsUpdate=true;
}
capture(envCam, new THREE.Vector3(0,2,0), null);
capture(metalCam, metal.position.clone(), metal);

scene.environment = envRT.texture;
metalMat.envMap = metalRT.texture;
metalMat.envMapIntensity = 1.45;
metalMat.needsUpdate = true;

// ---------- camera ----------
const camera=new THREE.PerspectiveCamera(42,1080/1440,0.1,300);
const target=new THREE.Vector3(-0.15,1.35,0);

function placeCamera(t){
  const p=t/window.DUR;                 // 0..1
  const a=-1.15 + p*2.3;                 // half-circle orbit
  const R=8.7;
  camera.position.set(Math.sin(a)*R, 3.1 + 0.35*Math.sin(p*Math.PI), Math.cos(a)*R);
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