改动：降低波幅并加强远处衰减，减弱杂乱的白色高光；把干涉条纹着色提前到 4.5 秒开始，加强带用亮青色、抵消带压暗，让双曲线形的加强带和抵消带一眼可辨。

```html
<!DOCTYPE html>
<html lang="zh">
<head>
<meta charset="UTF-8">
<title>08 双波源干涉</title>
<style>
  html,body{margin:0;padding:0;width:1080px;height:1440px;overflow:hidden;background:#050b16;}
  #wrap{position:relative;width:1080px;height:1440px;overflow:hidden;}
  canvas{display:block;position:absolute;left:0;top:0;width:1080px;height:1440px;}
  #hud{position:absolute;left:0;top:0;width:100%;height:100%;pointer-events:none;
       font-family:"PingFang SC","Noto Sans CJK SC","Microsoft YaHei","Source Han Sans SC",sans-serif;color:#eef4fb;}
  #topfade{position:absolute;left:0;top:0;width:100%;height:340px;
       background:linear-gradient(to bottom,rgba(4,9,18,.92) 0%,rgba(4,9,18,.6) 60%,rgba(4,9,18,0) 100%);}
  #botfade{position:absolute;left:0;bottom:0;width:100%;height:220px;
       background:linear-gradient(to top,rgba(4,9,18,.9) 0%,rgba(4,9,18,.55) 55%,rgba(4,9,18,0) 100%);}
  #tag{position:absolute;left:64px;top:56px;font-size:26px;letter-spacing:3px;color:#9fb3c8;}
  #title{position:absolute;left:62px;top:104px;font-size:96px;font-weight:800;letter-spacing:6px;
         text-shadow:0 4px 24px rgba(0,0,0,.6);}
  #sub{position:absolute;left:66px;top:232px;font-size:40px;letter-spacing:3px;color:#d6e2ee;
       text-shadow:0 2px 12px rgba(0,0,0,.6);}
  #sub .red{color:#ff3b3b;font-weight:700;}
  #status{position:absolute;left:0;width:100%;bottom:70px;text-align:center;font-size:34px;
          letter-spacing:4px;color:#e2edf6;text-shadow:0 2px 14px rgba(0,0,0,.9);}
  #status b{color:#ff4a4a;}
  #legend{position:absolute;right:64px;top:62px;font-size:24px;color:#9fb3c8;text-align:right;line-height:1.6;}
</style>
</head>
<body>
<div id="wrap">
  <div id="hud">
    <div id="topfade"></div>
    <div id="botfade"></div>
    <div id="tag">08 — 测试 · 物理仿真</div>
    <div id="title">双波源干涉</div>
    <div id="sub"><span class="red">峰峰</span>相遇加强，<span class="red">峰谷</span>相遇抵消</div>
    <div id="legend">λ = 1.0　d = 3.2λ<br>同相波源 S₁ · S₂</div>
    <div id="status"></div>
  </div>
</div>
<script type="importmap">{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js","three/addons/":"https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/"}}</script>
<script type="module">
import * as THREE from 'three';

window.DUR = 10;
const W = 1080, H = 1440;

const A = 0.14, LAMBDA = 1.0, C = 2.0;
const K = 2*Math.PI/LAMBDA, OMEGA = K*C;
const S1 = new THREE.Vector2(-1.6, 0), S2 = new THREE.Vector2(1.6, 0);
const T1 = 0.5, T2 = 1.5;

const renderer = new THREE.WebGLRenderer({antialias:true, preserveDrawingBuffer:true});
renderer.setPixelRatio(1);
renderer.setSize(W, H, false);
renderer.setClearColor(0x050b16, 1);
document.getElementById('wrap').prepend(renderer.domElement);

const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(42, W/H, 0.1, 100);
camera.position.set(0, 8.2, 9.6);
camera.lookAt(0, -0.6, -1.4);

const glslHeight = `
uniform float uTime;
uniform vec2 uS1; uniform vec2 uS2;
uniform float uT1; uniform float uT2;
const float A=${A.toFixed(4)}; const float K=${K.toFixed(6)};
const float OM=${OMEGA.toFixed(6)}; const float CS=${C.toFixed(4)};
float src(float r, float t0){
  float tt = uTime - t0;
  if(tt <= 0.0) return 0.0;
  float front = CS*tt;
  float env = smoothstep(front, front-0.9, r);
  float ramp = smoothstep(0.0, 0.5, tt);
  float near = smoothstep(0.0, 0.25, r) * 0.7 + 0.3;
  return A*env*ramp*near*sin(K*r - OM*tt);
}
float hgt(vec2 p){
  float r1 = length(p-uS1), r2 = length(p-uS2);
  float dec = 1.0/(1.0 + 0.3*(r1+r2)*0.5);
  return dec*(src(r1,uT1) + src(r2,uT2));
}
`;

const mat = new THREE.ShaderMaterial({
  uniforms:{
    uTime:{value:0}, uS1:{value:S1}, uS2:{value:S2}, uT1:{value:T1}, uT2:{value:T2}
  },
  vertexShader: glslHeight + `
    varying vec3 vW;
    void main(){
      vec3 p = position;
      p.y += hgt(p.xz);
      vW = (modelMatrix*vec4(p,1.0)).xyz;
      gl_Position = projectionMatrix*viewMatrix*vec4(vW,1.0);
    }`,
  fragmentShader: glslHeight + `
    varying vec3 vW;
    vec3 sky(vec3 d){
      float y = clamp(d.y, 0.0, 1.0);
      vec3 hor = vec3(0.5,0.56,0.66);
      vec3 mid = vec3(0.18,0.3,0.5);
      vec3 zen = vec3(0.03,0.08,0.2);
      vec3 c = mix(hor, mid, smoothstep(0.0,0.3,y));
      c = mix(c, zen, smoothstep(0.3,0.9,y));
      return c;
    }
    void main(){
      vec2 p = vW.xz;
      float e = 0.02;
      float h0 = hgt(p);
      float hx = hgt(p+vec2(e,0.0));
      float hz = hgt(p+vec2(0.0,e));
      vec3 n = normalize(vec3(-(hx-h0)/e, 1.0, -(hz-h0)/e));
      vec3 V = normalize(cameraPosition - vW);
      vec3 R = reflect(-V, n);
      float fres = 0.04 + 0.96*pow(1.0 - max(dot(n,V),0.0), 5.0);
      fres = clamp(fres*1.1 + 0.05, 0.0, 1.0);
      vec3 deep = vec3(0.012,0.07,0.11);
      vec3 shallow = vec3(0.05,0.3,0.36);
      float crest = clamp(h0/(A*0.9)*0.5+0.5, 0.0, 1.0);
      vec3 body = mix(deep, shallow, crest*0.6);
      vec3 sun = normalize(vec3(0.4, 0.62, 0.7));
      float diff = max(dot(n, sun), 0.0);
      body *= 0.55 + 0.7*diff;
      // stable-interference band tint
      float r1 = length(p-uS1), r2 = length(p-uS2);
      float cover = smoothstep(CS*(uTime-uT2), CS*(uTime-uT2)-1.5, max(r1,r2));
      float amp = abs(cos(K*(r1-r2)*0.5));
      float w = smoothstep(4.5, 6.5, uTime)*cover;
      float fade = 1.0 - smoothstep(6.0, 10.0, length(p - vec2(0.0,-1.0)));
      vec3 col = mix(body, sky(R), fres);
      col += vec3(0.0,0.16,0.19)*pow(amp,4.0)*w*fade;
      col *= mix(1.0, 0.55, pow(1.0-amp,4.0)*w*fade);
      float rs = max(dot(R,sun),0.0);
      col += vec3(1.0,0.92,0.8)*(pow(rs,220.0)*2.0 + pow(rs,40.0)*0.1);
      vec3 L2 = normalize(vec3(-0.6,0.8,0.4));
      vec3 Hh = normalize(L2+V);
      col += vec3(0.7,0.82,0.95)*pow(max(dot(n,Hh),0.0), 160.0)*0.6;
      float dist = length(vW.xz - vec2(0.0,-1.0));
      float fog = smoothstep(7.0, 13.0, dist);
      col = mix(col, vec3(0.02,0.045,0.08), fog);
      col = pow(col, vec3(0.92));
      gl_FragColor = vec4(col, 1.0);
    }`
});

const geo = new THREE.PlaneGeometry(30, 30, 520, 520);
geo.rotateX(-Math.PI/2);
const water = new THREE.Mesh(geo, mat);
water.position.z = -2;
scene.add(water);

function makeSource(pos){
  const g = new THREE.Group();
  const ball = new THREE.Mesh(new THREE.SphereGeometry(0.14, 32, 16),
    new THREE.MeshBasicMaterial({color:0xff4444}));
  const halo = new THREE.Mesh(new THREE.SphereGeometry(0.26, 32, 16),
    new THREE.MeshBasicMaterial({color:0xff5544, transparent:true, opacity:0.25, depthWrite:false}));
  const rod = new THREE.Mesh(new THREE.CylinderGeometry(0.025,0.025,0.9,12),
    new THREE.MeshBasicMaterial({color:0xddeeff, transparent:true, opacity:0.7}));
  rod.position.y = 0.55;
  g.add(ball); g.add(halo); g.add(rod);
  g.position.set(pos.x, 0, pos.y);
  scene.add(g);
  return {g, ball, halo, rod};
}
const m1 = makeSource(S1), m2 = makeSource(S2);

function smooth(e0,e1,x){ const t=Math.min(Math.max((x-e0)/(e1-e0),0),1); return t*t*(3-2*t); }
function srcOsc(t, t0){ const tt=t-t0; if(tt<=0) return 0; return 0.18*smooth(0,0.5,tt)*Math.sin(-OMEGA*tt); }

const statusEl = document.getElementById('status');
function setStatus(t){
  let s;
  if (t < T1) s = '水面静止';
  else if (t < T2) s = '波源 S₁ 起振，圆形波纹扩散';
  else if (t < 3.6) s = '波源 S₂ 起振，两列波相向传播';
  else if (t < 5.5) s = '波纹相遇，开始叠加';
  else s = '稳定干涉：<b>加强带</b>起伏剧烈，<b>抵消带</b>几乎平静';
  if (statusEl.innerHTML !== s) statusEl.innerHTML = s;
}

function render(t){
  mat.uniforms.uTime.value = t;
  [[m1,T1],[m2,T2]].forEach(([m,t0])=>{
    const y = srcOsc(t, t0);
    m.ball.position.y = y; m.halo.position.y = y; m.rod.position.y = 0.55 + y;
    const active = t > t0;
    m.halo.material.opacity = active ? 0.18 + 0.15*Math.abs(Math.sin(OMEGA*(t-t0))) : 0.08;
    m.halo.scale.setScalar(active ? 1.0 + 0.3*Math.abs(Math.sin(OMEGA*(t-t0))) : 0.8);
  });
  setStatus(t);
  renderer.render(scene, camera);
}

window.seek = async (t) => { render(Math.max(0, Math.min(window.DUR, t))); };

(async () => {
  try { await document.fonts.ready; } catch(e) {}
  render(0);
  window.READY = true;
})();
</script>
</body>
</html>
```