```html
<!DOCTYPE html>
<html lang="zh">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>16 — 火山喷发</title>
<style>
  html,body{margin:0;padding:0;width:100%;height:100%;overflow:hidden;background:#000;}
  #scene{position:fixed;inset:0;}
  #overlay{position:fixed;top:0;left:0;z-index:10;font-family:"PingFang SC","Microsoft YaHei",system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;color:#fff;pointer-events:none;}
  #overlay .meta{position:absolute;top:26px;left:32px;font-size:15px;letter-spacing:.14em;color:rgba(255,255,255,.55);}
  #overlay h1{position:absolute;top:52px;left:30px;margin:0;font-size:60px;font-weight:800;letter-spacing:.06em;text-shadow:0 2px 18px rgba(0,0,0,.7),0 0 2px rgba(0,0,0,.5);}
  #overlay .sub{position:absolute;top:132px;left:33px;font-size:24px;font-weight:500;color:rgba(255,255,255,.82);letter-spacing:.03em;text-shadow:0 1px 10px rgba(0,0,0,.6);}
  #overlay .sub b{color:#ff5a2c;font-weight:800;}
</style>
</head>
<body>
<div id="scene"></div>
<div id="overlay">
  <div class="meta">16 — 测试 · 三维场景</div>
  <h1>火山喷发</h1>
  <div class="sub">岩浆、<b>火山灰</b>与烟雾</div>
</div>

<script type="importmap">
{
  "imports": {
    "three": "https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js",
    "three/addons/": "https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/"
  }
}
</script>

<script type="module">
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { ShaderPass } from 'three/addons/postprocessing/ShaderPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';

const DUR = 10;
let W = 1080, H = 1440;
const clamp = (x,a,b)=>Math.max(a,Math.min(b,x));
const lerp = (a,b,t)=>a+(b-a)*t;
const smooth = (a,b,x)=>{x=clamp((x-a)/(b-a),0,1);return x*x*(3-2*x);};
const easeOut = t=>1-Math.pow(1-t,3);
const sstep=(e0,e1,x)=>{x=clamp((x-e0)/(e1-e0),0,1);return x*x*(3-2*x);};
const hash=(a,b,c)=>{const s=Math.sin(a*127.1+b*311.7+c*74.7)*43758.5453;return s-Math.floor(s);};

let renderer,scene,camera,composer,glowPass,bloomPass,atmosPass;
let sun,rimLight;
let terrain, crater, lavaPool, glowDisc, glow2, glow3, glowCore;
let smokeMat, smokeMesh, fireMat, fireMesh, emberMat, emberMesh;
let pts, ptx, ppy, ppz, pvx, pvy, pvz, pbo, pbr;
let pcount, scount, fcount;
let lastT = -1, lastW = -1;
let readyFlag = false;

const CAM_A = new THREE.Vector3(17,9,22);
const CAM_B = new THREE.Vector3(6.5,4.6,8);
const TGT_A = new THREE.Vector3(0,3.2,0);
const TGT_B = new THREE.Vector3(0,6.4,0);
const MOUNT_TOP = 6.5;
const CRATER_Y = 6.5;
const MOUNT_R = 9;

// ---------- Terrain ----------
function makeTerrain(){
  const geo = new THREE.PlaneGeometry(200,200,180,180);
  geo.rotateX(-Math.PI/2);
  const pos = geo.attributes.position;
  const col = new Float32Array(pos.count*3);
  const rock = new THREE.Color(0x241a14);
  const rockDark = new THREE.Color(0x150e0a);
  const ash = new THREE.Color(0x6b5f52);
  const snow = new THREE.Color(0xd9d2c4);
  const craterCol = new THREE.Color(0x1c0e06);
  const tmp = new THREE.Color();
  for(let i=0;i<pos.count;i++){
    const x = pos.getX(i), z = pos.getZ(i);
    const r = Math.sqrt(x*x+z*z);
    let h;
    const mr = MOUNT_R*1.05;
    if(r < mr){
      const u = r/mr;
      h = MOUNT_TOP*Math.pow(1-u,1.65);
      h += (Math.sin(x*0.6)*Math.cos(z*0.5)*0.5 + Math.sin(x*1.7+z*1.3)*0.25)*0.25*(1-u);
      h += hash(i,1,1)*0.05;
      if(r < 1.6){ h = MOUNT_TOP - (1.6-r)*1.7; if(h>CRATER_Y) h=CRATER_Y; }
    } else {
      const d = r-mr;
      h = 2.4*Math.exp(-d*0.16)*(0.55+0.45*Math.cos(x*0.15+Math.sin(z*0.2)*2.0));
      h += Math.sin(x*0.1+z*0.13)*0.9 + Math.sin(x*0.23-z*0.17)*0.5;
      h += hash(i,2,2)*0.4;
      if(h<0) h*=0.5;
    }
    pos.setY(i,h);

    let base;
    const t1 = smooth(2.5,16,r);
    base.copy(rock).lerp(rockDark, clamp((2.4-h)/4,0,1));
    base.lerp(ash, t1*0.7);
    const t2 = smooth(18,46,r);
    base.lerp(snow, t2*0.35);
    if(r < 3){ base.lerp(craterCol, smooth(3,1.4,r)); }
    const glow = smooth(3.4,1.3,r);
    tmp.copy(base).lerp(new THREE.Color(0xff6a1e), glow*0.8);
    col[i*3]=tmp.r; col[i*3+1]=tmp.g; col[i*3+2]=tmp.b;
  }
  geo.setAttribute('color', new THREE.BufferAttribute(col,3));
  geo.computeVertexNormals();
  const mat = new THREE.MeshStandardMaterial({vertexColors:true, roughness:0.95, metalness:0.0, flatShading:true});
  const mesh = new THREE.Mesh(geo,mat);
  mesh.frustumCulled=false;
  return mesh;
}

function craterHeight(x,z){
  const r = Math.sqrt(x*x+z*z);
  const mr = MOUNT_R*1.05;
  if(r<mr){ const u=r/mr; let h=MOUNT_TOP*Math.pow(1-u,1.65);
    if(r<1.6){ h=MOUNT_TOP-(1.6-r)*1.7; if(h>CRATER_Y)h=CRATER_Y; }
    return h; }
  return CRATER_Y;
}

// ---------- Crater ----------
function makeCrater(){
  const geo = new THREE.CylinderGeometry(1.45,1.7,0.7,40,1,true);
  const mat = new THREE.MeshBasicMaterial({color:0x1c0c04,side:THREE.BackSide,depthWrite:false});
  const m = new THREE.Mesh(geo,mat);
  m.position.y = CRATER_Y-0.3;
  m.renderOrder = 1;
  m.frustumCulled=false;
  return m;
}

// ---------- Lava pool ----------
function makeLavaPool(){
  const geo = new THREE.CircleGeometry(1.4,40);
  geo.rotateX(-Math.PI/2);
  const mat = new THREE.MeshBasicMaterial({color:0xff7a1e,depthWrite:false});
  const m = new THREE.Mesh(geo,mat);
  m.position.y = CRATER_Y+0.02;
  m.renderOrder = 2;
  m.frustumCulled=false;
  return m;
}

function makeGlow(color,size,y,scaleY,op){
  const cv = document.createElement('canvas'); cv.width=cv.height=256;
  const ctx = cv.getContext('2d');
  const g = ctx.createRadialGradient(128,128,0,128,128,128);
  const c = new THREE.Color(color);
  g.addColorStop(0,`rgba(255,255,255,${op})`);
  g.addColorStop(0.25,`rgba(${c.r*255|0},${c.g*255|0},${c.b*255|0},${op*0.7})`);
  g.addColorStop(0.6,`rgba(${c.r*255|0},${c.g*255|0},${c.b*255|0},${op*0.25})`);
  g.addColorStop(1,'rgba(0,0,0,0)');
  ctx.fillStyle=g; ctx.fillRect(0,0,256,256);
  const tex = new THREE.CanvasTexture(cv);
  const mat = new THREE.SpriteMaterial({map:tex,transparent:true,blending:THREE.AdditiveBlending,depthWrite:false,depthTest:true});
  const s = new THREE.Sprite(mat);
  s.scale.set(size,size*scaleY,1);
  s.position.y=y;
  s.renderOrder=3;
  s.frustumCulled=false;
  return s;
}

// ---------- Post ----------
function glowShader(){
  return {
    uniforms:{
      tDiffuse:{value:null},
      uGlow:{value:new THREE.Vector2(540,425)},
      uGlow2:{value:new THREE.Vector2(0.78,0.60)},
      uGlowCol:{value:new THREE.Color(0xff7a2c)},
      uGlowCol2:{value:new THREE.Color(0xffb060)},
      uGlowInt:{value:0.0},
      uTime:{value:0}
    },
    vertexShader:`varying vec2 vUv; void main(){ vUv=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.0); }`,
    fragmentShader:`
      uniform sampler2D tDiffuse; uniform vec2 uGlow; uniform vec2 uGlow2;
      uniform vec3 uGlowCol; uniform vec3 uGlowCol2; uniform float uGlowInt; uniform float uTime;
      varying vec2 vUv;
      void main(){
        vec4 c = texture2D(tDiffuse, vUv);
        float d = length(vUv - uGlow);
        float glow = exp(-d*d*5.5)*uGlowInt;
        c.rgb += uGlowCol*glow;
        float d2 = length(vUv - uGlow2);
        float glow2 = exp(-d2*d2*3.2)*uGlowInt*0.5;
        c.rgb += uGlowCol2*glow2;
        float vig = smoothstep(1.15,0.45, length(vUv-0.5)*1.5);
        c.rgb *= mix(0.72,1.0,vig);
        gl_FragColor = c;
      }`
  };
}
function atmosShader(){
  return {
    uniforms:{
      tDiffuse:{value:null},
      uTime:{value:0},
      uHorizonY:{value:0.745},
      uGlowX:{value:0.5},
      uGlowY:{value:0.60},
      uGlow:{value:0.0},
      uSun:{value:0.14}
    },
    vertexShader:`varying vec2 vUv; void main(){ vUv=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.0); }`,
    fragmentShader:`
      uniform sampler2D tDiffuse; uniform float uTime; uniform float uHorizonY;
      uniform float uGlowX; uniform float uGlowY; uniform float uGlow; uniform float uSun;
      varying vec2 vUv;
      float hash(vec2 p){ p=fract(p*vec2(123.34,345.45)); p+=dot(p,p+34.345); return fract(p.x*p.y); }
      float noise(vec2 p){ vec2 i=floor(p); vec2 f=fract(p); f=f*f*(3.0-2.0*f);
        float a=hash(i); float b=hash(i+vec2(1,0)); float c=hash(i+vec2(0,1)); float d=hash(i+vec2(1,1));
        return mix(mix(a,b,f.x),mix(c,d,f.x),f.y); }
      void main(){
        vec4 c = texture2D(tDiffuse, vUv);
        float y = vUv.y;
        float below = smoothstep(0.9,0.3,y);
        float above = 1.0-below;
        float sunX = 0.28 + 0.02*sin(uTime*0.1);
        float sunD = length(vUv - vec2(sunX, uHorizonY));
        float sun = exp(-sunD*sunD*7.0)*uSun;
        float dG = distance(vUv, vec2(uGlowX,uGlowY));
        float glow = exp(-dG*dG*4.5)*uGlow;
        float haze = noise(vUv*vec2(3.0,6.0) + vec2(uTime*0.02,0.0))*0.5
                   + noise(vUv*vec2(6.0,12.0) - vec2(0.0,uTime*0.03))*0.5;
        c.rgb += vec3(1.0,0.55,0.25)*below*0.10*(0.5+haze);
        c.rgb += vec3(1.0,0.45,0.20)*glow*0.55;
        c.rgb += vec3(1.0,0.75,0.45)*sun;
        c.rgb += vec3(0.45,0.28,0.40)*above*0.06;
        gl_FragColor = c;
      }`
  };
}

// ---------- Particles ----------
function ppos(i,t){ return pbo[i] + pvx[i]*t + 0.5*pvx[i]*0*t; }
function ppy(i,t){ return pbo[i] + pvy[i]*t - 4.9*t*t + 0.5*pvy[i]*0*t; }
function ppz(i,t){ return pbz(i,t); }
function pbz(i,t){ return pbo_z(i,t); }
function pbo_z(i,t){ return ppz0(i,t); }

function spawnParticle(i,t0){
  const a = hash(i,101,7)*6.28318;
  const sp = 6.5 + hash(i,102,8)*6.5;
  const vy = 13.0 + hash(i,103,9)*10.0;
  const rad = 0.15 + hash(i,104,5)*0.9;
  const ox = Math.cos(a)*rad, oz = Math.sin(a)*rad;
  ptx[i]=ox; pty[i]=CRATER_Y+0.2; ptz[i]=oz;
  pvx[i]=Math.cos(a)*sp + (hash(i,105,3)-0.5)*1.6;
  pvy[i]=vy;
  pvz[i]=Math.sin(a)*sp + (hash(i,106,4)-0.5)*1.6;
  pbr[i]=0.055+hash(i,107,6)*0.13;
}

function emberMatFn(){
  return {
    uniforms:{ uTime:{value:0}, uPix:{value:1.0} },
    vertexShader:`
      attribute vec3 aOffset; attribute vec3 aVelocity; attribute vec3 aColor; attribute float aSize;
      uniform float uTime; uniform float uPix;
      varying vec3 vColor; varying float vA;
      void main(){
        vec3 p = aOffset + aVelocity*uTime;
        p.y -= 4.9*uTime*uTime;
        float life = uTime;
        vA = exp(-life*1.0) * smoothstep(10.5,11.5,p.y);
        vec4 mv = modelViewMatrix * vec4(p,1.0);
        gl_PointSize = aSize * uPix * (320.0 / -mv.z);
        vColor = aColor;
        gl_Position = projectionMatrix * mv;
      }`,
    fragmentShader:`
      varying vec3 vColor; varying float vA;
      void main(){
        vec2 d = gl_PointCoord - 0.5;
        float r = length(d)*2.0;
        if(r>1.0) discard;
        float core = smoothstep(1.0,0.0,r);
        float hot = smoothstep(0.5,0.0,r);
        vec3 col = vColor*(0.4+core*0.6) + vec3(1.0,0.85,0.55)*hot*0.8;
        gl_FragColor = vec4(col, vA*(0.35+0.65*core));
      }`
  };
}

function makeFire(){
  const g = new THREE.BufferGeometry();
  const n=300;
  const pos=new Float32Array(n*3), siz=new Float32Array(n), br=new Float32Array(n);
  for(let i=0;i<n;i++){
    const a=hash(i,201,1)*6.283, rad=Math.sqrt(hash(i,202,2))*1.4;
    pos[i*3]=Math.cos(a)*rad; pos[i*3+1]=CRATER_Y+0.05; pos[i*3+2]=Math.sin(a)*rad;
    siz[i]=0.10+hash(i,203,3)*0.20;
    br[i]=hash(i,204,4);
  }
  g.setAttribute('position',new THREE.BufferAttribute(pos,3));
  g.setAttribute('aSize',new THREE.BufferAttribute(siz,1));
  g.setAttribute('aBr',new THREE.BufferAttribute(br,1));
  const mat = new THREE.ShaderMaterial({
    uniforms:{uTime:{value:0},uPix:{value:1}},
    vertexShader:`
      attribute float aSize; attribute float aBr;
      uniform float uTime; uniform float uPix;
      varying float vB; varying float vH;
      void main(){
        float t = uTime;
        float sp = 1.4+aBr*1.6;
        float life = fract(t*0.85 + aBr*1.7);
        float yy = position.y + life*5.5;
        float sw = sin((t*3.0+aBr*6.283))*0.15;
        vec3 p = position; p.x += sw*life; p.z += cos(t*2.7+aBr*6.283)*0.12*life; p.y = yy;
        vH = life; vB = aBr;
        vec4 mv = modelViewMatrix*vec4(p,1.0);
        gl_PointSize = aSize*(1.0+life*2.0)*uPix*(300.0/-mv.z);
        gl_Position = projectionMatrix*mv;
      }`,
    fragmentShader:`
      varying float vB; varying float vH;
      void main(){
        vec2 d = gl_PointCoord-0.5; float r=length(d)*2.0; if(r>1.0) discard;
        float core = smoothstep(1.0,0.0,r);
        float h = 1.0-vH;
        vec3 col = mix(vec3(1.0,0.95,0.65), vec3(1.0,0.30,0.05), vH);
        col = mix(col, vec3(1.0,0.15,0.02), vH*vH);
        gl_FragColor = vec4(col*(0.6+core*0.7), core*(0.9-h*0.6));
      }`,
    transparent:true, depthWrite:false, blending:THREE.AdditiveBlending
  });
  const m = new THREE.Points(g,mat);
  m.frustumCulled=false; m.renderOrder=5;
  return m;
}

function makeSmoke(){
  const n=90;
  const g = new THREE.BufferGeometry();
  const pos=new Float32Array(n*3), siz=new Float32Array(n), br=new Float32Array(n);
  for(let i=0;i<n;i++){
    const a=hash(i,301,1)*6.283, rad=Math.sqrt(hash(i,302,2))*1.6;
    pos[i*3]=Math.cos(a)*rad; pos[i*3+1]=CRATER_Y; pos[i*3+2]=Math.sin(a)*rad;
    siz[i]=0.6+hash(i,303,3)*1.0;
    br[i]=hash(i,304,4);
  }
  g.setAttribute('position',new THREE.BufferAttribute(pos,3));
  g.setAttribute('aSize',new THREE.BufferAttribute(siz,1));
  g.setAttribute('aBr',new THREE.BufferAttribute(br,1));
  const mat = new THREE.ShaderMaterial({
    uniforms:{
      uTime:{value:0}, uPix:{value:1},
      uLava:{value:1.0},
      uLavaPos:{value:new THREE.Vector3(0,CRATER_Y,0)},
      uCamPos:{value:new THREE.Vector3()}
    },
    vertexShader:`
      attribute float aSize; attribute float aBr;
      uniform float uTime; uniform float uPix; uniform float uLava;
      uniform vec3 uLavaPos; uniform vec3 uCamPos;
      varying float vA; varying float vL;
      void main(){
        float t = uTime;
        float sp = 1.3 + aBr*1.4;
        float cyc = 9.0;
        float tt = mod(t*sp + aBr*cyc, cyc);
        float prog = tt/cyc;
        float rise = prog*26.0;
        float grow = 1.0 + prog*5.0;
        float ang = t*0.5 + aBr*6.283;
        float sw = sin(ang + tt*0.8)*(0.6 + prog*1.6);
        float sz = cos(ang*1.3 + tt*0.6)*(0.6 + prog*1.6);
        vec3 p = position;
        p.x += sw + sin(prog*6.0 + aBr*4.0)*0.4;
        p.z += sz;
        p.y = position.y + rise;
        vec4 mv = modelViewMatrix*vec4(p,1.0);
        gl_PointSize = aSize*grow*uPix*(300.0/-mv.z);
        float alphaBase = smoothstep(0.0,0.12,prog)*(1.0-smoothstep(0.6,1.0,prog));
        vA = alphaBase;
        float dl = distance(p, uLavaPos);
        vL = exp(-dl*0.10)*uLava;
        gl_Position = projectionMatrix*mv;
      }`,
    fragmentShader:`
      varying float vA; varying float vL;
      void main(){
        vec2 d = gl_PointCoord-0.5; float r=length(d)*2.0; if(r>1.0) discard;
        float soft = smoothstep(1.0,0.25,r);
        float edge = smoothstep(0.2,0.0,r);
        vec3 base = mix(vec3(0.30,0.27,0.25), vec3(0.13,0.12,0.12), edge);
        base += (1.0-edge)*0.06;
        vec3 lit = vec3(1.0,0.45,0.15);
        vec3 col = base;
        col = mix(col, lit, vL*0.75*soft);
        float a = soft*0.22*vA;
        a += vL*soft*0.5*vA;
        gl_FragColor = vec4(col, a);
      }`,
    transparent:true, depthWrite:false, blending:THREE.NormalBlending
  });
  const m = new THREE.Points(g,mat);
  m.frustumCulled=false; m.renderOrder=4;
  return {mesh:m, mat:mat};
}

function buildEmberSystem(){
  pcount = 520;
  ptx=new Float32Array(pcount); pty=new Float32Array(pcount); ptz=new Float32Array(pcount);
  pvx=new Float32Array(pcount); pvy=new Float32Array(pcount); pvz=new Float32Array(pcount);
  pbo=new Float32Array(pcount*3); pbr=new Float32Array(pcount);
  const col=new Float32Array(pcount*3), siz=new Float32Array(pcount);
  const g=new THREE.BufferGeometry();
  g.setAttribute('position',new THREE.BufferAttribute(new Float32Array(pcount*3),3));
  g.setAttribute('aOffset',new THREE.BufferAttribute(new Float32Array(pcount*3),3));
  g.setAttribute('aVelocity',new THREE.BufferAttribute(new Float32Array(pcount*3),3));
  g.setAttribute('aColor',new THREE.BufferAttribute(col,3));
  g.setAttribute('aSize',new THREE.BufferAttribute(siz,1));
  const mat = new THREE.ShaderMaterial({
    uniforms:{uTime:{value:0},uPix:{value:1}},
    vertexShader:`
      attribute vec3 aOffset; attribute vec3 aVelocity; attribute vec3 aColor; attribute float aSize;
      uniform float uTime; uniform float uPix;
      varying vec3 vColor; varying float vA;
      void main(){
        vec3 p = aOffset + aVelocity*uTime;
        p.y -= 4.9*uTime*uTime;
        float life = uTime;
        vA = exp(-life*0.9) * smoothstep(10.0,11.5,p.y);
        vec4 mv = modelViewMatrix*vec4(p,1.0);
        gl_PointSize = aSize * uPix * (340.0 / -mv.z);
        vColor = aColor;
        gl_Position = projectionMatrix * mv;
      }`,
    fragmentShader:`
      varying vec3 vColor; varying float vA;
      void main(){
        vec2 d = gl_PointCoord - 0.5;
        float r = length(d)*2.0; if(r>1.0) discard;
        float core = smoothstep(1.0,0.0,r);
        float hot = smoothstep(0.45,0.0,r);
        vec3 col = vColor*(0.35+core*0.65) + vec3(1.0,0.85,0.5)*hot*0.9;
        gl_FragColor = vec4(col, vA*(0.35+0.65*core));
      }`,
    transparent:true, depthWrite:false, blending:THREE.AdditiveBlending
  });
  const m = new THREE.Points(g,mat);
  m.frustumCulled=false; m.renderOrder=5;
  return {mesh:m, mat:mat, g:g};
}

function updateEmbers(t){
  const colA = emberMat.uniforms;
  const off = emberMesh.geometry.attributes.aOffset;
  const vel = emberMesh.geometry.attributes.aVelocity;
  const col = emberMesh.geometry.attributes.aColor;
  for(let i=0;i<pcount;i++){
    const t0 = i*0.02;
    const el = t - t0;
    if(el < 0){
      // not yet emitted -> park below screen with zero alpha
      ptx[i]=ptx[i]; // keep
      off.setXYZ(i,0,-100,0);
      vel.setXYZ(i,pvx[i],pvy[i],pvz[i]);
    } else {
      const a = hash(i,101,7)*6.28318;
      const sp = 6.5 + hash(i,102,8)*6.5;
      const vy = 13.0 + hash(i,103,9)*10.0;
      const rad = 0.15 + hash(i,104,5)*0.9;
      const ox=Math.cos(a)*rad, oz=Math.sin(a)*rad;
      const vx=Math.cos(a)*sp + (hash(i,105,3)-0.5)*1.6;
      const vz=Math.sin(a)*sp + (hash(i,106,4)-0.5)*1.6;
      off.setXYZ(i,ox,CRATER_Y+0.2,oz);
      vel.setXYZ(i,vx,vy,vz);
      col.setXYZ(i,1.0,0.45+0.2*hash(i,108,2),0.12);
    }
  }
  off.needsUpdate=true; vel.needsUpdate=true; col.needsUpdate=true;
  emberMat.uniforms.uTime.value = t;
}

// ---------- Scene setup ----------
function init(){
  scene = new THREE.Scene();
  scene.fog = new THREE.FogExp2(0x5a3550, 0.006);

  camera = new THREE.PerspectiveCamera(50, W/H, 0.1, 500);

  renderer = new THREE.WebGLRenderer({antialias:true, powerPreference:'high-performance'});
  renderer.setPixelRatio(Math.min(window.devicePixelRatio||1, 2));
  renderer.setSize(W,H,false);
  renderer.setClearColor(0x000000,1);
  document.getElementById('scene').appendChild(renderer.domElement);

  // lights
  sun = new THREE.DirectionalLight(0xffa864, 1.4);
  sun.position.set(-30, 8, -22);
  scene.add(sun);
  const hemi = new THREE.HemisphereLight(0x7a4f7a, 0x1a100c, 0.7);
  scene.add(hemi);
  rimLight = new THREE.DirectionalLight(0xff6a2c, 0.0);
  rimLight.position.set(0, 6, 4);
  scene.add(rimLight);
  const lavaPt = new THREE.PointLight(0xff6a1e, 0.0, 40, 2.0);
  lavaPt.position.set(0, CRATER_Y+0.5, 0);
  scene.add(lavaPt);
  scene.userData.lavaPt = lavaPt;

  // terrain + crater + pool + glows
  terrain = makeTerrain(); scene.add(terrain);
  crater = makeCrater(); scene.add(crater);
  lavaPool = makeLavaPool(); scene.add(lavaPool);
  glowDisc = makeGlow(0xff7a2c, 10, CRATER_Y+0.2, 0.5, 0.9); scene.add(glowDisc);
  glow2 = makeGlow(0xff9a4a, 6, CRATER_Y+0.8, 0.5, 0.7); scene.add(glow2);
  glow3 = makeGlow(0xffcf8a, 3, CRATER_Y+0.4, 0.4, 0.8); scene.add(glow3);

  // particles
  const e = buildEmberSystem(); emberMesh=e.mesh; emberMat=e.mat; scene.add(emberMesh);
  const sm = makeSmoke(); smokeMesh=sm.mesh; smokeMat=sm.mat; scene.add(smokeMesh);
  fireMesh = makeFire(); fireMat=fireMesh.material; scene.add(fireMesh);

  // post
  const rt = new THREE.WebGLRenderTarget(W,H,{type:THREE.HalfFloatType});
  composer = new EffectComposer(renderer, rt);
  composer.addPass(new RenderPass(scene,camera));
  glowPass = new ShaderPass(glowShader()); composer.addPass(glowPass);
  bloomPass = new UnrealBloomPass(new THREE.Vector2(W,H), 0.85, 0.55, 0.7);
  composer.addPass(bloomPass);
  atmosPass = new ShaderPass(atmosShader()); composer.addPass(atmosPass);
  composer.addPass(new OutputPass());

  onResize();
}

function onResize(){
  const w = window.innerWidth||W, h = window.innerHeight||H;
  if(w===lastW && h===lastH) return;
  lastW=w; lastH=h;
  camera.aspect = w/h; camera.updateProjectionMatrix();
  const pr = renderer.getPixelRatio();
  renderer.setSize(w,h,false);
  composer.setSize(w,h);
  bloomPass.setSize(w,h);
  const pix = (w*pr)/1080.0;
  if(smokeMat) smokeMat.uniforms.uPix.value = pix;
  if(fireMat) fireMat.uniforms.uPix.value = pix;
  if(emberMat) emberMat.uniforms.uPix.value = pix;
}

let lastH=-1;
window.addEventListener('resize', onResize);

// ---------- Render at t ----------
function renderAt(t){
  const er = smooth(0.2,1.3,t);
  const flick = 0.9 + 0.18*(0.5+0.5*Math.sin(t*8.0)) * er;

  // camera
  const ct = smooth(0.0,DUR,t);
  camera.position.lerpVectors(CAM_A,CAM_B,ct);
  const tgt = new THREE.Vector3().lerpVectors(TGT_A,TGT_B,ct);
  camera.position.y += 0.15*Math.sin(t*0.8);
  camera.lookAt(tgt);

  // lava pool flicker
  const lp = 0.7 + 0.3*Math.sin(t*9.0)*0.5 + 0.2*Math.sin(t*17.0);
  const c = new THREE.Color(0xff5a12).lerp(new THREE.Color(0xffb040), clamp(lp*0.5,0,1));
  lavaPool.material.color.copy(c);
  scene.userData.lavaPt.intensity = 6.0*er*flick;
  rimLight.intensity = 1.2*er*flick;

  // glows
  const gI = er*flick;
  glowDisc.material.opacity = 0.9*er; glow2.material.opacity=0.7*er; glow3.material.opacity=0.8*er;
  glowDisc.scale.set(10*(1+0.1*Math.sin(t*5)),5*(1+0.1*Math.sin(t*5)),1);
  glow2.scale.set(6+1.5*Math.sin(t*7),3.2,1);
  glow3.scale.set(3+0.8*Math.sin(t*11),1.8,1);

  // post uniforms
  glowPass.uniforms.uGlowInt.value = gI;
  glowPass.uniforms.uTime.value = t;
  const wN = W, hN = H;
  glowPass.uniforms.uGlow.value.set(0.5, 0.59);
  glowPass.uniforms.uGlow2.value.set(0.5, 0.63);
  atmosPass.uniforms.uTime.value = t;
  atmosPass.uniforms.uGlow.value = er*flick;
  atmosPass.uniforms.uGlowX.value = 0.5;
  atmosPass.uniforms.uGlowY.value = 0.59;
  atmosPass.uniforms.uSun.value = 0.10 + 0.05*Math.sin(t*0.3);
  bloomPass.strength = 0.7 + 0.5*er;

  // particles
  smokeMat.uniforms.uTime.value = t;
  smokeMat.uniforms.uLava.value = er;
  smokeMat.uniforms.uLavaPos.value.set(0,CRATER_Y,0);
  smokeMat.uniforms.uCamPos.value.copy(camera.position);
  fireMat.uniforms.uTime.value = t;
  updateEmbers(t);

  composer.render();
}

// ---------- boot ----------
function boot(){
  try{
    init();
    window.DUR = DUR;
    window.seek = async function(t){
      if(!renderer) return;
      renderAt(clamp(t,0,DUR));
    };
    window.READY = true;
  }catch(e){
    console.error('init failed', e);
  }
}

if(document.readyState === 'complete'){ boot(); }
else { window.addEventListener('load', boot); setTimeout(boot, 2500); }
</script>
</body>
</html>
```