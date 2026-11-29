```html
<!DOCTYPE html>
<html lang="zh">
<head>
<meta charset="utf-8">
<title>火山喷发</title>
<style>
  html,body{margin:0;padding:0;width:1080px;height:1440px;overflow:hidden;background:#000;}
  #wrap{position:relative;width:1080px;height:1440px;overflow:hidden;}
  canvas{display:block;position:absolute;left:0;top:0;width:1080px;height:1440px;}
  #shade{position:absolute;left:0;top:0;width:1080px;height:420px;
    background:linear-gradient(to bottom,rgba(8,6,20,0.65),rgba(8,6,20,0));pointer-events:none;}
  #ui{position:absolute;left:72px;top:64px;color:#fff;
    font-family:"PingFang SC","Noto Sans CJK SC","Source Han Sans SC","Microsoft YaHei","Hiragino Sans GB",sans-serif;
    text-shadow:0 2px 12px rgba(0,0,0,0.6);pointer-events:none;}
  .tag{font-size:26px;letter-spacing:3px;opacity:0.82;font-weight:400;}
  h1{margin:22px 0 0 0;font-size:104px;line-height:1.1;font-weight:800;letter-spacing:8px;}
  .sub{margin-top:18px;font-size:40px;font-weight:500;letter-spacing:4px;opacity:0.95;}
  .red{color:#ff3b2f;font-weight:800;}
</style>
<script type="importmap">{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js","three/addons/":"https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/"}}</script>
</head>
<body>
<div id="wrap">
  <div id="shade"></div>
  <div id="ui">
    <div class="tag">16 — 测试 · 三维场景</div>
    <h1>火山喷发</h1>
    <div class="sub"><span class="red">岩浆</span>、火山灰与烟雾</div>
  </div>
</div>
<script>window.DUR = 10; window.READY = false;</script>
<script type="module">
import * as THREE from 'three';

const W = 1080, Hh = 1440;
// ---------- deterministic helpers ----------
function mulberry32(a){return function(){a|=0;a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296;};}
function hash2(i,j){let h=Math.imul(i,374761393)+Math.imul(j,668265263)|0;h=Math.imul(h^(h>>>13),1274126177);h=h^(h>>>16);return (h>>>0)/4294967295;}
function vnoise(x,y){const xi=Math.floor(x),yi=Math.floor(y);const xf=x-xi,yf=y-yi;
  const u=xf*xf*(3-2*xf),v=yf*yf*(3-2*yf);
  const a=hash2(xi,yi),b=hash2(xi+1,yi),c=hash2(xi,yi+1),d=hash2(xi+1,yi+1);
  return a+(b-a)*u+(c-a)*v+(a-b-c+d)*u*v;}
function fbm(x,y){let s=0,amp=0.5,f=1;for(let k=0;k<5;k++){s+=amp*vnoise(x*f,y*f);f*=2.03;amp*=0.5;}return s/0.96875;}
const smooth=(a,b,x)=>{const t=Math.min(1,Math.max(0,(x-a)/(b-a)));return t*t*(3-2*t);};
const lerp=(a,b,t)=>a+(b-a)*t;

function terrainH(x,z){
  const r=Math.hypot(x,z), a=Math.atan2(z,x);
  const n=fbm(x*0.04+10,z*0.04+3);
  let h=30/(1+Math.pow(r/19,2.3));
  h-=8*Math.exp(-Math.pow(r/4.2,2));
  h+=1.6*Math.exp(-Math.pow((r-5)/2,2));
  const gully=Math.sin(a*11+n*6+r*0.05);
  h+=gully*1.0*Math.min(1,r/8)*Math.exp(-r/45);
  h+=(n-0.5)*7*Math.min(1,r/15);
  h+=(fbm(x*0.15+5,z*0.15+7)-0.5)*1.5;
  h+=10*(fbm(x*0.012+30,z*0.012+40)-0.45)*smooth(60,160,r);
  return h;
}
const VY = terrainH(0,0)+0.6;

// ---------- renderer / scene ----------
const renderer=new THREE.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});
renderer.setPixelRatio(1);
renderer.setSize(W,Hh,false);
renderer.toneMapping=THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure=1.05;
renderer.outputColorSpace=THREE.SRGBColorSpace;
document.getElementById('wrap').prepend(renderer.domElement);

const scene=new THREE.Scene();
scene.fog=new THREE.Fog(new THREE.Color(0.22,0.12,0.16),110,420);
const camera=new THREE.PerspectiveCamera(55,W/Hh,0.5,2000);

// sky
const skyMat=new THREE.ShaderMaterial({side:THREE.BackSide,depthWrite:false,fog:false,
  uniforms:{sunDir:{value:new THREE.Vector3(-0.75,0.06,-0.65).normalize()}},
  vertexShader:`varying vec3 vDir;void main(){vDir=normalize(position);vec4 p=projectionMatrix*modelViewMatrix*vec4(position,1.);gl_Position=p.xyww;}`,
  fragmentShader:`varying vec3 vDir;uniform vec3 sunDir;
  void main(){float y=vDir.y;
    vec3 hor=vec3(1.0,0.36,0.12);vec3 mid=vec3(0.42,0.12,0.22);vec3 top=vec3(0.03,0.03,0.10);
    vec3 c=mix(hor,mid,smoothstep(-0.02,0.18,y));c=mix(c,top,smoothstep(0.15,0.65,y));
    c=mix(c,vec3(0.18,0.07,0.09),smoothstep(0.0,-0.15,y));
    float s=max(dot(normalize(vDir),sunDir),0.);
    c+=vec3(1.0,0.45,0.15)*pow(s,12.)*0.9+vec3(1.0,0.75,0.4)*pow(s,300.)*2.0;
    gl_FragColor=vec4(c,1.);
    #include <tonemapping_fragment>
    #include <colorspace_fragment>
  }`});
const sky=new THREE.Mesh(new THREE.SphereGeometry(1500,48,24),skyMat);
sky.renderOrder=-10;scene.add(sky);

// lights
scene.add(new THREE.HemisphereLight(0x7a6aa0,0x1a0c08,0.55));
const sun=new THREE.DirectionalLight(0xff8a55,1.5);sun.position.set(-110,25,-90);scene.add(sun);
const rim=new THREE.DirectionalLight(0x8090ff,0.25);rim.position.set(80,60,100);scene.add(rim);
const craterLight=new THREE.PointLight(0xff6420,1000,0,2);craterLight.position.set(0,VY+3,0);scene.add(craterLight);

// ---------- terrain ----------
const SEG=300,SIZE=520;
const nV=(SEG+1)*(SEG+1);
const pos=new Float32Array(nV*3),col=new Float32Array(nV*3);
const aCr=new Float32Array(nV),aFl=new Float32Array(nV),aR=new Float32Array(nV);
const chAngles=[1.25,1.9,2.55,0.55,-0.4,3.3];
for(let j=0,k=0;j<=SEG;j++){for(let i=0;i<=SEG;i++,k++){
  const x=(i/SEG-0.5)*SIZE,z=(j/SEG-0.5)*SIZE;const y=terrainH(x,z);
  pos[k*3]=x;pos[k*3+1]=y;pos[k*3+2]=z;
  const r=Math.hypot(x,z),a=Math.atan2(z,x);
  const nn=fbm(x*0.08+2,z*0.08+9);
  let c0=[0.075,0.062,0.058];
  const ash=smooth(40,8,r)*0.6;
  const c1=[0.16,0.14,0.135];
  const v=0.7+0.6*nn;
  col[k*3]=lerp(c0[0],c1[0],ash)*v;col[k*3+1]=lerp(c0[1],c1[1],ash)*v;col[k*3+2]=lerp(c0[2],c1[2],ash)*v;
  aCr[k]=Math.exp(-Math.pow(r/5.2,2));
  let m=0;
  for(const ca of chAngles){
    let d=a-(ca+Math.sin(r*0.22+ca*3)*0.12+ (fbm(r*0.1,ca*7)-0.5)*0.3);
    d=Math.atan2(Math.sin(d),Math.cos(d));
    const lat=Math.abs(d)*r;const w=0.7+r*0.035;
    m=Math.max(m,Math.exp(-Math.pow(lat/w,2)));
  }
  aFl[k]=m*smooth(3.5,6,r)*smooth(45,30,r);
  aR[k]=r;
}}
const idx=[];
for(let j=0;j<SEG;j++)for(let i=0;i<SEG;i++){const a=j*(SEG+1)+i,b=a+1,c=a+SEG+1,d=c+1;idx.push(a,c,b,b,c,d);}
const tGeo=new THREE.BufferGeometry();
tGeo.setAttribute('position',new THREE.BufferAttribute(pos,3));
tGeo.setAttribute('color',new THREE.BufferAttribute(col,3));
tGeo.setIndex(idx);tGeo.computeVertexNormals();
const terrain=new THREE.Mesh(tGeo,new THREE.MeshStandardMaterial({vertexColors:true,roughness:0.95,metalness:0}));
scene.add(terrain);

// glow overlay (crater + lava channels)
const gGeo=new THREE.BufferGeometry();
gGeo.setAttribute('position',tGeo.attributes.position);
gGeo.setAttribute('normal',tGeo.attributes.normal);
gGeo.setAttribute('aCr',new THREE.BufferAttribute(aCr,1));
gGeo.setAttribute('aFl',new THREE.BufferAttribute(aFl,1));
gGeo.setAttribute('aR',new THREE.BufferAttribute(aR,1));
gGeo.setIndex(idx);
const glowMat=new THREE.ShaderMaterial({transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,
  polygonOffset:true,polygonOffsetFactor:-2,polygonOffsetUnits:-2,
  uniforms:{uCrater:{value:0.5},uFlowLen:{value:3},uTime:{value:0}},
  vertexShader:`attribute float aCr;attribute float aFl;attribute float aR;varying float vCr;varying float vFl;varying float vR;varying vec3 vW;
  void main(){vCr=aCr;vFl=aFl;vR=aR;vec3 p=position+normal*0.06;vW=p;gl_Position=projectionMatrix*modelViewMatrix*vec4(p,1.);}`,
  fragmentShader:`uniform float uCrater;uniform float uFlowLen;uniform float uTime;varying float vCr;varying float vFl;varying float vR;varying vec3 vW;
  float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
  float n2(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
  void main(){
    float cr=vCr*uCrater;
    float front=smoothstep(uFlowLen,uFlowLen-4.,vR);
    float crust=n2(vW.xz*1.3+vec2(0.,-uTime*0.6));
    float pulse=0.7+0.3*sin(vR*0.9-uTime*4.);
    float fl=vFl*front*pulse*(0.35+0.9*smoothstep(0.35,0.75,crust));
    float e=cr*1.4+fl*1.6;
    vec3 c=mix(vec3(0.9,0.12,0.01),vec3(1.0,0.55,0.12),clamp(e*0.6,0.,1.));
    c=mix(c,vec3(1.0,0.9,0.55),smoothstep(1.2,2.4,e));
    gl_FragColor=vec4(c*e,1.);
    #include <tonemapping_fragment>
    #include <colorspace_fragment>
  }`});
const glowMesh=new THREE.Mesh(gGeo,glowMat);glowMesh.renderOrder=1;scene.add(glowMesh);

// crater halo sprite
function radialTex(stops){const c=document.createElement('canvas');c.width=c.height=256;const g=c.getContext('2d');
  const gr=g.createRadialGradient(128,128,0,128,128,128);for(const s of stops)gr.addColorStop(s[0],s[1]);
  g.fillStyle=gr;g.fillRect(0,0,256,256);const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;return t;}
const haloTex=radialTex([[0,'rgba(255,220,150,1)'],[0.15,'rgba(255,140,50,0.8)'],[0.45,'rgba(200,50,10,0.25)'],[1,'rgba(0,0,0,0)']]);
const halo=new THREE.Sprite(new THREE.SpriteMaterial({map:haloTex,blending:THREE.AdditiveBlending,depthWrite:false,transparent:true,fog:false}));
halo.position.set(0,VY+1.5,0);halo.renderOrder=4;scene.add(halo);
const halo2=new THREE.Sprite(new THREE.SpriteMaterial({map:haloTex,blending:THREE.AdditiveBlending,depthWrite:false,transparent:true,fog:false,opacity:0.35}));
halo2.position.set(0,VY+4,0);halo2.renderOrder=4;scene.add(halo2);

// ---------- instanced billboard builder ----------
function makeInstanced(n,attrs){
  const base=new THREE.PlaneGeometry(2,2);
  const g=new THREE.InstancedBufferGeometry();
  g.index=base.index;g.setAttribute('position',base.attributes.position);
  const out={};
  for(const [name,size] of attrs){const arr=new Float32Array(n*size);const at=new THREE.InstancedBufferAttribute(arr,size);at.setUsage(THREE.DynamicDrawUsage);g.setAttribute(name,at);out[name]=at;}
  g.instanceCount=n;return {geo:g,attr:out};
}

// ---------- lava particles ----------
const G=-12;
const NL=1900;
const lava=[];
{
  const rnd=mulberry32(1234);
  for(let i=0;i<NL;i++){
    let t0;
    if(i<380) t0=1.55+rnd()*0.7;
    else { const u=rnd(); t0=1.6+u*8.4; if(rnd()<0.35){ const bursts=[3.6,5.4,7.2,8.8]; t0=bursts[Math.floor(rnd()*4)]+rnd()*0.5; } }
    const big=i<380?1.25:1;
    const vy=(15+rnd()*19)*big, hs=(1.5+Math.pow(rnd(),1.5)*10)*big, ang=rnd()*Math.PI*2;
    const vx=Math.cos(ang)*hs, vz=Math.sin(ang)*hs;
    const x0=(rnd()-0.5)*2.5, z0=(rnd()-0.5)*2.5, y0=VY-0.5;
    const size=0.22+Math.pow(rnd(),2.2)*0.75;
    // landing
    let tl=8, lx=x0, ly=y0, lz=z0; const dt=1/60;
    for(let s=1;s<600;s++){const tt=s*dt;const x=x0+vx*tt,z=z0+vz*tt,y=y0+vy*tt+0.5*G*tt*tt;
      if(vy+G*tt<0 && y<=terrainH(x,z)+0.15){tl=tt;lx=x;lz=z;ly=terrainH(x,z)+0.2;break;}}
    lava.push({t0,vx,vy,vz,x0,y0,z0,size,tl,lx,ly,lz,cool:1.5+rnd()*2.0});
  }
}
const LI=makeInstanced(NL,[['iPos',3],['iVel',3],['iSize',1],['iTemp',1]]);
const lavaMat=new THREE.ShaderMaterial({transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,
  vertexShader:`attribute vec3 iPos;attribute vec3 iVel;attribute float iSize;attribute float iTemp;varying vec2 vUv;varying float vT;
  void main(){vec4 mv=modelViewMatrix*vec4(iPos,1.);vec3 vv=(modelViewMatrix*vec4(iVel,0.)).xyz;
    float sp=length(vv.xy);vec2 dir=sp>1e-4?vv.xy/sp:vec2(1.,0.);vec2 perp=vec2(-dir.y,dir.x);
    float st=iSize+sp*0.045;mv.xy+=dir*position.x*st+perp*position.y*iSize;
    vUv=position.xy;vT=iTemp;gl_Position=projectionMatrix*mv;}`,
  fragmentShader:`varying vec2 vUv;varying float vT;
  void main(){float d=length(vUv);float a=smoothstep(1.,0.,d);a=a*a;if(vT<=0.001||a<0.002)discard;
    vec3 c=mix(vec3(0.55,0.03,0.0),vec3(1.0,0.32,0.03),smoothstep(0.15,0.55,vT));
    c=mix(c,vec3(1.0,0.88,0.5),smoothstep(0.72,1.0,vT));
    gl_FragColor=vec4(c*a*(0.25+3.0*vT*vT),1.);
    #include <tonemapping_fragment>
    #include <colorspace_fragment>
  }`});
const lavaMesh=new THREE.Mesh(LI.geo,lavaMat);lavaMesh.frustumCulled=false;lavaMesh.renderOrder=3;scene.add(lavaMesh);

// ---------- smoke ----------
const NS=470;
const smoke=[];
{
  const rnd=mulberry32(98765);
  const NPRE=120;
  for(let i=0;i<NS;i++){
    const t0=i<NPRE? -6+(i/NPRE)*7.5 + rnd()*0.05 : 1.5+((i-NPRE)/(NS-NPRE))*8.5+rnd()*0.04;
    const s=t0<1.5?0.35:1+0.7*Math.exp(-(t0-1.5)*1.3);
    smoke.push({t0,s,pre:t0<1.5,rr:0.2+0.8*Math.sqrt(rnd()),th:rnd()*Math.PI*2,sg:rnd()<0.5?-1:1,
      ph:rnd()*6.283,sz:0.7+0.6*rnd(),rot:rnd()*6.283,rs:(rnd()-0.5)*0.9,seed:rnd(),L:t0<1.5?6.5:8.5+rnd()*1.5});
  }
}
const SI=makeInstanced(NS,[['iPos',3],['iSize',1],['iRot',1],['iAlpha',1],['iLit',1],['iSeed',1]]);
const smokeMat=new THREE.ShaderMaterial({transparent:true,depthWrite:false,
  vertexShader:`attribute vec3 iPos;attribute float iSize;attribute float iRot;attribute float iAlpha;attribute float iLit;attribute float iSeed;
  varying vec2 vUv;varying vec2 vScr;varying float vA;varying float vL;varying float vS;
  void main(){vec4 mv=modelViewMatrix*vec4(iPos,1.);float c=cos(iRot),s=sin(iRot);
    vec2 o=mat2(c,s,-s,c)*position.xy;mv.xy+=o*iSize;vUv=position.xy;vScr=o;vA=iAlpha;vL=iLit;vS=iSeed;
    gl_Position=projectionMatrix*mv;}`,
  fragmentShader:`varying vec2 vUv;varying vec2 vScr;varying float vA;varying float vL;varying float vS;
  float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
  float n2(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
  float fb(vec2 p){float s=0.,a=0.5;for(int k=0;k<4;k++){s+=a*n2(p);p*=2.1;a*=0.5;}return s/0.9375;}
  void main(){float d=length(vUv);float n=fb(vUv*1.7+vS*37.);
    float a=smoothstep(1.0,0.2,d+(n-0.5)*0.8)*vA;if(a<0.003)discard;
    float top=vScr.y*0.5+0.5;
    vec3 base=mix(vec3(0.05,0.045,0.05),vec3(0.30,0.21,0.24),clamp(top*0.65+n*0.35,0.,1.));
    vec3 fire=vec3(1.0,0.36,0.07)*1.7;
    float l=vL*(0.5+0.5*(1.-top))*(0.55+0.9*n);
    vec3 c=mix(base,fire,clamp(l,0.,1.))+fire*max(l-1.,0.)*0.6;
    gl_FragColor=vec4(c,a);
    #include <tonemapping_fragment>
    #include <colorspace_fragment>
  }`});
const smokeMesh=new THREE.Mesh(SI.geo,smokeMat);smokeMesh.frustumCulled=false;smokeMesh.renderOrder=2;scene.add(smokeMesh);

// ---------- seek ----------
const tmpV=new THREE.Vector3();
const sortBuf=[];
function flicker(t){return 0.82+0.10*Math.sin(t*13.1)+0.06*Math.sin(t*29.7+1.3)+0.05*Math.sin(t*7.3+0.5);}
function erupt(t){return smooth(1.3,2.3,t);}

function render(t){
  const e=erupt(t), fl=flicker(t);
  // camera push-in
  const u=smooth(0,10,t)*0.85+ (t/10)*0.15;
  camera.position.set(lerp(-4,8,u),lerp(18,27,u),lerp(122,70,u));
  // subtle rumble during eruption
  const sh=e*0.12*(1-u*0.5);
  camera.position.x+=Math.sin(t*37.0)*sh;camera.position.y+=Math.sin(t*41.3+1)*sh;
  camera.lookAt(0,lerp(40,37,u),0);
  camera.updateMatrixWorld();

  craterLight.intensity=(250+4200*e)*fl;
  glowMat.uniforms.uCrater.value=(0.55+1.4*e)*fl;
  glowMat.uniforms.uFlowLen.value=3+Math.max(0,t-1.8)*3.6;
  glowMat.uniforms.uTime.value=t;
  const hs=(9+16*e)*fl;halo.scale.set(hs,hs,1);halo.material.opacity=0.6+0.4*e;
  const hs2=(20+45*e)*fl;halo2.scale.set(hs2,hs2,1);

  // lava
  const P=LI.attr.iPos.array,V=LI.attr.iVel.array,S=LI.attr.iSize.array,T=LI.attr.iTemp.array;
  for(let i=0;i<NL;i++){const p=lava[i];const a=t-p.t0;
    if(a<0){S[i]=0;T[i]=0;P[i*3]=0;P[i*3+1]=-100;P[i*3+2]=0;V[i*3]=V[i*3+1]=V[i*3+2]=0;continue;}
    if(a<p.tl){P[i*3]=p.x0+p.vx*a;P[i*3+1]=p.y0+p.vy*a+0.5*G*a*a;P[i*3+2]=p.z0+p.vz*a;
      V[i*3]=p.vx;V[i*3+1]=p.vy+G*a;V[i*3+2]=p.vz;S[i]=p.size;T[i]=1-0.3*(a/p.tl);}
    else{const c=(a-p.tl)/p.cool;
      if(c>1){S[i]=0;T[i]=0;continue;}
      P[i*3]=p.lx;P[i*3+1]=p.ly;P[i*3+2]=p.lz;V[i*3]=V[i*3+1]=V[i*3+2]=0;
      S[i]=p.size*(1-0.3*c);T[i]=0.68*(1-c)*(1-c*0.3);}
  }
  for(const k in LI.attr)LI.attr[k].needsUpdate=true;

  // smoke
  sortBuf.length=0;
  const cp=camera.position;
  for(let i=0;i<NS;i++){const p=smoke[i];const a=t-p.t0;
    if(a<0||a>p.L){continue;}
    const rise=26*p.s*(1-Math.exp(-a/2.0))+3.6*a;
    const y=VY+rise;
    const rad=(0.8+a*1.25*p.s)*p.rr+Math.sin(a*1.15+p.ph)*1.3;
    const ang=p.th+a*0.38*p.sg;
    const x=Math.cos(ang)*rad+0.17*a*a, z=Math.sin(ang)*rad;
    const size=(2.4+a*2.3)*p.sz*(0.6+0.4*Math.min(p.s,1.4));
    let alpha=smooth(0,0.7,a)*(1-smooth(p.L*0.55,p.L,a))*(p.pre?0.32:0.62);
    const litBase=p.pre?0.35*(1-e*0.3):(0.35+0.9*e);
    const lit=litBase*fl*Math.exp(-Math.max(0,y-VY-2)/11)*1.25;
    const dx=x-cp.x,dy=y-cp.y,dz=z-cp.z;
    sortBuf.push({d:dx*dx+dy*dy+dz*dz,x,y,z,size,rot:p.rot+a*p.rs,alpha,lit,seed:p.seed,i});
  }
  sortBuf.sort((A,B)=>(B.d-A.d)||(A.i-B.i));
  const sp=SI.attr.iPos.array,ss=SI.attr.iSize.array,sr=SI.attr.iRot.array,sa=SI.attr.iAlpha.array,sl=SI.attr.iLit.array,sd=SI.attr.iSeed.array;
  for(let k=0;k<NS;k++){
    if(k<sortBuf.length){const q=sortBuf[k];sp[k*3]=q.x;sp[k*3+1]=q.y;sp[k*3+2]=q.z;ss[k]=q.size;sr[k]=q.rot;sa[k]=q.alpha;sl[k]=q.lit;sd[k]=q.seed;}
    else{sp[k*3]=0;sp[k*3+1]=-200;sp[k*3+2]=0;ss[k]=0;sa[k]=0;sl[k]=0;sd[k]=0;}
  }
  for(const k in SI.attr)SI.attr[k].needsUpdate=true;

  renderer.render(scene,camera);
}

window.seek=async(t)=>{t=Math.max(0,Math.min(window.DUR,Number(t)||0));render(t);};

(async()=>{
  try{ if(document.fonts&&document.fonts.ready) await document.fonts.ready; }catch(e){}
  render(0);
  await new Promise(r=>setTimeout(r,50));
  render(0);
  window.READY=true;
})();
</script>
</body>
</html>
```