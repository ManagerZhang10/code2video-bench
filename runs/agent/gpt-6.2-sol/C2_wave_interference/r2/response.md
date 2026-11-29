```html
<!doctype html>
<!-- 改动：让两组圆波更早显现，用等振幅叠加形成清晰的节线，并加入同标尺的实时水位对照。 -->
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>08 — 双波源干涉</title>
<style>
:root{color-scheme:dark;--ink:#eef7f2;--muted:#a4bdb6;--mint:#9df8df;--coral:#ff9d8b;--panel:#112522}
*{box-sizing:border-box}
html,body{width:1080px;height:1440px;margin:0;overflow:hidden;background:#0a1516}
body{font-family:"Noto Sans CJK SC","PingFang SC","Microsoft YaHei",sans-serif;color:var(--ink)}
main{position:relative;width:1080px;height:1440px;background:radial-gradient(ellipse at 80% 25%,#162c2b 0%,#0a1516 67%)}
.mono{font-family:"SFMono-Regular",Consolas,"Liberation Mono",monospace;font-variant-numeric:tabular-nums}
header{position:absolute;left:48px;right:48px;top:44px}
.eyebrow{display:flex;align-items:center;gap:13px;color:#bdd1ca;font-size:20px;font-weight:650;letter-spacing:2px}
.eyebrow::before{content:"";display:block;width:9px;height:9px;background:var(--mint)}
.index{position:absolute;right:0;top:1px;text-align:right;color:var(--muted);font-size:13px;letter-spacing:2.6px;line-height:1.75}
h1{margin:18px 0 10px;font-size:92px;font-weight:850;letter-spacing:.046em;line-height:1.18}
.subtitle{color:#cadbd5;font-size:27px;letter-spacing:2px}
.subtitle strong{color:var(--coral)}
#plot{position:absolute;top:283px;left:48px;width:984px;height:844px;overflow:hidden;isolation:isolate;background:#112c33;box-shadow:0 18px 56px #0005}
#plot canvas,.shade,#guides{position:absolute;inset:0;display:block;width:100%;height:100%}
.shade{background:linear-gradient(180deg,#071619df 0%,#07161900 16%,#07161900 85%,#071619f0 100%);box-shadow:inset 0 0 0 1px #93c3b160}
.plotTop,.plotBottom{position:absolute;left:25px;right:25px;display:flex;justify-content:space-between}
.plotTop{top:23px;align-items:flex-start}
.plotBottom{bottom:22px;align-items:center}
.field{font-size:19px;font-weight:700;letter-spacing:2px}
.field small{display:block;margin-top:5px;color:#a9c8c1;font-size:11px;letter-spacing:2px}
.params{border:1px solid #85af9e72;background:#0b2329e6;padding:8px 11px;color:#c5e1da;font-size:14px;letter-spacing:.65px}
.corner{position:absolute;width:12px;height:12px;border-color:#a7cabd;border-style:solid}
.tl{left:0;top:0;border-width:2px 0 0 2px}.tr{right:0;top:0;border-width:2px 2px 0 0}
.bl{left:0;bottom:0;border-width:0 0 2px 2px}.br{right:0;bottom:0;border-width:0 2px 2px 0}
.source{position:absolute;width:0;height:0;color:var(--mint)}
.source.b{color:#ffca9e}
.source .ring,.source .dot{position:absolute;left:0;top:0;border-radius:50%;transform:translate(-50%,-50%)}
.source .ring{width:25px;height:25px;border:1.5px solid currentColor;background:#122a3060}
.source .dot{width:8px;height:8px;background:currentColor;box-shadow:0 0 12px currentColor}
.source .tag{position:absolute;top:-23px;transform:translate(-50%,-100%);font:700 16px/1 Consolas,monospace;padding:5px 9px;border:1px solid currentColor;background:#09191feb}
.state{display:flex;align-items:center;gap:12px;font-size:20px;font-weight:650;letter-spacing:1px}
#stageNo{padding:4px 7px;border:1px solid #8ddbc58e;color:var(--mint);font-size:14px}
#clock{font-size:19px;letter-spacing:1px;color:#d9eee7}
.band{position:absolute;padding:6px 10px;border:1px solid currentColor;background:#09191fed;white-space:nowrap;font-size:17px;font-weight:700;letter-spacing:1px}
#antiLabel{color:var(--mint);transform:translateX(-94%)}
#nodeLabel{color:var(--coral);transform:translateX(-6%)}
footer{position:absolute;left:48px;right:48px;top:1149px}
.readout{display:flex;justify-content:space-between;align-items:center;color:#b2c9c1;font-size:15px;letter-spacing:1.6px;margin-bottom:10px}
.readout .mono{font-size:12px;color:#a1bdb4;letter-spacing:1px}
.cards{display:grid;grid-template-columns:1fr 1fr;gap:16px}
.card{--accent:var(--mint);position:relative;display:flex;justify-content:space-between;align-items:center;height:107px;padding:0 15px 0 17px;border:1px solid #405d54;background:var(--panel)}
.card.node{--accent:var(--coral)}
.card b{display:block;color:var(--accent);font-size:21px;letter-spacing:1px;line-height:1.2}
.card small{display:block;color:#bfd1cb;font-size:14px;margin-top:5px;letter-spacing:.4px}
.card .eq{display:block;color:#a5c1b7;font-size:13px;margin-top:5px}
.trace{display:block;width:163px;height:60px;color:var(--accent)}
.timeline{position:relative;margin-top:21px}
.rail{position:relative;height:3px;background:#39534c}
#fill{position:absolute;inset:0 auto 0 0;background:#9aedd7}
#head{position:absolute;top:50%;width:10px;height:10px;border-radius:50%;background:#edfff7;transform:translate(-50%,-50%);box-shadow:0 0 10px #9cf7d6}
.marks{position:relative;height:45px;color:#a8c1b8;font-size:13px;letter-spacing:.55px}
.mark{position:absolute;top:0;display:flex;flex-direction:column;gap:6px;white-space:nowrap}
.mark::before{content:"";width:1px;height:8px;background:#779a8e}
.mark.end{right:0;align-items:flex-end}
</style>
<script type="importmap">{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js","three/addons/":"https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/"}}</script>
</head>
<body>
<main>
<header>
  <div class="eyebrow">08 — 测试 · 物理仿真</div>
  <div class="index mono">WAVE LAB<br>FIELD STUDY / 08</div>
  <h1>双波源干涉</h1>
  <div class="subtitle">峰峰相遇<strong>加强</strong>，峰谷相遇<strong>抵消</strong></div>
</header>
<section id="plot" aria-label="双点波源的三维水面">
  <div class="shade"></div>
  <svg id="guides" viewBox="0 0 984 844" aria-hidden="true">
    <g id="bands" fill="none" stroke-linecap="round"></g>
    <g id="samples" fill="#0d252a" stroke-width="1.7">
      <path id="leadA" stroke="#9df8df" fill="none"/><circle id="pointA" r="4.5" stroke="#9df8df"/>
      <path id="leadN" stroke="#ff9d8b" fill="none"/><circle id="pointN" r="4.5" stroke="#ff9d8b"/>
    </g>
  </svg>
  <div id="antiLabel" class="band">加强带</div>
  <div id="nodeLabel" class="band">抵消带</div>
  <div class="plotTop">
    <div class="field">三维水面<small class="mono">SURFACE FIELD</small></div>
    <div class="params mono">同频 · 同相　/　周期 0.80 s</div>
  </div>
  <div id="sa" class="source"><i class="ring"></i><i class="dot"></i><span class="tag">A</span></div>
  <div id="sb" class="source b"><i class="ring"></i><i class="dot"></i><span class="tag">B</span></div>
  <div class="plotBottom"><div class="state"><span id="stageNo" class="mono"></span><span id="stageText"></span></div><div id="clock" class="mono"></div></div>
  <i class="corner tl"></i><i class="corner tr"></i><i class="corner bl"></i><i class="corner br"></i>
</section>
<footer>
  <div class="readout"><span id="readTitle">水位对照 · 等待波纹相遇</span><span class="mono">最近 0.80 s / 同一纵轴尺度</span></div>
  <div class="cards">
    <div class="card"><div><b>加强带</b><small>峰更高，谷更深</small><span class="eq mono">Δr = mλ</span></div>
      <svg class="trace" viewBox="0 0 163 60" aria-hidden="true">
        <rect x=".5" y=".5" width="162" height="59" rx="2" fill="#0a1a1a" stroke="#3b5c53"/>
        <path d="M6 30H157 M81 5V55" fill="none" stroke="#46695d" stroke-dasharray="2 4"/>
        <path id="traceA" fill="none" stroke="currentColor" stroke-width="2"/><circle id="endA" cx="156" r="3" fill="currentColor"/>
      </svg>
    </div>
    <div class="card node"><div><b>抵消带</b><small>一峰一谷，水位近乎不变</small><span class="eq mono">Δr = (m + ½)λ</span></div>
      <svg class="trace" viewBox="0 0 163 60" aria-hidden="true">
        <rect x=".5" y=".5" width="162" height="59" rx="2" fill="#0a1a1a" stroke="#3b5c53"/>
        <path d="M6 30H157 M81 5V55" fill="none" stroke="#46695d" stroke-dasharray="2 4"/>
        <path id="traceN" fill="none" stroke="currentColor" stroke-width="2"/><circle id="endN" cx="156" r="3" fill="currentColor"/>
      </svg>
    </div>
  </div>
  <div class="timeline mono">
    <div class="rail"><div id="fill"></div><div id="head"></div></div>
    <div class="marks">
      <div class="mark" style="left:2.2%"><span>0.22 s · A 启动</span></div>
      <div class="mark" style="left:18.2%"><span>1.82 s · B 启动</span></div>
      <div class="mark end"><span>10.00 s</span></div>
    </div>
  </div>
</footer>
</main>
<script type="module">
import * as THREE from 'three';
window.DUR=10;
window.READY=false;
const W=984,H=844, speed=2.24, period=.80, lambda=speed*period, k=2*Math.PI/lambda;
const sx=2.37, sz=-1.8, ta=.22, tb=1.82, amp=.16, front=.62, core=.17;
const el=id=>document.getElementById(id);
const renderer=new THREE.WebGLRenderer({antialias:true,alpha:false,powerPreference:'high-performance'});
renderer.setPixelRatio(1);
renderer.setSize(W,H,false);
renderer.setClearColor(0x132f37);
el('plot').prepend(renderer.domElement);
const scene=new THREE.Scene();
const width=15.65,height=width*H/W;
const camera=new THREE.OrthographicCamera(-width/2,width/2,height/2,-height/2,.1,100);
camera.position.set(0,14.5,15.6);
camera.lookAt(0,0,.18);
camera.updateMatrixWorld();
const U={
  uTime:{value:0},uSpeed:{value:speed},uK:{value:k},uAmp:{value:amp},
  uA:{value:new THREE.Vector2(-sx,sz)},uB:{value:new THREE.Vector2(sx,sz)},
  uStarts:{value:new THREE.Vector2(ta,tb)},uFront:{value:front},uCore:{value:core},
  uView:{value:camera.position.clone().sub(new THREE.Vector3(0,0,.18)).normalize()}
};
const material=new THREE.ShaderMaterial({
  uniforms:U,
  vertexShader:`
    uniform float uTime,uSpeed,uK,uAmp,uFront,uCore;
    uniform vec2 uA,uB,uStarts;
    varying vec3 vP;
    varying vec2 vSlope;
    varying float vOverlap;
    vec3 wave(vec2 p,vec2 source,float start,out float env){
      vec2 d=p-source;
      float r=length(d);
      float rr=r<uCore ? .5*(r*r/uCore+uCore) : r;
      float s=uSpeed*(uTime-start)-rr;
      float q=clamp(s/uFront,0.,1.);
      env=q*q*(3.-2.*q);
      float phase=-uK*s;
      float c=cos(phase);
      float dr=uAmp*(-6.*q*(1.-q)*c/uFront-env*uK*sin(phase));
      return vec3(uAmp*env*c,dr*d/max(r,uCore));
    }
    void main(){
      vec3 p=position;
      float a,b;
      vec3 wa=wave(p.xz,uA,uStarts.x,a);
      vec3 wb=wave(p.xz,uB,uStarts.y,b);
      vec3 w=wa+wb;
      p.y+=w.x;
      vP=p;
      vSlope=w.yz;
      vOverlap=a*b;
      gl_Position=projectionMatrix*modelViewMatrix*vec4(p,1.);
    }`,
  fragmentShader:`
    uniform vec2 uA,uB;
    uniform float uK;
    uniform vec3 uView;
    varying vec3 vP;
    varying vec2 vSlope;
    varying float vOverlap;
    float strip(vec3 r, vec3 l, float w, float h) {
      vec3 tx=normalize(cross(vec3(0.,1.,0.),l));
      vec3 ty=cross(l,tx);
      vec2 q=vec2(dot(r,tx)/w,dot(r,ty)/h);
      return exp(-dot(q,q))*smoothstep(.14,.8,dot(r,l));
    }
    void main(){
      vec2 p=vP.xz;
      vec3 n=normalize(vec3(-vSlope.x,1.,-vSlope.y));
      vec3 r=reflect(-uView,n);
      vec3 key=normalize(vec3(-.48,.79,-.37));
      vec3 fill=normalize(vec3(.52,.82,.23));
      float fresnel=pow(1.-clamp(dot(n,uView),0.,1.),3.6);
      float dome=smoothstep(-.08,.97,r.y);
      float soft=strip(r,key,.63,.29);
      float glint=strip(r,key,.35,.094);
      float rim=strip(r,fill,.50,.15);
      float pool=exp(-dot(p*vec2(.122,.078),p*vec2(.122,.078)));
      float crest=clamp(vP.y/.32,-1.,1.);
      float contrast=abs(cos(.5*uK*(length(p-uA)-length(p-uB))));
      float reflected=mix(1.,.48+.52*smoothstep(.0,.85,contrast),vOverlap);
      vec3 base=mix(vec3(.027,.098,.138),vec3(.047,.19,.223),pool);
      vec3 c=base*(.70+.32*max(dot(n,key),0.));
      c+=vec3(.044,.118,.127)*dome;
      c+=vec3(.063,.160,.166)*crest;
      c+=reflected*(vec3(.080,.202,.204)*soft+vec3(.38,.62,.56)*glint+vec3(.07,.235,.31)*rim);
      c+=vec3(.11,.27,.29)*fresnel*.56;
      c+=vec3(.030,.086,.084)*smoothstep(.12,.32,vP.y);
      float wash=sin(.43*p.x+.29*p.y)*cos(.63*p.y-.28*p.x);
      c+=vec3(.012,.024,.024)*wash;
      c*=1.-.26*smoothstep(.58,1.38,length(p*vec2(.113,.070)));
      c+=(fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))-.5)*.008;
      gl_FragColor=vec4(c,1.);
    }`
});
const mesh=new THREE.PlaneGeometry(27,33,278,340);
mesh.rotateX(-Math.PI/2);
scene.add(new THREE.Mesh(mesh,material));

const vec=new THREE.Vector3();
function project(x,y,z){
  vec.set(x,y,z).project(camera);
  return [(vec.x+1)*W*.5,(1-vec.y)*H*.5];
}
const clamp=x=>Math.max(0,Math.min(1,x));
function smooth(a,b,x){const q=clamp((x-a)/(b-a));return q*q*(3-2*q)}
function h(x,z,t,x0,start){
  const r=Math.hypot(x-x0,z-sz);
  const rr=r<core?.5*(r*r/core+core):r;
  const s=speed*(t-start)-rr;
  return amp*smooth(0,front,s)*Math.cos(k*s);
}
function water(x,z,t){return h(x,z,t,-sx,ta)+h(x,z,t,sx,tb)}
function place(node,x,y){node.style.left=x+'px';node.style.top=y+'px'}
const sources=[['sa',-sx,ta],['sb',sx,tb]].map(([id,x,start])=>{
  const root=el(id);return {root,ring:root.querySelector('.ring'),x,start};
});
function updateSource({root,ring,x,start},t){
  const on=smooth(start,start+.22,t);
  const pulse=.5+.5*Math.cos(k*speed*(t-start));
  place(root,...project(x,water(x,sz,t)+.07,sz));
  root.style.opacity=.48+.52*on;
  ring.style.transform=`translate(-50%,-50%) scale(${1+.44*on*pulse})`;
  ring.style.opacity=.53+.45*on*(1.-pulse);
}
function bandX(order,z){
  const a=order*lambda*.5;
  return a*Math.sqrt(1+(z-sz)**2/(sx*sx-a*a));
}
const probeZ=6.02;
function precision(x){return x.toFixed(2)}
const bands=[-1.5,-1,-.5,0,.5,1,1.5].map(order=>{
  const path=document.createElementNS('http://www.w3.org/2000/svg','path');
  const node=!Number.isInteger(order);
  const major=order===0||order===.5;
  path.setAttribute('stroke',node?'#ffad9f':'#a5ffe6');
  path.setAttribute('stroke-width',major?'1.75':'1.15');
  path.setAttribute('stroke-dasharray',major?'4 5':'2 6');
  el('bands').append(path);
  return {order,path,major};
});
function updateBands(t){
  for(const {order,path,major} of bands){
    let d='';
    for(let i=0;i<=56;i++){
      const z=1.26+(probeZ-1.26)*i/56;
      const x=bandX(order,z);
      const radius=Math.hypot(x-sx,z-sz);
      const ready=speed*(t-tb)-radius;
      if(ready<front+.08)break;
      const y=major?water(x,z,t)+.027:.025;
      const [u,v]=project(x,y,z);
      d+=(d?'L':'M')+precision(u)+' '+precision(v);
    }
    path.setAttribute('d',d);
    path.style.opacity=smooth(4.35,5.25,t)*(major?.84:.36);
  }
}
const probes=[
  {key:'A',x:0,label:el('antiLabel')},
  {key:'N',x:bandX(.5,probeZ),label:el('nodeLabel')}
];
function updateProbe(probe,t,vis,traceVis){
  const {key,x,label}=probe;
  const [u,v]=project(x,water(x,probeZ,t)+.028,probeZ);
  const [baseX,baseY]=project(x,0,probeZ);
  const point=el('point'+key), lead=el('lead'+key);
  point.setAttribute('cx',u);point.setAttribute('cy',v);
  lead.setAttribute('d',`M${u} ${v+5}L${baseX} ${baseY+24}`);
  place(label,baseX,baseY+24);
  label.style.opacity=vis;
  point.style.opacity=vis;lead.style.opacity=vis;
  let d='',y=30;
  for(let i=0;i<=80;i++){
    const sample=t-period+period*i/80;
    y=30-23*water(x,probeZ,sample)/(2*amp);
    d+=(i?'L':'M')+precision(7+149*i/80)+' '+precision(y);
  }
  const trace=el('trace'+key),end=el('end'+key);
  trace.setAttribute('d',d);
  trace.style.opacity=traceVis;
  end.setAttribute('cy',y);
  end.style.opacity=traceVis;
}
const stage=[
  ['00','水面静止 · 等待波源启动'],
  ['01','A 启动 · 圆形波纹向外扩散'],
  ['02','B 启动 · 两组圆波相遇'],
  ['03','波峰继续前进 · 加强带与抵消带位置不变']
];
window.seek=async t=>{
  t=Math.min(window.DUR,Math.max(0,Number(t)||0));
  U.uTime.value=t;
  sources.forEach(s=>updateSource(s,t));
  updateBands(t);
  const vis=smooth(5.8,6.48,t);
  const traceVis=smooth(6.32,6.9,t);
  probes.forEach(p=>updateProbe(p,t,vis,traceVis));
  el('readTitle').textContent=t<6.32?'水位对照 · 等待两组波纹通过取样点':'水位对照 · 取样自上方两个标记点';
  const [number,text]=stage[t<ta?0:t<tb?1:t<6.32?2:3];
  el('stageNo').textContent=number;
  el('stageText').textContent=text;
  el('clock').textContent=t.toFixed(2).padStart(5,'0')+' s';
  el('fill').style.width=10*t+'%';
  el('head').style.left=10*t+'%';
  renderer.render(scene,camera);
};
await document.fonts.ready;
await window.seek(0);
window.READY=true;
</script>
</body>
</html>
```