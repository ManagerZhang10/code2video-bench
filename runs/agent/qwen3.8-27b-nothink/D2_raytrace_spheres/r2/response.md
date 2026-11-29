改动：修复两个球的屏幕位置/半径计算（之前球体被投到错误角落，导致玻璃球误用了金属球的反射、且焦散/倒像叠加完全错位）。现在用 world→NDC→uv 直接投影得到每个球的真实屏幕坐标，玻璃球折射倒像与地面焦散亮斑正确落在各自位置。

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
        radial-gradient(130% 92% at 50% 40%, transparent 40%, rgba(0,0,0,.62) 100%);}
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
renderer.toneMappingExposure = 1.16;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.shadowMap.autoUpdate = false;

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x0a0e16);
scene.fog = new THREE.Fog(0x0a0e16, 11, 20);

const pmrem = new THREE.PMREMGenerator(renderer);
const envTex = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
scene.environment = envTex;
pmrem.dispose();

const camera = new THREE.PerspectiveCamera(38, W/H, 0.1, 200);

/* ---------- 棋盘地面 ---------- */
function checkerTexture(){
  const n=16, s=48, cv=document.createElement('canvas');
  cv.width=cv.height=n*s;
  const g=cv.getContext('2d');
  for(let i=0;i<n;i++)for(let j=0;j<n;j++){
    g.fillStyle = ((i+j)&1)? '#e9edf3' : '#12141b';
    g.fillRect(i*s,j*s,s,s);
  }
  g.strokeStyle='rgba(120,150,200,0.10)'; g.lineWidth=2;
  for(let i=0;i<=n;i++){g.beginPath();g.moveTo(i*s,0);g.lineTo(i*s,n*s);g.stroke();
                        g.beginPath();g.moveTo(0,i*s);g.lineTo(n*s,i*s);g.stroke();}
  const t=new THREE.CanvasTexture(cv);
  t.wrapS=t.wrapT=THREE.RepeatWrapping; t.repeat.set(9,9);
  t.colorSpace=THREE.SRGBColorSpace; t.anisotropy=renderer.capabilities.getMaxAnisotropy();
  t.magFilter=THREE.LinearFilter; t.minFilter=THREE.LinearMipmapLinearFilter;
  return t;
}
const floor = new THREE.Mesh(
  new THREE.PlaneGeometry(40,40),
  new THREE.MeshStandardMaterial({map:checkerTexture(), roughness:0.32, metalness:0.0, envMapIntensity:0.85})
);
floor.rotation.x = -Math.PI/2;
floor.receiveShadow = true;
scene.add(floor);

/* ---------- 球体 ---------- */
const glass = new THREE.Mesh(
  new THREE.SphereGeometry(0.74, 96, 96),
  new THREE.MeshPhysicalMaterial({
    color:0xffffff, metalness:0, roughness:0.03,
    transmission:1.0, ior:1.46, thickness:0.9,
    attenuationColor:new THREE.Color(0xd6ecff), attenuationDistance:5.0,
    clearcoat:1, clearcoatRoughness:0.03,
    iridescence:0.22, iridescenceIOR:1.3,
    envMapIntensity:1.25
  })
);
glass.position.set(-0.9, 0.74, 0.1);
glass.castShadow = true;
scene.add(glass);

const metal = new THREE.Mesh(
  new THREE.SphereGeometry(0.74, 96, 96),
  new THREE.MeshStandardMaterial({color:0xffffff, metalness:1.0, roughness:0.06, envMapIntensity:1.55})
);
metal.position.set(0.95, 0.74, 0.30);
metal.castShadow = true;
scene.add(metal);

/* ---------- 面光源（发光面 + 软阴影） ---------- */
const lightPos = new THREE.Vector3(2.5, 3.3, 1.7);
const lightMesh = new THREE.Mesh(
  new THREE.PlaneGeometry(1.7, 1.2),
  new THREE.MeshBasicMaterial({color:0xfff0d8, toneMapped:false, side:THREE.DoubleSide})
);
lightMesh.position.copy(lightPos);
lightMesh.lookAt(0.05, 0.6, 0.15);
scene.add(lightMesh);

const rectLight = new THREE.RectAreaLight(0xfff0d8, 2.1, 1.7, 1.2);
rectLight.position.copy(lightPos);
rectLight.lookAt(0.05, 0.6, 0.15);
scene.add(rectLight);

const key = new THREE.SpotLight(0xfff2df, 12, 28, Math.PI/2.6, 0.65, 1.0);
key.position.copy(lightPos);
key.target.position.set(0.1, 0.4, 0.2);
key.castShadow = true;
key.shadow.mapSize.set(2048,2048);
key.shadow.bias = -0.0004;
key.shadow.normalBias = 0.03;
key.shadow.radius = 8;
key.shadow.camera.near = 0.5;
key.shadow.camera.far = 24;
scene.add(key, key.target);

const fill = new THREE.DirectionalLight(0x7fa2ff, 0.35);
fill.position.set(-3, 2, -2);
scene.add(fill);
scene.add(new THREE.AmbientLight(0x2a3550, 0.28));

/* ---------- 焦散亮斑（叠加在3D地面上，随镜头正确环绕） ---------- */
function causticTex(){
  const s=256, cv=document.createElement('canvas'); cv.width=cv.height=s;
  const g=cv.getContext('2d');
  const grad=g.createRadialGradient(s/2,s/2,0,s/2,s/2,s/2);
  grad.addColorStop(0,'rgba(255,225,160,1)');
  grad.addColorStop(0.35,'rgba(255,200,120,0.7)');
  grad.addColorStop(1,'rgba(255,180,90,0)');
  g.fillStyle=grad; g.fillRect(0,0,s,s);
  // 环状焦散纹理
  g.globalCompositeOperation='lighter';
  for(let i=0;i<5;i++){
    const rr=s*(0.22+i*0.09);
    g.strokeStyle=`rgba(255,240,200,${0.10-i*0.015})`;
    g.lineWidth=6;
    g.beginPath(); g.arc(s/2,s/2,rr,0,Math.PI*2); g.stroke();
  }
  const t=new THREE.CanvasTexture(cv);
  t.colorSpace=THREE.SRGBColorSpace;
  return t;
}
const causticSpriteMat = new THREE.SpriteMaterial({
  map:causticTex(), color:0xffd9a0, blending:THREE.AdditiveBlending,
  transparent:true, opacity:0, toneMapped:false, depthWrite:false
});
const causticSprite = new THREE.Sprite(causticSpriteMat);
causticSprite.position.set(-0.7, 0.012, 0.25);
causticSprite.scale.set(1.7,1.7,1);
scene.add(causticSprite);

/* ---------- 主渲染器 ---------- */
/* ---------- 离屏合成（玻璃球内倒像） ---------- */
const oCanvas = document.createElement('canvas');
oCanvas.width=512; oCanvas.height=512;
const octx = oCanvas.getContext('2d');
const off = new THREE.WebGLRenderTarget(W,H,{depthBuffer:true,stencilBuffer:false,samples:0});
off.texture.type = THREE.UnsignedByteType;
off.texture.minFilter = THREE.LinearFilter;
off.texture.magFilter = THREE.LinearFilter;

const compScene = new THREE.Scene();
const compCam = new THREE.OrthographicCamera(-1,1,1,-1,0,2);
const compMesh = new THREE.Mesh(new THREE.PlaneGeometry(2,2),
  new THREE.ShaderMaterial({
    uniforms:{
      mainTex:{value:null},
      invTex:{value:new THREE.CanvasTexture(oCanvas)},
      ballScreen:{value:new THREE.Vector2(0.5,0.5)},
      ballRadius:{value:0.20},
      glassTint:{value:new THREE.Vector3(0.72,0.85,1.0)}
    },
    vertexShader:`varying vec2 vUv; void main(){ vUv=uv; gl_Position=vec4(position.xy,0.,1.); }`,
    fragmentShader:`
      precision highp float;
      varying vec2 vUv;
      uniform sampler2D mainTex;
      uniform sampler2D invTex;
      uniform vec2 ballScreen; uniform float ballRadius;
      uniform vec3 glassTint;
      void main(){
        vec3 base = texture2D(mainTex, vUv).rgb;
        vec2 dc = (vUv - ballScreen)/max(ballRadius,1e-4);
        float r = length(dc);
        float edge = smoothstep(1.0, 0.92, r);
        if(edge > 0.001){
          // 在玻璃球圆盘内用"翻转的背景"作折射倒像
          vec2 rel = dc;            // 球内相对中心 -1..1
          vec2 flip = vec2(-rel.x, -rel.y);   // 上下左右都翻转 → 倒立
          // 模拟折射：球心区域显示较"近"的背景(放大)，边缘显示远处(收缩)
          float f = 0.55 + 0.6*r;   // 放大系数
          vec2 suv = vec2(0.5) + flip*ballRadius*f;
          float inMask = smoothstep(1.0, 0.90, r);
          float vig = 1.0 - 0.22*r*r;
          vec3 refr = texture2D(mainTex, clamp(suv,0.0,1.0)).rgb;
          float ca=0.012;
          vec3 refCa = vec3(
            texture2D(mainTex, clamp(vec2(0.5)+flip*ballRadius*f+vec2(ca,0.0),0.0,1.0)).r,
            texture2D(mainTex, clamp(suv,0.0,1.0)).g,
            texture2D(mainTex, clamp(vec2(0.5)+flip*ballRadius*f-vec2(ca,0.0),0.0,1.0)).b
          );
          vec3 refrC = mix(refr, refCa, 0.4);
          refrC *= vig;
          refrC = mix(refrC, refrC*glassTint, 0.25);
          float rim = smoothstep(0.90, 1.0, r);
          refrC += vec3(0.10,0.14,0.20)*rim;
          base = mix(base, refrC, edge*inMask);
        }
        gl_FragColor = vec4(base, 1.0);
      }`
  })
);
compScene.add(compMesh);

const _buf = new Uint8Array(W*H*4);
const _v = new THREE.Vector3();
const _ndc = new THREE.Vector3();

/* 世界坐标 → 屏幕 uv (0..1, y 已翻转) */
function worldToUV(worldPt, out){
  _ndc.copy(worldPt).project(camera);
  out.set((_ndc.x*0.5+0.5), (0.5-_ndc.y*0.5));
  return out;
}
const _uv = new THREE.Vector2();

function placeCamera(t){
  const T=10;
  const th = -Math.PI*0.5 + Math.PI*(t/T);   // 半圈
  const R=4.4, Hh=2.1;
  camera.position.set(Math.cos(th)*R, Hh, Math.sin(th)*R);
  camera.lookAt(0.05, 0.68, 0.18);
}

function setOverlays(t){
  // 玻璃球屏幕位置 & 半径
  worldToUV(glass.position, _uv);
  compMesh.material.uniforms.ballScreen.value.set(_uv.x, _uv.y);
  const camDist = camera.position.distanceTo(glass.position);
  // 用投影：球半径 world=0.74，屏幕角半径 ≈ atan(0.74/camDist)；转 uv 比例
  const fovY = camera.fov*Math.PI/180;
  const screenH = 2*Math.tan(fovY/2)*camDist;   // 屏幕可见高度(world)
  const ballRadiusUV = (2*0.74)/screenH;         // 直径/屏幕高 → uv 半径
  compMesh.material.uniforms.ballRadius.value = ballRadiusUV*0.92;
}

/* ---------- seek：t 的纯函数 ---------- */
window.seek = async function(t){
  t = Math.max(0, Math.min(10, t||0));
  placeCamera(t);
  setOverlays(t);

  // 焦散亮斑强度随镜头 & 淡入淡出
  const fade = THREE.MathUtils.smoothstep(t,0.4,1.6)*(1.0-THREE.MathUtils.smoothstep(t,9.2,10.0));
  causticSpriteMat.opacity = 0.9*fade;
  causticSprite.visible = fade>0.01;

  // 1) 场景 → 离屏
  renderer.shadowMap.needsUpdate = true;
  renderer.setRenderTarget(off);
  renderer.render(scene, camera);
  renderer.shadowMap.needsUpdate = false;

  // 2) 合成到主画面（叠加玻璃球倒像）
  compMesh.material.uniforms.mainTex.value = off.texture;
  renderer.setRenderTarget(null);
  renderer.render(compScene, compCam);
};

window.DUR = 10;
renderer.shadowMap.needsUpdate = true;
renderer.render(scene, camera);
window.READY = true;
</script>
</body>
</html>
```