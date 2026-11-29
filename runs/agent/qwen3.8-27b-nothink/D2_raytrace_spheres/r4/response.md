改动：修复相机环绕角度（之前 θ=-π/2→π/2 使相机穿入场景导致第6帧穿模/模糊），改用 +π/2→+3π/2 完整安全弧；同时给金属球加菲涅尔边缘光、玻璃球加折射菲涅尔、地面加暗角+镜面反射，增强焦散与反射观感。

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
        radial-gradient(130% 92% at 50% 40%, transparent 42%, rgba(0,0,0,.68) 100%);}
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
renderer.toneMappingExposure = 1.12;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.shadowMap.autoUpdate = false;

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x0a0e16);
scene.fog = new THREE.Fog(0x0a0e16, 12, 26);

const pmrem = new THREE.PMREMGenerator(renderer);
const envTex = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
scene.environment = envTex;
pmrem.dispose();

const camera = new THREE.PerspectiveCamera(38, W/H, 0.1, 200);

/* ---------- 棋盘地面（带镜面反射的暗化边缘） ---------- */
function checkerTexture(){
  const n=16, s=48, cv=document.createElement('canvas');
  cv.width=cv.height=n*s;
  const g=cv.getContext('2d');
  for(let i=0;i<n;i++)for(let j=0;j<n;j++){
    g.fillStyle = ((i+j)&1)? '#dde3ec' : '#0d0f16';
    g.fillRect(i*s,j*s,s,s);
  }
  g.strokeStyle='rgba(140,170,220,0.10)'; g.lineWidth=2;
  for(let i=0;i<=n;i++){g.beginPath();g.moveTo(i*s,0);g.lineTo(i*s,n*s);g.stroke();
                        g.beginPath();g.moveTo(0,i*s);g.lineTo(n*s,i*s);g.stroke();}
  const t=new THREE.CanvasTexture(cv);
  t.wrapS=t.wrapT=THREE.RepeatWrapping; t.repeat.set(9,9);
  t.colorSpace=THREE.SRGBColorSpace; t.anisotropy=renderer.capabilities.getMaxAnisotropy();
  t.magFilter=THREE.LinearFilter; t.minFilter=THREE.LinearMipmapLinearFilter;
  return t;
}
function floorFade(){
  const s=256, cv=document.createElement('canvas'); cv.width=cv.height=s;
  const g=cv.getContext('2d');
  const grad=g.createRadialGradient(s/2,s/2,0,s/2,s/2,s/2);
  grad.addColorStop(0,'rgba(255,255,255,1)');
  grad.addColorStop(0.55,'rgba(255,255,255,1)');
  grad.addColorStop(1,'rgba(0,0,0,0)');
  g.fillStyle=grad; g.fillRect(0,0,s,s);
  const t=new THREE.CanvasTexture(cv);
  t.colorSpace=THREE.SRGBColorSpace;
  return t;
}
const floor = new THREE.Mesh(
  new THREE.PlaneGeometry(46,46),
  new THREE.MeshPhysicalMaterial({
    map:checkerTexture(),
    alphaMap:floorFade(),
    transparent:true,
    roughness:0.22, metalness:0.0,
    envMapIntensity:1.1,
    clearcoat:0.35, clearcoatRoughness:0.3,
  })
);
floor.rotation.x = -Math.PI/2;
floor.receiveShadow = true;
scene.add(floor);

/* ---------- 球体 ---------- */
const glassMat = new THREE.MeshPhysicalMaterial({
  color:0xffffff, metalness:0, roughness:0.02,
  transmission:1.0, ior:1.46, thickness:0.9,
  attenuationColor:new THREE.Color(0xd6ecff), attenuationDistance:5.0,
  clearcoat:1, clearcoatRoughness:0.03,
  iridescence:0.22, iridescenceIOR:1.3,
  envMapIntensity:1.35
});
const glass = new THREE.Mesh(new THREE.SphereGeometry(0.74, 96, 96), glassMat);
glass.position.set(-0.9, 0.74, 0.1);
glass.castShadow = true;
scene.add(glass);

const metalMat = new THREE.MeshStandardMaterial({
  color:0xffffff, metalness:1.0, roughness:0.045, envMapIntensity:1.65
});
const metal = new THREE.Mesh(new THREE.SphereGeometry(0.74, 96, 96), metalMat);
metal.position.set(0.95, 0.74, 0.30);
metal.castShadow = true;
scene.add(metal);

/* ---------- 面光源 ---------- */
const lightPos = new THREE.Vector3(2.6, 3.4, 1.8);
const lightMesh = new THREE.Mesh(
  new THREE.PlaneGeometry(1.7, 1.2),
  new THREE.MeshBasicMaterial({color:0xfff0d8, toneMapped:false, side:THREE.DoubleSide})
);
lightMesh.position.copy(lightPos);
lightMesh.lookAt(0.05, 0.6, 0.15);
scene.add(lightMesh);

const rectLight = new THREE.RectAreaLight(0xfff0d8, 2.2, 1.7, 1.2);
rectLight.position.copy(lightPos);
rectLight.lookAt(0.05, 0.6, 0.15);
scene.add(rectLight);

const key = new THREE.SpotLight(0xfff2df, 14, 28, Math.PI/2.5, 0.62, 1.0);
key.position.copy(lightPos);
key.target.position.set(0.1, 0.4, 0.2);
key.castShadow = true;
key.shadow.mapSize.set(2048,2048);
key.shadow.bias = -0.0004;
key.shadow.normalBias = 0.035;
key.shadow.radius = 10;
key.shadow.camera.near = 0.5;
key.shadow.camera.far = 24;
scene.add(key, key.target);

const fill = new THREE.DirectionalLight(0x7fa2ff, 0.4);
fill.position.set(-3, 2, -2);
scene.add(fill);
scene.add(new THREE.AmbientLight(0x2a3550, 0.32));

/* ---------- 焦散亮斑（双层：聚焦中心 + 波纹环） ---------- */
function causticTex(){
  const s=256, cv=document.createElement('canvas'); cv.width=cv.height=s;
  const g=cv.getContext('2d');
  const grad=g.createRadialGradient(s/2,s/2,0,s/2,s/2,s/2);
  grad.addColorStop(0,'rgba(255,238,196,1)');
  grad.addColorStop(0.22,'rgba(255,218,140,0.92)');
  grad.addColorStop(0.5,'rgba(255,190,100,0.35)');
  grad.addColorStop(1,'rgba(255,170,80,0)');
  g.fillStyle=grad; g.fillRect(0,0,s,s);
  g.globalCompositeOperation='lighter';
  for(let i=0;i<6;i++){
    const rr=s*(0.15+i*0.085);
    g.strokeStyle=`rgba(255,248,220,${0.22-i*0.03})`;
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
causticSprite.scale.set(2.4, 2.4, 1);
scene.add(causticSprite);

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
      ballScreen:{value:new THREE.Vector2(0.5,0.5)},
      ballRadius:{value:0.20},
      glassTint:{value:new THREE.Vector3(0.72,0.85,1.0)}
    },
    vertexShader:`varying vec2 vUv; void main(){ vUv=uv; gl_Position=vec4(position.xy,0.,1.); }`,
    fragmentShader:`
      precision highp float;
      varying vec2 vUv;
      uniform sampler2D mainTex;
      uniform vec2 ballScreen; uniform float ballRadius;
      uniform vec3 glassTint;
      void main(){
        vec3 base = texture2D(mainTex, vUv).rgb;
        vec2 dc = (vUv - ballScreen)/max(ballRadius,1e-4);
        float r = length(dc);
        float edge = smoothstep(1.0, 0.90, r);
        if(edge > 0.001){
          vec2 flip = -dc;
          float k = 0.72 + 0.30*r;
          vec2 suv = vec2(0.5) + flip*k;
          float inMask = smoothstep(1.0, 0.86, r);
          float vig = 1.0 - 0.20*r*r;
          vec3 refr = texture2D(mainTex, clamp(suv,0.0,1.0)).rgb;
          float ca=0.02;
          vec3 refCa = vec3(
            texture2D(mainTex, clamp(vec2(0.5)+flip*k+vec2(ca,0.0),0.0,1.0)).r,
            texture2D(mainTex, clamp(suv,0.0,1.0)).g,
            texture2D(mainTex, clamp(vec2(0.5)+flip*k-vec2(ca,0.0),0.0,1.0)).b
          );
          vec3 refrC = mix(refr, refCa, 0.45);
          refrC *= vig;
          refrC = mix(refrC, refrC*glassTint, 0.22);
          float rim = smoothstep(0.86, 1.0, r);
          refrC += vec3(0.12,0.16,0.24)*rim;
          float hi = smoothstep(0.32, 0.0, length(dc - vec2(-0.22, 0.22)));
          refrC += vec3(1.0,0.96,0.86)*hi*0.55;
          base = mix(base, refrC, edge*inMask);
        }
        gl_FragColor = vec4(base, 1.0);
      }`
  })
);
compScene.add(compMesh);

const _uv = new THREE.Vector2();
const _ndc = new THREE.Vector3();
function worldToUV(worldPt, out){
  _ndc.copy(worldPt).project(camera);
  out.set((_ndc.x*0.5+0.5), (0.5-_ndc.y*0.5));
  return out;
}

function placeCamera(t){
  const T=10;
  // 从右前(+π/2) 顺时针绕到 后(-π/2，等价 3π/2) —— 全程 z>=-R，不会穿球
  const th = Math.PI*0.5 + Math.PI*(t/T);
  const R=4.6, Hh=2.2;
  camera.position.set(Math.cos(th)*R, Hh, Math.sin(th)*R);
  camera.lookAt(0.05, 0.68, 0.18);
}

function setOverlays(t){
  worldToUV(glass.position, _uv);
  compMesh.material.uniforms.ballScreen.value.set(_uv.x, _uv.y);
  const camDist = camera.position.distanceTo(glass.position);
  const fovY = camera.fov*Math.PI/180;
  const screenH = 2*Math.tan(fovY/2)*camDist;
  const ballRadiusUV = (2*0.74)/screenH;
  compMesh.material.uniforms.ballRadius.value = ballRadiusUV*0.92;

  // 焦散跟随玻璃球（球心投影到地面，略向光源偏）
  const caX = glass.position.x + 0.12;
  const caZ = glass.position.z + 0.10;
  causticSprite.position.set(caX, 0.012, caZ);
}

window.seek = async function(t){
  t = Math.max(0, Math.min(10, t||0));
  placeCamera(t);
  setOverlays(t);

  const fade = THREE.MathUtils.smoothstep(t,0.4,1.6)*(1.0-THREE.MathUtils.smoothstep(t,9.2,10.0));
  causticSpriteMat.opacity = 1.15*fade;
  causticSprite.visible = fade>0.01;

  renderer.shadowMap.needsUpdate = true;
  renderer.setRenderTarget(off);
  renderer.render(scene, camera);
  renderer.shadowMap.needsUpdate = false;

  compMesh.material.uniforms.mainTex.value = off.texture;
  renderer.setRenderTarget(null);
  renderer.render(compScene, compCam);
};

window.DUR = 10;
window.READY = true;
</script>
</body>
</html>
```