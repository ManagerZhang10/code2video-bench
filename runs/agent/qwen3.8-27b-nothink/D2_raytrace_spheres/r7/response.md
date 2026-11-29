改动：玻璃球改用自定义 shader 做真实折射（采样世界环境+棋盘），焦散亮斑改回跟随玻璃球的固定地面光带。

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
renderer.toneMappingExposure = 1.25;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.shadowMap.autoUpdate = false;

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x0b0f18);

const pmrem = new THREE.PMREMGenerator(renderer);
const envTex = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
scene.environment = envTex;
pmrem.dispose();

const camera = new THREE.PerspectiveCamera(40, W/H, 0.1, 200);

/* ---------- 棋盘地面 ---------- */
function checkerTexture(){
  const n=20, s=48, cv=document.createElement('canvas');
  cv.width=cv.height=n*s;
  const g=cv.getContext('2d');
  for(let i=0;i<n;i++)for(let j=0;j<n;j++){
    g.fillStyle = ((i+j)&1)? '#eef1f8' : '#0c0f16';
    g.fillRect(i*s,j*s,s,s);
  }
  const t=new THREE.CanvasTexture(cv);
  t.wrapS=t.wrapT=THREE.RepeatWrapping; t.repeat.set(8,8);
  t.colorSpace=THREE.SRGBColorSpace; t.anisotropy=renderer.capabilities.getMaxAnisotropy();
  return t;
}
const floor = new THREE.Mesh(
  new THREE.PlaneGeometry(50,50),
  new THREE.MeshStandardMaterial({
    map:checkerTexture(),
    roughness:0.28, metalness:0.0,
    envMapIntensity:1.0
  })
);
floor.rotation.x = -Math.PI/2;
floor.receiveShadow = true;
scene.add(floor);

/* ---------- 玻璃球（自定义 shader 做折射） ---------- */
const glassUniforms = {
  envMap: { value: envTex },
  checker: { value: checkerTexture() },
  lightPos: { value: new THREE.Vector3(2.8, 4.0, 2.0) },
  glassPos: { value: new THREE.Vector3(-1.0, 0.8, 0.1) },
  time: { value: 0 }
};
const glassMat = new THREE.ShaderMaterial({
  uniforms: glassUniforms,
  vertexShader: `
    varying vec3 vWorldPos;
    varying vec3 vNormal;
    varying vec3 vViewDir;
    void main(){
      vec4 wp = modelMatrix * vec4(position,1.0);
      vWorldPos = wp.xyz;
      vNormal = normalize(mat3(modelMatrix)*normal);
      vViewDir = cameraPosition - wp.xyz;
      gl_Position = projectionMatrix*viewMatrix*wp;
    }
  `,
  fragmentShader: `
    uniform sampler2D envMap;
    uniform sampler2D checker;
    uniform vec3 lightPos;
    uniform vec3 glassPos;
    varying vec3 vWorldPos;
    varying vec3 vNormal;
    varying vec3 vViewDir;
    void main(){
      vec3 V = normalize(vViewDir);
      vec3 N = normalize(vNormal);
      float fres = pow(1.0 - max(dot(-V,N),0.0), 3.0);
      // 折射方向
      vec3 refr = refract(-V, N, 1.0/1.52);
      // 采样环境
      vec2 euv = vec2(atan(refr.z, refr.x)/6.28318530718+0.5, acos(clamp(refr.y,-1.0,1.0))/3.14159265359);
      vec3 env = texture2D(envMap, euv).rgb;
      // 采样地面棋盘（用于折射背景）
      vec3 refrPt = refr * 5.0;
      vec3 gp = glassPos + refrPt;
      if(gp.y < 0.01){
        float ty = gp.y / refr.y;
        vec3 hit = glassPos + refr*ty;
        vec2 cuv = hit.xz*0.5+vec2(4.0,4.0); // repeat 8 in 50 => 0.16 per unit
        vec3 ch = texture2D(checker, fract(cuv*0.16)).rgb;
        env = mix(env, ch, 0.75);
      }
      // 菲涅尔混合
      vec3 refl = texture2D(envMap, euv).rgb * 1.5;
      vec3 col = mix(env, refl, 0.25+fres*0.65);
      // 高光
      vec3 L = normalize(lightPos - vWorldPos);
      vec3 Hh = normalize(L+V);
      float spec = pow(max(dot(N,Hh),0.0), 120.0);
      col += spec*2.0;
      // 边缘暗化
      col *= 0.92+0.08*fres;
      gl_FragColor = vec4(col, 1.0);
    }
  `
});
const glass = new THREE.Mesh(new THREE.SphereGeometry(0.8, 96, 96), glassMat);
glass.position.set(-1.0, 0.8, 0.1);
glass.castShadow = true;
scene.add(glass);

/* ---------- 金属球 ---------- */
const metalMat = new THREE.MeshStandardMaterial({
  color:0xffffff, metalness:1.0, roughness:0.03, envMapIntensity:2.0
});
const metal = new THREE.Mesh(new THREE.SphereGeometry(0.8, 96, 96), metalMat);
metal.position.set(1.05, 0.8, 0.35);
metal.castShadow = true;
scene.add(metal);

/* ---------- 面光源 ---------- */
const lightPos = new THREE.Vector3(2.8, 4.0, 2.0);
const lightMesh = new THREE.Mesh(
  new THREE.PlaneGeometry(2.2, 1.5),
  new THREE.MeshBasicMaterial({color:0xfff2d8, toneMapped:false, side:THREE.DoubleSide})
);
lightMesh.position.copy(lightPos);
lightMesh.lookAt(0.0, 0.7, 0.2);
scene.add(lightMesh);

const key = new THREE.SpotLight(0xfff1de, 22, 40, Math.PI/2.2, 0.6, 1.0);
key.position.copy(lightPos);
key.target.position.set(0.1, 0.5, 0.2);
key.castShadow = true;
key.shadow.mapSize.set(2048,2048);
key.shadow.bias = -0.0005;
key.shadow.normalBias = 0.04;
key.shadow.radius = 10;
key.shadow.camera.near = 0.5;
key.shadow.camera.far = 30;
scene.add(key, key.target);

const fill = new THREE.DirectionalLight(0x82a4ff, 0.55);
fill.position.set(-3.5, 2.5, -2.5);
scene.add(fill);
scene.add(new THREE.AmbientLight(0x304060, 0.5));

/* ---------- 焦散亮斑（跟随玻璃球的固定地面光带） ---------- */
function causticTex(){
  const s=256, cv=document.createElement('canvas'); cv.width=cv.height=s;
  const g=cv.getContext('2d');
  const grad=g.createRadialGradient(s/2,s/2,0,s/2,s/2,s/2);
  grad.addColorStop(0,'rgba(255,244,210,1)');
  grad.addColorStop(0.2,'rgba(255,222,150,0.95)');
  grad.addColorStop(0.45,'rgba(255,196,110,0.55)');
  grad.addColorStop(0.72,'rgba(255,175,90,0.22)');
  grad.addColorStop(1,'rgba(255,165,80,0)');
  g.fillStyle=grad; g.fillRect(0,0,s,s);
  g.globalCompositeOperation='lighter';
  for(let i=0;i<5;i++){
    const rr=s*(0.13+i*0.10);
    g.strokeStyle=`rgba(255,250,230,${0.4-i*0.07})`;
    g.lineWidth=7;
    g.beginPath(); g.arc(s/2,s/2,rr,0,Math.PI*2); g.stroke();
  }
  const t=new THREE.CanvasTexture(cv); t.colorSpace=THREE.SRGBColorSpace;
  return t;
}
const causticSpriteMat = new THREE.SpriteMaterial({
  map:causticTex(), color:0xffdf9a, blending:THREE.AdditiveBlending,
  transparent:true, opacity:0, toneMapped:false, depthWrite:false
});
const causticSprite = new THREE.Sprite(causticSpriteMat);
causticSprite.scale.set(3.2, 3.2, 1);
scene.add(causticSprite);

function placeCamera(t){
  const T=10;
  const th = Math.PI*0.5 + Math.PI*(t/T);
  const R=7.5, Hh=3.0;
  camera.position.set(Math.cos(th)*R, Hh, Math.sin(th)*R);
  camera.lookAt(0.05, 0.85, 0.22);
}

function setOverlays(t){
  // 焦散：玻璃球正下方偏光源方向的地面光斑
  const gx = glass.position.x, gz = glass.position.z;
  const dirx = (lightPos.x - gx), dirz = (lightPos.z - gz);
  const len = Math.hypot(dirx,dirz);
  const off = 0.9; // 偏移距离
  causticSprite.position.set(gx + dirx/len*off, 0.015, gz + dirz/len*off);
  causticSprite.scale.set(3.0, 3.0, 1);
}

window.seek = async function(t){
  t = Math.max(0, Math.min(10, t||0));
  placeCamera(t);
  setOverlays(t);
  glassUniforms.time.value = t;

  const fade = THREE.MathUtils.smoothstep(t,0.3,1.4)*(1.0-THREE.MathUtils.smoothstep(t,9.3,10.0));
  causticSpriteMat.opacity = 1.8*fade;
  causticSprite.visible = fade>0.01;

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