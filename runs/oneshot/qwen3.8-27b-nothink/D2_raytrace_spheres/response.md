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

const renderer = new THREE.WebGLRenderer({canvas:document.getElementById('c'), antialias:true, alpha:false});
renderer.setSize(1080,1440,false);
renderer.setPixelRatio(Math.min(2, window.devicePixelRatio||1));
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.16;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.shadowMap.autoUpdate = false;
renderer.shadowMap.needsUpdate = true;

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x0a0e16);
scene.fog = new THREE.Fog(0x0a0e16, 10, 16);

const pmrem = new THREE.PMREMGenerator(renderer);
const envTex = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
scene.environment = envTex;
pmrem.dispose();

const camera = new THREE.PerspectiveCamera(36, 1080/1440, 0.1, 200);

/* ---------- 棋盘地面 ---------- */
function checkerTexture(){
  const n=16, s=48, cv=document.createElement('canvas');
  cv.width=cv.height=n*s;
  const g=cv.getContext('2d');
  for(let i=0;i<n;i++)for(let j=0;j<n;j++){
    g.fillStyle = ((i+j)&1)? '#e9edf3' : '#12141b';
    g.fillRect(i*s,j*s,s,s);
  }
  g.strokeStyle='rgba(120,150,200,0.08)'; g.lineWidth=2;
  for(let i=0;i<=n;i++){g.beginPath();g.moveTo(i*s,0);g.lineTo(i*s,n*s);g.stroke();
                        g.beginPath();g.moveTo(0,i*s);g.lineTo(n*s,i*s);g.stroke();}
  const t=new THREE.CanvasTexture(cv);
  t.wrapS=t.wrapT=THREE.RepeatWrapping; t.repeat.set(9,9);
  t.colorSpace=THREE.SRGBColorSpace; t.anisotropy=renderer.capabilities.getMaxAnisotropy();
  t.magFilter=THREE.LinearFilter; t.minFilter=THREE.LinearMipmapLinearFilter;
  return t;
}
const floor = new THREE.Mesh(
  new THREE.PlaneGeometry(34,34),
  new THREE.MeshStandardMaterial({map:checkerTexture(), roughness:0.34, metalness:0.0, envMapIntensity:0.9})
);
floor.rotation.x = -Math.PI/2;
floor.receiveShadow = true;
scene.add(floor);

/* ---------- 球体 ---------- */
const glass = new THREE.Mesh(
  new THREE.SphereGeometry(0.72, 96, 96),
  new THREE.MeshPhysicalMaterial({
    color:0xffffff, metalness:0, roughness:0.02,
    transmission:1.0, ior:1.47, thickness:0.8,
    attenuationColor:new THREE.Color(0xcfe4ff), attenuationDistance:4.5,
    clearcoat:1, clearcoatRoughness:0.02,
    iridescence:0.28, iridescenceIOR:1.3,
    envMapIntensity:1.35, side:THREE.FrontSide
  })
);
glass.position.set(-0.85, 0.72, 0.15);
glass.castShadow = true;
scene.add(glass);

const metal = new THREE.Mesh(
  new THREE.SphereGeometry(0.72, 96, 96),
  new THREE.MeshStandardMaterial({color:0xffffff, metalness:1.0, roughness:0.05, envMapIntensity:1.55})
);
metal.position.set(0.95, 0.72, 0.35);
metal.castShadow = true;
scene.add(metal);

/* ---------- 面光源（发光面 + 软阴影） ---------- */
const lightPos = new THREE.Vector3(2.3, 3.1, 1.6);
const lightMesh = new THREE.Mesh(
  new THREE.PlaneGeometry(1.5, 1.05),
  new THREE.MeshBasicMaterial({color:0xfff0d8, toneMapped:false, side:THREE.DoubleSide})
);
lightMesh.position.copy(lightPos);
lightMesh.lookAt(0, 0.6, 0.15);
scene.add(lightMesh);

const rectLight = new THREE.RectAreaLight(0xfff0d8, 1.9, 1.5, 1.05);
rectLight.position.copy(lightPos);
rectLight.lookAt(0, 0.6, 0.15);
scene.add(rectLight);

const key = new THREE.SpotLight(0xfff2df, 11, 25, Math.PI/2.7, 0.6, 1.0);
key.position.copy(lightPos);
key.target.position.set(0.1, 0.4, 0.2);
key.castShadow = true;
key.shadow.mapSize.set(2048,2048);
key.shadow.bias = -0.0004;
key.shadow.normalBias = 0.03;
key.shadow.radius = 7;
key.shadow.camera.near = 0.5;
key.shadow.camera.far = 20;
scene.add(key, key.target);

const fill = new THREE.DirectionalLight(0x7fa2ff, 0.35);
fill.position.set(-3, 2, -2);
scene.add(fill);
scene.add(new THREE.AmbientLight(0x2a3550, 0.25));

/* ---------- 焦散亮斑（叠加层） ---------- */
const cg = new THREE.Group();
function caustic(x,z,s,scale,op){
  const sp = new THREE.Sprite(new THREE.SpriteMaterial({
    map:checkerTexture(), color:0xffdca0, blending:THREE.AdditiveBlending,
    transparent:true, opacity:op, toneMapped:false, depthWrite:false
  }));
  sp.scale.set(s,s,1); sp.position.set(x,0.012,z);
  const g = new THREE.Sprite(new THREE.SpriteMaterial({
    map:checkerTexture(), color:0xffe4b4, blending:THREE.AdditiveBlending,
    transparent:true, opacity:op*0.5, toneMapped:false, depthWrite:false
  }));
  g.scale.set(s*scale,s*scale,1); g.position.set(x,0.008,z);
  cg.add(g,sp);
}
caustic(-0.62,0.30,0.95,1.7,0.85);
caustic(-1.15,0.05,0.55,1.6,0.6);
caustic(-0.15,0.45,0.42,1.5,0.5);
cg.rotation.y = Math.PI/2;      // 竖纹→地面横纹
cg.visible = false;
scene.add(cg);

/* ---------- 主渲染器 ---------- */
function renderScene(){
  renderer.render(scene, camera);
}

/* ---------- 离屏合成器（玻璃球内倒像 + 焦散） ---------- */
const oCanvas = document.createElement('canvas');
oCanvas.width=512; oCanvas.height=512;
const octx = oCanvas.getContext('2d');
let off = new THREE.WebGLRenderTarget(1080,1440, {depthBuffer:true, stencilBuffer:false, samples:0});
off.texture.type = THREE.UnsignedByteType;
off.texture.minFilter = THREE.LinearFilter;
off.texture.magFilter = THREE.LinearFilter;

const compScene = new THREE.Scene();
const compCam = new THREE.OrthographicCamera(-1,1,1,-1,0,2);
const compMesh = new THREE.Mesh(new THREE.PlaneGeometry(2,2),
  new THREE.ShaderMaterial({
    uniforms:{
      mainTex:{value:null},
      oCanvas:{value:oCanvas},
      ballScreen:{value:new THREE.Vector2(0.5,0.5)},
      ballRadius:{value:0.30},
      causticScreen:{value:new THREE.Vector2(0.0,0.0)},
      causticRadius:{value:0.18},
      causticIntensity:{value:0.0},
      glassTint:{value:new THREE.Vector3(0.66,0.80,1.0)}
    },
    vertexShader:`varying vec2 vUv; void main(){ vUv=uv; gl_Position=vec4(position.xy,0.,1.); }`,
    fragmentShader:`
      precision highp float;
      varying vec2 vUv;
      uniform sampler2D mainTex;
      uniform sampler2D oCanvas;
      uniform vec2 ballScreen; uniform float ballRadius;
      uniform vec2 causticScreen; uniform float causticRadius; uniform float causticIntensity;
      uniform vec3 glassTint;
      void main(){
        vec3 base = texture2D(mainTex, vUv).rgb;
        vec2 dc = (vUv - ballScreen)/max(ballRadius,1e-4);
        float r = length(dc);
        float edge = smoothstep(1.0, 0.93, r);
        if(edge > 0.001){
          float inv = 1.0/0.62;
          vec2 oc = vUv;
          oc.x = 1.0 - oc.x;
          vec2 rel = (oc - vec2(0.5))/0.24;
          float or = length(rel);
          float mask = smoothstep(1.0, 0.94, or);
          float ang = atan(rel.y, rel.x);
          vec2 dir = (or < 1e-3) ? dc : dc/r;
          float dist = abs(or - 1.0)*0.16;
          vec2 offv = dir*(dist*inv) + vec2(0.0, -0.05*mask*min(1.0,or));
          vec3 refr = texture2D(oCanvas, clamp(offv+0.5, 0.0, 1.0)).rgb;
          float vig = 1.0 - 0.18*pow(or,2.0);
          float ca = 0.05;
          vec3 refCa = vec3(
            texture2D(oCanvas, clamp(offv+0.5+vec2(ca,0.0),0.0,1.0)).r,
            texture2D(oCanvas, clamp(offv+0.5,0.0,1.0)).g,
            texture2D(oCanvas, clamp(offv+0.5-vec2(ca,0.0),0.0,1.0)).b
          );
          vec3 refrC = mix(refr, refCa, 0.35);
          refrC *= vig;
          refrC = mix(refrC, refrC*glassTint, 0.30);
          float rim = smoothstep(0.94, 1.0, or);
          refrC += vec3(0.12,0.16,0.22)*rim;
          base = mix(base, refrC, edge*mask);
        }
        vec2 cc = (vUv - causticScreen)/max(causticRadius,1e-4);
        float cl = length(cc);
        if(causticIntensity > 0.001){
          float ca = (1.0 - smoothstep(0.0, 1.0, cl))*causticIntensity;
          float ring = 1.0 - 0.5*abs(sin(cl*9.0));
          ca *= (0.75 + 0.25*ring);
          base += vec3(1.0, 0.78, 0.42)*ca;
        }
        float spec = pow(max(0.0, 1.0 - 2.0*length(vUv-0.5)), 2.0);
        base += vec3(0.02,0.03,0.05)*spec;
        gl_FragColor = vec4(base, 1.0);
      }`
  })
);
compScene.add(compMesh);

function renderToOff(){
  renderer.setRenderTarget(off);
  renderer.render(scene, camera);
}
function drawInversion(){
  renderer.readRenderTargetPixels(off, 0, 0, off.width, off.height, _buf);
  octx.clearRect(0,0,512,512);
  octx.fillStyle='#0a0e16';
  octx.fillRect(0,0,512,512);
  const img = new ImageData(512,512);
  const W=off.width, H=off.height, N=512;
  for(let y=0;y<N;y++){
    const srow = (H-1) - Math.floor((y+0.5)*H/N);
    for(let x=0;x<N;x++){
      const s = Math.floor((x+0.5)*W/N);
      const si = ((srow*W) + (W-1-s))*4;
      const di = (y*N+x)*4;
      img.data[di]   = _buf[si];
      img.data[di+1] = _buf[si+1];
      img.data[di+2] = _buf[si+2];
      img.data[di+3] = 255;
    }
  }
  octx.putImageData(img,0,0);
}
const _buf = new Uint8Array(off.width*off.height*4);
const _v = new THREE.Vector3();

/* ---------- 镜头（半圈环绕） ---------- */
function placeCamera(t){
  const T = 10;
  const th = -Math.PI*0.5 + Math.PI*(t/T);
  const R = 4.35, H = 2.05;
  camera.position.set(Math.cos(th)*R, H, Math.sin(th)*R);
  camera.lookAt(0.05, 0.66, 0.18);
}
function setOverlays(t){
  const T = 10;
  // 玻璃球屏幕坐标/半径
  _v.copy(glass.position); _v.y += 0.06; _v.project(camera);
  const gbs = new THREE.Vector2((_v.x*0.5+0.5)*off.width, (0.5-_v.y*0.5)*off.height);
  const gbd = gbs.distanceTo(new THREE.Vector2(off.width*0.5, off.height*0.42));
  const gr = 0.80*gbd/camera.position.distanceTo(glass.position);
  compMesh.material.uniforms.ballScreen.value.set(gbs.x/off.width, gbs.y/off.height);
  compMesh.material.uniforms.ballRadius.value = gr/1080*2.0;
  // 焦散屏幕坐标（玻璃球正下方地面点）
  _v.set(-0.6, 0.02, 0.30); _v.project(camera);
  const cbs = new THREE.Vector2((_v.x*0.5+0.5)*off.width, (0.5-_v.y*0.5)*off.height);
  compMesh.material.uniforms.causticScreen.value.set(cbs.x/off.width, cbs.y/off.height);
  const cdist = camera.position.distanceTo(new THREE.Vector3(-0.6,0.02,0.30));
  compMesh.material.uniforms.causticRadius.value = (0.95/cdist)/1080*2.0;
  const fade = THREE.MathUtils.smoothstep(t, 0.5, 1.7)*(1.0-THREE.MathUtils.smoothstep(t, 9.2, 10.0));
  compMesh.material.uniforms.causticIntensity.value = 0.95*fade;
  cg.visible = fade > 0.01;
  if(cg.visible){
    const s = 0.9 + 0.06*Math.sin(t*1.6);
    cg.scale.set(s,1,s);
    cg.children.forEach((sp,i)=>{ sp.material.opacity = (i%2?0.5:0.85)*fade; });
  }
}

/* ---------- seek：t 的纯函数 ---------- */
let _lastT = -1e9;
window.seek = async function(t){
  t = Math.max(0, Math.min(10, t||0));
  placeCamera(t);
  setOverlays(t);
  renderToOff();          // 场景（含玻璃折射）→ 离屏
  drawInversion();        // 读取→生成倒像纹理
  compMesh.material.uniforms.mainTex.value = off.texture;
  compMesh.material.uniforms.oCanvas.value.needUpdate = true;
  renderer.setRenderTarget(null);
  renderer.render(compScene, compCam);   // 合成到主画面
};

window.DUR = 10;
renderer.render(scene, camera);
window.READY = true;
</script>
</body>
</html>
```