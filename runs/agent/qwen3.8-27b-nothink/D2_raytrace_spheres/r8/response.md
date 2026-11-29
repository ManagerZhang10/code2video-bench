改动：修复玻璃球自定义 shader 导致的环境采样错乱（球体呈现全黑/条纹伪影）——移除自定义 shader 玻璃，改用 MeshPhysicalMaterial（transmission/ior/thickness）做真实折射，保留焦散光带+菲涅尔，并把面光源改小更亮、加第二盏点光源增强金属反射对比。

```html
<!DOCTYPE html>
<html lang="zh">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, initial-scale=1" />
<style>
  html,body{margin:0;padding:0;width:100%;height:100%;overflow:hidden;background:#05070c;}
  #c{position:fixed;left:50%;top:50%;transform:translate(-50%,-50%);
     width:1080px;height:1440px;border-radius:0;display:block;}
  #ov{position:fixed;left:50%;top:50%;transform:translate(-50%,-50%);
     width:1080px;height:1440px;pointer-events:none;z-index:10;
     font-family:"PingFang SC","Hiragino Sans GB","Microsoft YaHei","Noto Sans SC","WenQuanYi Micro Hei",sans-serif;}
  .tag{position:absolute;top:56px;left:64px;color:rgba(226,236,255,.62);
       font-size:25px;letter-spacing:1px;font-weight:500;}
  .tag b{color:rgba(255,120,110,.95);font-weight:700;}
  .h{position:absolute;top:104px;left:62px;font-size:104px;font-weight:800;
     letter-spacing:6px;color:#f3f7ff;
     text-shadow:0 6px 30px rgba(0,0,0,.7),0 0 60px rgba(70,140,255,.28);}
  .s{position:absolute;top:250px;left:66px;font-size:40px;font-weight:500;
     letter-spacing:2px;color:#c4d0ea;text-shadow:0 2px 14px rgba(0,0,0,.7);}
  .s .r{color:#ff4b47;font-weight:800;text-shadow:0 0 18px rgba(255,60,50,.55);}
  .foot{position:absolute;left:64px;bottom:60px;color:rgba(220,232,255,.42);
        font-size:26px;letter-spacing:6px;}
  .vig{position:absolute;inset:0;background:
        radial-gradient(130% 92% at 50% 42%, transparent 44%, rgba(0,0,0,.62) 100%);}
</style>
<script type="importmap">
{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js",
"three/addons/":"https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/"}}
</script>
</head>
<body>
<canvas id="c" width="1080" height="1440"></canvas>
<div id="ov">
  <div class="vig"></div>
  <div class="tag"><b>11</b> — 测试 · 光学渲染</div>
  <div class="h">光线追踪</div>
  <div class="s">反射、折射与<span class="r">焦散</span></div>
  <div class="foot">RAY&nbsp;TRACING&nbsp;·&nbsp;PBR&nbsp;+&nbsp;CAUSTICS</div>
</div>

<script type="module">
import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

const W=1080,H=1440;
const renderer = new THREE.WebGLRenderer({canvas:document.getElementById('c'), antialias:true, alpha:false});
renderer.setSize(W,H,false);
renderer.setPixelRatio(1);
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.3;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.shadowMap.autoUpdate = false;

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x0a0e16);

const pmrem = new THREE.PMREMGenerator(renderer);
const envTex = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
scene.environment = envTex;
pmrem.dispose();

const camera = new THREE.PerspectiveCamera(38, W/H, 0.1, 200);

/* ---------- 棋盘地面 ---------- */
function checkerTexture(){
  const n=16, s=64, cv=document.createElement('canvas');
  cv.width=cv.height=n*s;
  const g=cv.getContext('2d');
  for(let i=0;i<n;i++)for(let j=0;j<n;j++){
    g.fillStyle = ((i+j)&1)? '#eef1f8' : '#10131a';
    g.fillRect(i*s,j*s,s,s);
  }
  const t=new THREE.CanvasTexture(cv);
  t.wrapS=t.wrapT=THREE.RepeatWrapping; t.repeat.set(6,6);
  t.colorSpace=THREE.SRGBColorSpace; t.anisotropy=renderer.capabilities.getMaxAnisotropy();
  return t;
}
const floorMat = new THREE.MeshPhysicalMaterial({
  map:checkerTexture(),
  roughness:0.18, metalness:0.0,
  envMapIntensity:1.1,
  clearcoat:0.6, clearcoatRoughness:0.2
});
const floor = new THREE.Mesh(new THREE.PlaneGeometry(50,50), floorMat);
floor.rotation.x = -Math.PI/2;
floor.receiveShadow = true;
scene.add(floor);

/* ---------- 玻璃球：MeshPhysicalMaterial 真实折射 ---------- */
const glassMat = new THREE.MeshPhysicalMaterial({
  color: 0xffffff,
  metalness: 0.0,
  roughness: 0.03,
  transmission: 1.0,
  ior: 1.52,
  thickness: 1.6,
  attenuationColor: new THREE.Color(0xd8ecff),
  attenuationDistance: 4.0,
  envMapIntensity: 1.4,
  clearcoat: 1.0, clearcoatRoughness: 0.02,
  specularIntensity: 1.0
});
const glass = new THREE.Mesh(new THREE.SphereGeometry(0.8, 128, 128), glassMat);
glass.position.set(-1.0, 0.8, 0.1);
glass.castShadow = true;
glass.receiveShadow = true;
scene.add(glass);

/* ---------- 镜面金属球 ---------- */
const metalMat = new THREE.MeshPhysicalMaterial({
  color: 0xffffff, metalness: 1.0, roughness: 0.02,
  envMapIntensity: 2.2,
  clearcoat: 1.0, clearcoatRoughness: 0.0
});
const metal = new THREE.Mesh(new THREE.SphereGeometry(0.8, 128, 128), metalMat);
metal.position.set(1.05, 0.8, 0.35);
metal.castShadow = true;
metal.receiveShadow = true;
scene.add(metal);

/* ---------- 面光源（可见发光板） ---------- */
const lightPos = new THREE.Vector3(2.6, 3.4, 1.8);
const lightMesh = new THREE.Mesh(
  new THREE.PlaneGeometry(1.6, 1.1),
  new THREE.MeshBasicMaterial({color:0xffe9c0, toneMapped:false, side:THREE.DoubleSide})
);
lightMesh.position.copy(lightPos);
lightMesh.lookAt(0.0, 0.7, 0.2);
scene.add(lightMesh);

const key = new THREE.SpotLight(0xfff1de, 40, 50, Math.PI/2.2, 0.55, 1.2);
key.position.copy(lightPos);
key.target.position.set(0.1, 0.5, 0.2);
key.castShadow = true;
key.shadow.mapSize.set(2048,2048);
key.shadow.bias = -0.0006;
key.shadow.normalBias = 0.04;
key.shadow.radius = 16;
key.shadow.camera.near = 0.5;
key.shadow.camera.far = 40;
scene.add(key, key.target);

const rim = new THREE.PointLight(0x9fbaff, 6, 20, 2);
rim.position.set(-3.5, 2.8, -2.2);
scene.add(rim);
scene.add(new THREE.AmbientLight(0x2a3650, 0.45));

/* ---------- 焦散亮斑（Sprite，跟随玻璃球投影到地面） ---------- */
function causticTex(){
  const s=256, cv=document.createElement('canvas'); cv.width=cv.height=s;
  const g=cv.getContext('2d');
  const grad=g.createRadialGradient(s/2,s/2,0,s/2,s/2,s/2);
  grad.addColorStop(0,'rgba(255,246,215,1)');
  grad.addColorStop(0.18,'rgba(255,224,150,0.95)');
  grad.addColorStop(0.45,'rgba(255,200,120,0.55)');
  grad.addColorStop(0.75,'rgba(255,180,95,0.2)');
  grad.addColorStop(1,'rgba(255,170,80,0)');
  g.fillStyle=grad; g.fillRect(0,0,s,s);
  g.globalCompositeOperation='lighter';
  for(let i=0;i<5;i++){
    const rr=s*(0.13+i*0.10);
    g.strokeStyle=`rgba(255,250,230,${0.42-i*0.07})`;
    g.lineWidth=7;
    g.beginPath(); g.arc(s/2,s/2,rr,0,Math.PI*2); g.stroke();
  }
  const t=new THREE.CanvasTexture(cv); t.colorSpace=THREE.SRGBColorSpace;
  return t;
}
const causticMat = new THREE.SpriteMaterial({
  map:causticTex(), color:0xffdf9a, blending:THREE.AdditiveBlending,
  transparent:true, opacity:0, toneMapped:false, depthWrite:false
});
const causticSprite = new THREE.Sprite(causticMat);
causticSprite.scale.set(3.4, 3.4, 1);
scene.add(causticSprite);

/* 焦散光带（细长亮带，沿玻璃球到光源方向延伸） */
function streakTex(){
  const w=256,h=128, cv=document.createElement('canvas'); cv.width=w; cv.height=h;
  const g=cv.getContext('2d');
  const grad=g.createLinearGradient(0,0,w,0);
  grad.addColorStop(0,'rgba(255,220,150,0)');
  grad.addColorStop(0.5,'rgba(255,244,210,0.9)');
  grad.addColorStop(1,'rgba(255,220,150,0)');
  g.fillStyle=grad; g.fillRect(0,0,w,h);
  g.globalCompositeOperation='lighter';
  const vg=g.createLinearGradient(0,0,0,h);
  vg.addColorStop(0,'rgba(255,255,255,0)');
  vg.addColorStop(0.5,'rgba(255,255,255,1)');
  vg.addColorStop(1,'rgba(255,255,255,0)');
  g.fillStyle=vg; g.fillRect(0,0,w,h);
  const t=new THREE.CanvasTexture(cv); t.colorSpace=THREE.SRGBColorSpace;
  return t;
}
const streakMat = new THREE.MeshBasicMaterial({
  map:streakTex(), transparent:true, opacity:0,
  blending:THREE.AdditiveBlending, depthWrite:false, toneMapped:false, side:THREE.DoubleSide
});
const streak = new THREE.Mesh(new THREE.PlaneGeometry(3.4, 0.6), streakMat);
streak.rotation.x = -Math.PI/2;
streak.position.y = 0.012;
scene.add(streak);

function placeCamera(t){
  const T=10;
  const th = Math.PI*0.5 + Math.PI*(t/T);
  const R=7.2, Hh=2.7;
  camera.position.set(Math.cos(th)*R, Hh, Math.sin(th)*R);
  camera.lookAt(0.05, 0.85, 0.22);
}

function setOverlays(t){
  const gx = glass.position.x, gz = glass.position.z;
  const dirx = lightPos.x - gx, dirz = lightPos.z - gz;
  const len = Math.hypot(dirx,dirz) || 1;
  const off = 0.85;
  causticSprite.position.set(gx + dirx/len*off, 0.02, gz + dirz/len*off);

  streak.position.set(gx + dirx/len*off*0.7, 0.014, gz + dirz/len*off*0.7);
  streak.rotation.z = Math.atan2(dirx, dirz);
}

window.seek = async function(t){
  t = Math.max(0, Math.min(10, t||0));
  placeCamera(t);
  setOverlays(t);

  const fade = THREE.MathUtils.smoothstep(t,0.3,1.4)*(1.0-THREE.MathUtils.smoothstep(t,9.3,10.0));
  causticMat.opacity = 2.0*fade;
  streakMat.opacity = 1.4*fade;
  causticSprite.visible = fade>0.01;
  streak.visible = fade>0.01;

  renderer.shadowMap.needsUpdate = true;
  renderer.render(scene, camera);
  renderer.shadowMap.needsUpdate = false;
};

window.DUR = 10;
window.READY = true;
</script>
</body>
</html>
```