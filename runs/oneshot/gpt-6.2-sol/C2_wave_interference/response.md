```html
<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>08 — 双波源干涉</title>
<style>
:root{color-scheme:dark;--paper:#eaf4ee;--muted:#8fa9a2;--mint:#95f1dc;--warm:#ff8c7a;--rule:#28413d}
*{box-sizing:border-box}
html,body{width:1080px;height:1440px;margin:0;overflow:hidden;background:#0a1415}
body{font-family:"Noto Sans CJK SC","PingFang SC","Microsoft YaHei",sans-serif;color:var(--paper)}
#page{position:relative;width:1080px;height:1440px;background:radial-gradient(ellipse at 78% 28%,#142b2a 0%,#0a1415 64%)}
.mono{font-family:"SFMono-Regular",Consolas,"Liberation Mono",monospace;font-variant-numeric:tabular-nums}
header{position:absolute;left:48px;right:48px;top:43px}
.eyebrow{display:flex;align-items:center;gap:12px;font-size:20px;font-weight:650;letter-spacing:2px;color:#b4ccc3}
.eyebrow::before{content:"";width:9px;height:9px;background:var(--mint);display:block}
.index{position:absolute;right:0;top:2px;text-align:right;color:#829e97;font-size:12px;letter-spacing:3px;line-height:1.8}
h1{font-size:91px;letter-spacing:.045em;line-height:1.16;margin:20px 0 11px;font-weight:850}
.subtitle{font-size:27px;letter-spacing:2px;color:#c0d1cc}
.subtitle strong{color:var(--warm);font-weight:750}
#plot{position:absolute;top:289px;left:48px;width:984px;height:853px;overflow:hidden;isolation:isolate;background:#091d23;box-shadow:0 16px 55px #0005,inset 0 0 0 1px #41625a}
#plot canvas,#guides,.veil{position:absolute;inset:0;display:block;width:100%;height:100%}
.veil{pointer-events:none;background:linear-gradient(180deg,#071519d4 0%,transparent 16%,transparent 84%,#071519df 100%);box-shadow:inset 0 0 0 1px #739f9259}
.plotTop{position:absolute;top:24px;left:25px;right:25px;display:flex;justify-content:space-between;align-items:flex-start}
.field{font-size:18px;letter-spacing:2px;font-weight:650}
.field span{display:block;color:#9cbdb6;font-size:11px;letter-spacing:2px;margin-top:5px}
.params{font-size:14px;color:#bbd9d1;letter-spacing:.8px;padding:8px 10px;border:1px solid #70998c64;background:#0b2327b0}
.tick{position:absolute;width:12px;height:12px;border-color:#9ec3b8;border-style:solid}
.tl{left:0;top:0;border-width:2px 0 0 2px}.tr{right:0;top:0;border-width:2px 2px 0 0}
.bl{left:0;bottom:0;border-width:0 0 2px 2px}.br{right:0;bottom:0;border-width:0 2px 2px 0}
.source{position:absolute;width:1px;height:1px;color:var(--mint)}
.source.b{color:#ffc09b}
.source .ring{position:absolute;left:0;top:0;width:24px;height:24px;border:1px solid currentColor;border-radius:50%;transform:translate(-50%,-50%)}
.source .dot{position:absolute;left:0;top:0;width:9px;height:9px;border-radius:50%;background:currentColor;transform:translate(-50%,-50%);box-shadow:0 0 15px currentColor}
.source .tag{position:absolute;left:0;top:-22px;transform:translate(-50%,-100%);white-space:nowrap;padding:5px 9px;border:1px solid currentColor;background:#0a1a20e8;font:700 13px/1 Consolas,monospace;letter-spacing:1px}
.plotBottom{position:absolute;left:25px;right:25px;bottom:22px;display:flex;align-items:center;justify-content:space-between;gap:20px}
.state{display:flex;align-items:center;gap:11px;font-size:19px;font-weight:650;letter-spacing:1px}
.state span:first-child{color:var(--mint);font-size:13px;border:1px solid #80bead85;padding:5px 7px}
#clock{font-size:18px;letter-spacing:1px;color:#d1e9e1}
.guideLabel{position:absolute;font-size:15px;font-weight:700;letter-spacing:1px;border:1px solid currentColor;padding:5px 9px;background:#0b1c23e8;white-space:nowrap}
#antiLabel{color:var(--mint);transform:translate(calc(-100% + 8px),0)}
#nodeLabel{color:#ffb09f;transform:translate(-8px,0)}
footer{position:absolute;top:1167px;left:48px;right:48px}
.cards{display:grid;grid-template-columns:1fr 1fr;gap:18px}
.card{height:94px;border-top:1px solid #44645d;background:#122321a0;display:flex;align-items:center;gap:15px;padding:0 17px}
.swatch{width:29px;border-top:2px dashed currentColor;flex:none;color:var(--mint)}
.card:nth-child(2) .swatch{color:#ffb09f}
.card b{display:block;font-size:20px;letter-spacing:1.5px;margin-bottom:3px}
.card small{font-size:15px;color:#a7bdb6;letter-spacing:.5px}
.card .eq{margin-left:auto;color:#bfd6cf;text-align:right;font-size:17px;white-space:nowrap}
.timeline{margin-top:25px}
.rail{position:relative;height:3px;background:#2f4743}
#fill{position:absolute;inset:0 auto 0 0;background:#8fe9d3}
#head{position:absolute;top:50%;width:9px;height:9px;border-radius:50%;background:#e8fff7;transform:translate(-50%,-50%);box-shadow:0 0 11px #9cf7d6}
.timeMarks{position:relative;height:56px;color:#9cb6af;font-size:12px;letter-spacing:.6px}
.mark{position:absolute;top:0;display:flex;flex-direction:column;gap:7px;white-space:nowrap}
.mark::before{content:"";width:1px;height:8px;background:#668b81}
.mark.end{right:0;align-items:flex-end}
</style>
<script type="importmap">{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js","three/addons/":"https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/"}}</script>
</head>
<body>
<main id="page">
<header>
  <div class="eyebrow">08 — 测试 · 物理仿真</div>
  <div class="index mono">WAVE LAB<br>FIELD STUDY / 08</div>
  <h1>双波源干涉</h1>
  <div class="subtitle">峰峰相遇<strong>加强</strong>，峰谷相遇<strong>抵消</strong></div>
</header>
<section id="plot" aria-label="双点波源的三维水面">
  <div class="veil"></div>
  <svg id="guides" viewBox="0 0 984 853" aria-hidden="true">
    <path id="antiLine" fill="none" stroke="#a0ffe7" stroke-width="1.6" stroke-dasharray="3 7" stroke-linecap="round"/>
    <path id="nodeLine" fill="none" stroke="#ffc0ad" stroke-width="1.6" stroke-dasharray="3 7" stroke-linecap="round"/>
  </svg>
  <div id="antiLabel" class="guideLabel">加强带</div>
  <div id="nodeLabel" class="guideLabel">抵消带</div>
  <div class="plotTop">
    <div class="field">三维水面<span class="mono">SURFACE FIELD</span></div>
    <div class="params mono">同频 · 同相　/　T = 0.80 s</div>
  </div>
  <div id="sa" class="source"><i class="ring"></i><i class="dot"></i><span class="tag">A</span></div>
  <div id="sb" class="source b"><i class="ring"></i><i class="dot"></i><span class="tag">B</span></div>
  <div class="plotBottom"><div class="state"><span id="stageNo" class="mono"></span><span id="stageText"></span></div><div id="clock" class="mono"></div></div>
  <i class="tick tl"></i><i class="tick tr"></i><i class="tick bl"></i><i class="tick br"></i>
</section>
<footer>
  <div class="cards">
    <div class="card"><i class="swatch"></i><div><b>加强带</b><small>同相叠加，振幅增大</small></div><span class="eq mono">Δr = mλ</span></div>
    <div class="card"><i class="swatch"></i><div><b>抵消带</b><small>反相叠加，水面近乎平静</small></div><span class="eq mono">Δr = (m + ½)λ</span></div>
  </div>
  <div class="timeline mono">
    <div class="rail"><div id="fill"></div><div id="head"></div></div>
    <div class="timeMarks">
      <div class="mark" style="left:0"><span>0 s</span></div>
      <div class="mark" style="left:4.5%"><span>0.45 s · A 启动</span></div>
      <div class="mark" style="left:20.5%"><span>2.05 s · B 启动</span></div>
      <div class="mark end"><span>10 s</span></div>
    </div>
  </div>
</footer>
</main>
<script type="module">
import * as THREE from 'three';

window.DUR = 10;
window.READY = false;
const W=984,H=853, speed=2.24, period=.8, lambda=speed*period;
const sx=2.37, sz=-1.8, ta=.45, tb=2.05, amp=.177;
const dom=id=>document.getElementById(id);
const renderer=new THREE.WebGLRenderer({antialias:true,alpha:false,powerPreference:'high-performance'});
renderer.setPixelRatio(1);
renderer.setSize(W,H,false);
renderer.setClearColor(0x0a1f25,1);
dom('plot').prepend(renderer.domElement);
const scene=new THREE.Scene();
const width=15.65, height=width*H/W;
const camera=new THREE.OrthographicCamera(-width/2,width/2,height/2,-height/2,.1,100);
camera.position.set(0,13.8,13.85);
camera.lookAt(0,0,.15);
camera.updateMatrixWorld();

const uniforms={
  uTime:{value:0},
  uA:{value:new THREE.Vector2(-sx,sz)},
  uB:{value:new THREE.Vector2(sx,sz)},
  uStarts:{value:new THREE.Vector2(ta,tb)},
  uSpeed:{value:speed},
  uK:{value:Math.PI*2/lambda},
  uAmp:{value:amp}
};
const surface=new THREE.ShaderMaterial({
  uniforms,
  vertexShader:`
    uniform float uTime,uSpeed,uK,uAmp;
    uniform vec2 uA,uB,uStarts;
    varying vec3 vWorld;
    varying vec2 vSlope;
    varying float vEnergy;
    vec3 wave(vec2 p,vec2 center,float start,out float amount){
      vec2 d=p-center;
      float r=sqrt(dot(d,d)+0.0025);
      float travel=uSpeed*(uTime-start);
      float s=travel-r;
      float q=clamp(s/1.24,0.0,1.0);
      float env=q*q*(3.0-2.0*q);
      float envR=-6.0*q*(1.0-q)/1.24;
      float fall=1.0/sqrt(1.0+0.115*r);
      float fallR=-0.0575*fall*fall*fall;
      float ph=uK*(r-travel);
      float c=cos(ph), sn=sin(ph);
      float dr=uAmp*((envR*fall+env*fallR)*c-env*fall*uK*sn);
      amount=env;
      return vec3(uAmp*fall*env*c,dr*d/r);
    }
    void main(){
      vec3 p=position;
      float e1,e2;
      vec3 w=wave(p.xz,uA,uStarts.x,e1)+wave(p.xz,uB,uStarts.y,e2);
      p.y+=w.x;
      vWorld=p;
      vSlope=w.yz;
      vEnergy=max(e1,e2);
      gl_Position=projectionMatrix*modelViewMatrix*vec4(p,1.0);
    }
  `,
  fragmentShader:`
    varying vec3 vWorld;
    varying vec2 vSlope;
    varying float vEnergy;
    float softbox(vec3 r,vec3 d,vec3 ax,float w,float h){
      vec3 ay=normalize(cross(d,ax));
      ax=normalize(cross(ay,d));
      float x=dot(r,ax)/w;
      float y=dot(r,ay)/h;
      return exp(-x*x-y*y)*smoothstep(0.0,0.72,dot(r,d));
    }
    void main(){
      vec2 p=vWorld.xz;
      vec2 grain=vec2(sin(dot(p,vec2(18.0,12.0))),cos(dot(p,vec2(13.0,-19.0))))*0.010;
      vec3 n=normalize(vec3(-vSlope.x-grain.x,1.0,-vSlope.y-grain.y));
      vec3 v=normalize(vec3(0.0,0.710,0.704));
      vec3 r=reflect(-v,n);
      vec3 key=normalize(vec3(-0.51,0.80,-0.33));
      float fres=pow(1.0-max(dot(n,v),0.0),3.3);
      float ndl=max(dot(n,key),0.0);
      float sky=smoothstep(-.08,.95,r.y);
      float soft=softbox(r,key,vec3(1.,.1,0.),.55,.23);
      float bright=softbox(r,key,vec3(1.,.1,0.),.29,.067);
      float rim=softbox(r,normalize(vec3(.65,.65,.27)),vec3(1.,.3,0.),.44,.14);
      float center=exp(-dot(p*vec2(.102,.071),p*vec2(.102,.071)));
      vec3 deep=mix(vec3(.019,.087,.115),vec3(.038,.205,.233),center);
      float through=clamp(.60+vWorld.y*1.75,.04,1.25);
      vec3 col=deep*(.55+.49*ndl)+vec3(.026,.111,.106)*through;
      col+=vec3(.13,.28,.28)*sky*(.18+.39*fres);
      col+=vec3(.29,.57,.54)*soft*.40+vec3(.68,.85,.77)*bright*.58;
      col+=vec3(.14,.46,.56)*rim*.46;
      col+=vec3(.17,.36,.34)*fres*.59;
      float crest=smoothstep(.018,.33,vWorld.y);
      col+=vec3(.07,.24,.22)*crest;
      float broad=sin(p.x*.54+p.y*.34)*cos(p.y*.72-p.x*.29);
      col+=vec3(.013,.030,.028)*broad*(1.0-.62*vEnergy);
      float edge=length(p*vec2(.083,.061));
      col*=1.0-.30*smoothstep(.48,1.18,edge);
      col+=(fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))-.5)*.008;
      gl_FragColor=vec4(col,1.);
    }
  `
});
const geometry=new THREE.PlaneGeometry(29,32,300,330);
geometry.rotateX(-Math.PI/2);
scene.add(new THREE.Mesh(geometry,surface));

const vec=new THREE.Vector3();
function project(x,y,z){
  vec.set(x,y,z).project(camera);
  return [(vec.x+1)*W/2,(1-vec.y)*H/2];
}
function smooth(a,b,x){
  let u=Math.max(0,Math.min(1,(x-a)/(b-a)));
  return u*u*(3-2*u);
}
function waveHeight(x,z,t,x0,start){
  const r=Math.sqrt((x-x0)**2+(z-sz)**2+.0025);
  const s=speed*(t-start)-r;
  return amp*smooth(0,1.24,s)*Math.cos(2*Math.PI*(r-speed*(t-start))/lambda)/Math.sqrt(1+.115*r);
}
function yAt(x,z,t){
  return waveHeight(x,z,t,-sx,ta)+waveHeight(x,z,t,sx,tb);
}
function markSource(el,x,start,t){
  const gain=smooth(start,start+.42,t);
  const y=yAt(x,sz,t)+.08;
  const [u,v]=project(x,y,sz);
  el.style.left=u+'px';
  el.style.top=v+'px';
  el.style.opacity=.35+.65*gain;
  const ring=el.querySelector('.ring');
  const pulse=.5+.5*Math.cos((t-start)*2*Math.PI/period);
  ring.style.transform=`translate(-50%,-50%) scale(${1+gain*pulse*.44})`;
  ring.style.opacity=.45+.42*gain*(1-pulse);
}
const a=lambda/4, b=Math.sqrt(sx*sx-a*a);
function bandX(z,node){return node?a*Math.sqrt(1+((z-sz)/b)**2):0;}
function drawBand(line,label,node,t,alpha){
  const z0=.43, z1=6.05;
  let d='';
  for(let i=0;i<=80;i++){
    const z=z0+(z1-z0)*i/80;
    const x=bandX(z,node);
    const [u,v]=project(x,yAt(x,z,t)+.045,z);
    d+=(i?'L':'M')+u.toFixed(2)+' '+v.toFixed(2);
  }
  line.setAttribute('d',d);
  line.style.opacity=alpha*.86;
  const x=bandX(z1,node);
  const [u,v]=project(x,yAt(x,z1,t)+.045,z1);
  label.style.left=u+'px';
  label.style.top=(v+7)+'px';
  label.style.opacity=alpha;
}
const stages=[
  ['00','平静水面'],
  ['01','波源 A · 圆形波纹向外扩散'],
  ['02','波源 B · 两组波纹相遇'],
  ['03','两列波持续叠加 · 加强带与抵消带形成']
];
window.seek=async(t)=>{
  t=Math.max(0,Math.min(window.DUR,Number(t)||0));
  uniforms.uTime.value=t;
  markSource(dom('sa'),-sx,ta,t);
  markSource(dom('sb'), sx,tb,t);
  const show=smooth(6.65,7.5,t);
  drawBand(dom('antiLine'),dom('antiLabel'),false,t,show);
  drawBand(dom('nodeLine'),dom('nodeLabel'),true,t,show);
  const stage=stages[t<ta?0:t<tb?1:t<4.4?2:3];
  dom('stageNo').textContent=stage[0];
  dom('stageText').textContent=stage[1];
  dom('clock').textContent=t.toFixed(2).padStart(5,'0')+' s';
  dom('fill').style.width=10*t+'%';
  dom('head').style.left=10*t+'%';
  renderer.render(scene,camera);
};
await document.fonts.ready;
await window.seek(0);
window.READY=true;
</script>
</body>
</html>
```