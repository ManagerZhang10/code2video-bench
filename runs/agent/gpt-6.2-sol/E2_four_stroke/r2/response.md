```html
<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=1080,height=1440,initial-scale=1">
<title>14 — 四冲程</title>
<style>
*{box-sizing:border-box}
html,body{width:1080px;height:1440px;margin:0;overflow:hidden;background:#0d151e}
body{color:#edf4f8;font-family:"Noto Sans CJK SC","Microsoft YaHei",sans-serif}
main{position:relative;width:1080px;height:1440px;overflow:hidden;background:radial-gradient(ellipse at 52% 44%,#253a4b 0%,#14212e 52%,#0b131c 86%)}
header{position:absolute;top:48px;left:58px;right:58px}
.eyebrow{font-size:21px;letter-spacing:3px;color:#a6b9c9}
.eyebrow:before{content:"";display:inline-block;width:23px;height:3px;background:#ff6655;vertical-align:middle;margin-right:13px}
h1{font-size:96px;line-height:1.08;letter-spacing:6px;margin:14px 0 8px;font-weight:850}
.sub{font-size:32px;letter-spacing:2px;color:#d0dce6}.sub b{color:#ff6755}
.edition{position:absolute;right:0;bottom:4px;text-align:right;font:15px/1.65 monospace;letter-spacing:2px;color:#8aa1b5}
#stage{position:absolute;left:44px;top:279px;width:992px;height:771px;border:1px solid #405464;background-image:linear-gradient(#829fb912 1px,transparent 1px),linear-gradient(90deg,#829fb912 1px,transparent 1px);background-size:31px 31px;background-position:center;overflow:hidden}
#stage:after{content:"";position:absolute;inset:0;pointer-events:none;box-shadow:inset 0 0 65px #0c152166}
#view,#leaders{position:absolute;inset:0;width:990px;height:769px}
#view canvas{display:block}
#leaders{z-index:2;pointer-events:none}
#leaders text{font-size:22px;fill:#e5eef6;paint-order:stroke;stroke:#13202a;stroke-width:5px;stroke-linejoin:round}
#leaders .en{font:12px monospace;letter-spacing:1.2px;fill:#a6bbcc;stroke-width:3px}
.plate{position:absolute;z-index:3;font:14px monospace;letter-spacing:2px;color:#abc0d1}
.plate.tl{top:18px;left:20px}.plate.tr{top:18px;right:20px}.plate.bl{bottom:18px;left:20px}
.corner{width:16px;height:16px;border:solid #8fa8b8;position:absolute;z-index:4}
.c1{left:0;top:0;border-width:2px 0 0 2px}.c2{right:0;top:0;border-width:2px 2px 0 0}.c3{left:0;bottom:0;border-width:0 0 2px 2px}.c4{right:0;bottom:0;border-width:0 2px 2px 0}
#valves{position:absolute;right:19px;bottom:14px;z-index:3;display:flex;gap:7px}
.valve{display:flex;align-items:center;gap:8px;padding:6px 8px;border:1px solid #405564;background:#101c27;color:#bbc9d5;font-size:15px}
.valve b{color:#98aabb}.valve.on{color:var(--val);border-color:var(--val)}.valve.on b{color:inherit}
.valve .indicator{width:6px;height:6px;border:1px solid currentColor;border-radius:50%}.valve.on .indicator{background:currentColor}
#hud{--accent:#52c9ff;position:absolute;top:1074px;left:58px;right:58px}
#readout{height:131px;display:flex;align-items:center;justify-content:space-between;border-bottom:1px solid #3a4d5d;padding-bottom:19px}
#phaseTag,#angleTag{font:15px monospace;letter-spacing:2px;color:#a3b8ca}
#phaseTag{color:var(--accent)}
#phase{font-size:59px;line-height:1.08;font-weight:800;letter-spacing:4px}
#detail{font-size:20px;color:#bacbd8;margin-top:6px;letter-spacing:1px}
#angleBox{text-align:right}
#angle{font:700 75px/.98 monospace;letter-spacing:-5px;color:#f0f6fb;font-variant-numeric:tabular-nums}
#angle span{color:var(--accent);font-size:44px;vertical-align:top;letter-spacing:0;margin-left:5px}
#cycle{display:grid;grid-template-columns:repeat(4,1fr);gap:8px;margin-top:21px}
.seg{color:#a1b3c2;letter-spacing:2px;font-size:22px}
.track{height:6px;background:#2a3a48;margin-bottom:11px;overflow:hidden}
.fill{height:100%;transform-origin:left;background:var(--tone)}
.seg strong{font-weight:600}.seg i{font:13px monospace;color:#9ab0c3;margin-right:9px}.seg.active{color:var(--tone)}
#ticks{position:relative;height:22px;margin-top:16px;color:#9cb3c6;font:15px monospace}
#ticks span{position:absolute;transform:translateX(-50%)}#ticks span:first-child{left:0;transform:none}#ticks span:last-child{right:0;transform:none}
footer{position:absolute;left:58px;right:58px;bottom:32px;display:flex;justify-content:space-between;color:#8da6ba;font:13px monospace;letter-spacing:2px}
</style>
<script type="importmap">{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js","three/addons/":"https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/"}}</script>
</head>
<body>
<main>
<header>
<div class="eyebrow">14 — 测试 · 三维机械</div>
<h1>四冲程</h1>
<div class="sub">一个活塞，<b>曲轴转两圈</b></div>
<div class="edition">ENGINE STUDY / 014<br>SINGLE CYLINDER</div>
</header>
<section id="stage">
<div id="view"></div>
<svg id="leaders" viewBox="0 0 990 769" aria-hidden="true"></svg>
<div class="plate tl">A—A / 缸体剖视</div><div class="plate tr">SECTION VIEW</div>
<div class="plate bl">01 CYLINDER</div>
<div id="valves">
<div class="valve" style="--val:#65d8ff"><i class="indicator"></i>进气门<b></b></div>
<div class="valve" style="--val:#e1e8ef"><i class="indicator"></i>排气门<b></b></div>
</div>
<i class="corner c1"></i><i class="corner c2"></i><i class="corner c3"></i><i class="corner c4"></i>
</section>
<section id="hud">
<div id="readout">
<div><div id="phaseTag"></div><div id="phase"></div><div id="detail"></div></div>
<div id="angleBox"><div id="angleTag">曲轴转角 / CRANK ANGLE</div><div id="angle"></div></div>
</div>
<div id="cycle">
<div class="seg" style="--tone:#50cfff"><div class="track"><div class="fill"></div></div><i>01</i><strong>进气</strong></div>
<div class="seg" style="--tone:#98baff"><div class="track"><div class="fill"></div></div><i>02</i><strong>压缩</strong></div>
<div class="seg" style="--tone:#ff9b55"><div class="track"><div class="fill"></div></div><i>03</i><strong>做功</strong></div>
<div class="seg" style="--tone:#cbd4dd"><div class="track"><div class="fill"></div></div><i>04</i><strong>排气</strong></div>
</div>
<div id="ticks"><span>0°</span><span style="left:25%">180°</span><span style="left:50%">360°</span><span style="left:75%">540°</span><span>720°</span></div>
</section>
<footer><span>四冲程循环 / FOUR-STROKE CYCLE</span><span>0–720° &nbsp; / &nbsp; 10 SEC</span></footer>
</main>
<script type="module">
import * as T from 'three';
window.DUR=10;
const $=id=>document.getElementById(id), W=990,H=769,V=(x,y,z)=>new T.Vector3(x,y,z);
const scene=new T.Scene();
const camera=new T.OrthographicCamera(-4.42*W/H,4.42*W/H,4.42,-4.42,.1,60);
camera.position.set(3.35,2.32,15);
camera.lookAt(0,-.45,0);
camera.updateMatrixWorld();
const renderer=new T.WebGLRenderer({antialias:true,alpha:true});
renderer.setPixelRatio(1);renderer.setSize(W,H);renderer.setClearColor(0,0);
renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=1.23;
$('view').appendChild(renderer.domElement);
scene.add(new T.HemisphereLight(0xc6e4ff,0x394557,2.25));
function light(color,intensity,x,y,z){
 const l=new T.DirectionalLight(color,intensity);l.position.set(x,y,z);scene.add(l);
}
light(0xffe3ce,3.15,-4,7,6);light(0x79baff,2.75,5,1,-5);light(0xc0dbff,.75,0,-5,5);
const std=(c,m=.52,r=.34)=>new T.MeshStandardMaterial({color:c,metalness:m,roughness:r,side:T.DoubleSide});
const steel=std(0xb3c4cf),bright=std(0xdce7ed,.62,.23),housing=std(0x617d91,.58,.36);
const dark=std(0x283c4e,.52,.4),inner=std(0x354d60,.62,.31),cut=std(0xbeaa94,.48,.32);
const gold=std(0xc89150,.6,.29),seal=std(0x222f3a,.63,.31),ceramic=std(0xe8edf3,.12,.3);
const intakeMetal=std(0x428cb2,.55,.32),exhaustMetal=std(0x929bab,.54,.36);
function mesh(g,m,p=scene,x=0,y=0,z=0){const o=new T.Mesh(g,m);o.position.set(x,y,z);p.add(o);return o}
function box(w,h,d,m,p,x,y,z){return mesh(new T.BoxGeometry(w,h,d),m,p,x,y,z)}
function cy(r,h,m,p,x,y,z,n=64,r2=r){return mesh(new T.CylinderGeometry(r,r2,h,n),m,p,x,y,z)}
function tz(r,h,m,p,x,y,z,n=64){const o=cy(r,h,m,p,x,y,z,n);o.rotation.x=Math.PI/2;return o}
function tor(r,d,m,p,x,y,z,flat=true){const o=mesh(new T.TorusGeometry(r,d,12,80),m,p,x,y,z);if(flat)o.rotation.x=Math.PI/2;return o}
function geom(pos,idx){const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(pos,3));g.setIndex(idx);g.computeVertexNormals();return g}
function beam(a,b,r,m,p=scene,n=16){
 const d=b.clone().sub(a),c=a.clone().add(b).multiplyScalar(.5);
 const o=cy(r,d.length(),m,p,c.x,c.y,c.z,n);
 o.quaternion.setFromUnitVectors(V(0,1,0),d.normalize());return o;
}
const A=2.61,B=6.43;
function sector(ri,ro,lo,hi,out,ins,face,a=A,b=B){
 const n=70,pt=(r,y,q)=>[r*Math.cos(q),y,r*Math.sin(q)];
 function strip(fn,mat,reverse){
  const p=[],idx=[];
  for(let i=0;i<=n;i++){
   p.push(...fn(a+(b-a)*i/n));
   if(i<n){const j=i*2;idx.push(...(reverse?[j,j+1,j+2,j+1,j+3,j+2]:[j,j+2,j+1,j+1,j+2,j+3]))}
  }
  mesh(geom(p,idx),mat);
 }
 strip(q=>[...pt(ro,lo,q),...pt(ro,hi,q)],out,true);
 strip(q=>[...pt(ri,lo,q),...pt(ri,hi,q)],ins,false);
 strip(q=>[...pt(ri,hi,q),...pt(ro,hi,q)],face,true);
 strip(q=>[...pt(ri,lo,q),...pt(ro,lo,q)],face,false);
 for(const q of [a,b])mesh(geom([...pt(ri,lo,q),...pt(ro,lo,q),...pt(ri,hi,q),...pt(ro,hi,q)],[0,1,2,1,3,2]),face);
}
sector(1.13,1.39,-1.63,1.54,housing,inner,cut);
for(const y of [-1.49,-1.16,-.81,-.46,-.11,.24,.59,.94,1.29])sector(1.36,1.56,y-.046,y+.046,steel,housing,cut);
sector(1.13,1.53,1.46,1.62,bright,inner,cut);
sector(1.13,1.60,-1.72,-1.52,steel,inner,cut);
for(const q of [A,B])for(let i=0;i<22;i++){
 const y=-1.46+i*.125,e=q===A?-.006:.006;
 beam(V(1.15*Math.cos(q+e),y,1.15*Math.sin(q+e)),V(1.36*Math.cos(q+e),y+.062,1.36*Math.sin(q+e)),.009,dark,scene,6);
}
function profile(poly,depth,mat,x,y,z,p=scene,bevel=.05){
 const s=new T.Shape();poly.forEach(([a,b],i)=>i?s.lineTo(a,b):s.moveTo(a,b));s.closePath();
 return mesh(new T.ExtrudeGeometry(s,{depth,bevelEnabled:!!bevel,bevelSegments:2,steps:1,bevelSize:bevel,bevelThickness:bevel,curveSegments:24}),mat,p,x,y,z);
}
profile([[-1.51,-1.57],[1.51,-1.57],[1.83,-2.15],[1.75,-3.42],[1.27,-3.86],[-1.27,-3.86],[-1.75,-3.42],[-1.83,-2.15]],.26,dark,0,0,-1.24);
for(const s of [-1,1]){
 profile([[s*1.39,-1.62],[s*1.69,-2.12],[s*1.61,-3.27],[s*1.26,-3.67],[s*1.44,-3.77],[s*1.83,-3.37],[s*1.91,-2.11],[s*1.60,-1.60]],.78,housing,0,0,-.92);
 for(const y of [-1.76,-3.37])tz(.106,.11,bright,scene,s*(y>-2?1.54:1.71),y,-.08,6);
}
box(3.32,.19,2.02,housing,scene,0,-3.89,-.25);
box(3.66,.16,2.24,steel,scene,0,-4.065,-.25);
for(const x of [-1.56,1.56])for(const z of [-1.03,.60])cy(.105,.10,bright,scene,x,-3.94,z,6);
profile([[-1.87,1.60],[-2.07,2.29],[-1.55,2.66],[1.55,2.66],[2.07,2.29],[1.87,1.60]],.42,housing,0,0,-1.04);
for(const s of [-1,1]){
 box(.20,.40,.87,steel,scene,s*1.57,1.75,-.50);
 cy(.103,.13,bright,scene,s*1.43,2.64,-.53,6);
}
const inCurve=new T.CatmullRomCurve3([V(-2.76,2.46,.08),V(-2.23,2.46,.08),V(-1.55,2.41,.08),V(-.91,2.14,.08),V(-.68,1.82,.08),V(-.68,1.53,.08)]);
const outCurve=new T.CatmullRomCurve3([V(.68,1.53,.08),V(.68,1.82,.08),V(.91,2.14,.08),V(1.55,2.41,.08),V(2.23,2.46,.08),V(2.76,2.46,.08)]);
function port(curve,mat){
 const R=.284,n=48,k=18;
 function surface(r,m,reverse){
  const p=[],idx=[];
  for(let i=0;i<=n;i++){
   const q=curve.getPointAt(i/n),v=curve.getTangentAt(i/n),u=V(-v.y,v.x,0).normalize();
   for(let j=0;j<=k;j++){
    const a=j/k*Math.PI,b=q.clone().addScaledVector(u,r*Math.cos(a));b.z-=r*Math.sin(a);p.push(b.x,b.y,b.z);
    if(i<n&&j<k){const f=i*(k+1)+j;idx.push(...(reverse?[f,f+k+1,f+1,f+1,f+k+1,f+k+2]:[f,f+1,f+k+1,f+1,f+k+2,f+k+1]))}
   }
  }
  mesh(geom(p,idx),m);
 }
 surface(R,mat,false);surface(R-.066,dark,true);
 for(const s of [-1,1]){
  const pts=Array.from({length:41},(_,i)=>{
   const f=i/40,q=curve.getPointAt(f),v=curve.getTangentAt(f);
   return q.addScaledVector(V(-v.y,v.x,0).normalize(),(R-.032)*s);
  });
  mesh(new T.TubeGeometry(new T.CatmullRomCurve3(pts),48,.029,8,false),mat);
 }
 const p=curve.getPointAt(Math.abs(curve.getPointAt(0).x)>2?0:1);
 tor(.265,.045,mat,scene,p.x,p.y,p.z,false).rotation.y=Math.PI/2;
}
port(inCurve,intakeMetal);port(outCurve,exhaustMetal);
const valves=[];
for(const [x,mat] of [[-.68,intakeMetal],[.68,exhaustMetal]]){
 tor(.258,.035,cut,scene,x,1.54,.08);
 cy(.128,.16,mat,scene,x,2.32,.08);
 const g=new T.Group();g.position.set(x,1.53,.08);scene.add(g);
 cy(.250,.071,bright,g,0,0,0,48,.268);
 cy(.055,1.26,bright,g,0,.65,0);
 cy(.145,.08,gold,g,0,1.23,0);
 const helix=[];
 for(let i=0;i<=110;i++){const f=i/110,a=f*10*Math.PI;helix.push(V(.108*Math.cos(a),f,.108*Math.sin(a)))}
 const spring=mesh(new T.TubeGeometry(new T.CatmullRomCurve3(helix),110,.018,8,false),steel,scene,x,2.40,.08);
 valves.push({g,spring});
}
const plug=new T.Group();plug.position.z=.43;scene.add(plug);
cy(.11,.34,steel,plug,0,1.68,0);
for(let i=0;i<6;i++)tor(.104,.018,dark,plug,0,1.54+i*.056,0);
cy(.222,.24,bright,plug,0,1.99,0,6);
cy(.130,.69,ceramic,plug,0,2.43,0,48,.152);
for(let i=0;i<5;i++)tor(.125,.022,ceramic,plug,0,2.39+i*.078,0);
cy(.077,.25,bright,plug,0,2.86,0);
cy(.033,.175,gold,plug,0,1.467,0);
beam(V(.087,1.60,0),V(.087,1.323,0),.023,bright,plug);
beam(V(.087,1.323,0),V(.018,1.323,0),.019,bright,plug);
const base=-2.72,R=.80,L=2.62;
tz(.57,.40,housing,scene,0,base,-.96);
tor(.478,.055,steel,scene,0,base,-.72,false);
const crank=new T.Group();crank.position.y=base;scene.add(crank);
profile([[-.31,.94],[.31,.94],[.42,.68],[.47,.13],[.88,-.44],[.69,-.82],[.35,-.99],[-.35,-.99],[-.69,-.82],[-.88,-.44],[-.47,.13],[-.42,.68]],.27,steel,0,0,-.67,crank,.08);
profile([[-.56,-.46],[.56,-.46],[.47,-.74],[.24,-.85],[-.24,-.85],[-.47,-.74]],.05,dark,0,0,-.35,crank,.033);
tz(.337,.44,bright,crank,0,0,-.34);
tz(.235,.51,gold,crank,0,R,-.19);
tz(.173,.11,bright,crank,0,0,-.064);
beam(V(0,.04,-.002),V(0,.144,-.002),.022,gold,crank);
const piston=new T.Group();scene.add(piston);
cy(1.064,.67,steel,piston,0,.07,0,96,1.028);
cy(1.09,.112,bright,piston,0,.427,0,96,1.075);
for(const y of [.155,.24,.324]){
 cy(1.072,.033,seal,piston,0,y,0,96);
 tor(1.066,.012,gold,piston,0,y+.014,0);
}
tz(.242,.070,dark,piston,0,0,1.056);
tor(.184,.028,bright,piston,0,0,1.117,false);
tz(.136,.085,steel,piston,0,0,1.105,12);
const rod=new T.Group();scene.add(rod);
profile([[-.21,0],[.21,0],[.19,.34],[.122,L-.29],[.157,L],[-.157,L],[-.122,L-.29],[-.19,.34]],.19,steel,0,0,-.095,rod,.045);
profile([[-.135,.36],[.135,.36],[.068,L-.36],[-.068,L-.36]],.023,inner,0,0,.137,rod,.016);
tz(.316,.25,steel,rod,0,0,0);
tor(.228,.053,bright,rod,0,0,.145,false);
tz(.137,.13,gold,rod,0,0,.15,16);
for(const s of [-1,1])tz(.049,.071,dark,rod,s*.241,-.10,.143,6);
tz(.224,.24,steel,rod,0,L,0);
tor(.155,.034,gold,rod,0,L,.135,false);

let seed=2814;
function rand(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296}
function cloud(n,add){
 const g=new T.BufferGeometry(),p=new Float32Array(n*3),c=new Float32Array(n*3),a=new Float32Array(n),s=new Float32Array(n);
 for(const [k,v,item] of [['position',p,3],['tint',c,3],['strength',a,1],['diameter',s,1]])g.setAttribute(k,new T.BufferAttribute(v,item));
 const mat=new T.ShaderMaterial({transparent:true,depthWrite:false,blending:add?T.AdditiveBlending:T.NormalBlending,
 vertexShader:`attribute vec3 tint;attribute float strength;attribute float diameter;varying vec3 C;varying float A;void main(){C=tint;A=strength;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);gl_PointSize=diameter;}`,
 fragmentShader:`varying vec3 C;varying float A;void main(){float r=length(gl_PointCoord-.5)*2.;float f=exp(-3.3*r*r)*(1.-smoothstep(.64,1.,r));gl_FragColor=vec4(C,A*f);}`});
 const o=new T.Points(g,mat);o.frustumCulled=false;o.renderOrder=add?4:3;scene.add(o);
 return {n,put(i,x,y,z,col,alpha,size){p.set([x,y,z],3*i);c.set(col,3*i);a[i]=alpha;s[i]=size},update(){for(const v of Object.values(g.attributes))v.needsUpdate=true}};
}
const gas=cloud(296,false),stream=cloud(128,false),fire=cloud(142,true),sparkHalo=cloud(3,true);
const traits=Array.from({length:566},()=>[rand(),rand(),rand(),rand(),rand()]);
const cool=[.19,.68,1],ash=[.67,.71,.75],hot=[1,.33,.05];
const sparkLight=new T.PointLight(0xff8d39,0,4);sparkLight.position.set(0,1.35,.43);scene.add(sparkLight);
const sparkMat=new T.MeshBasicMaterial({color:0xfff5d2,transparent:true,depthWrite:false});
const sparks=new T.Group();sparks.position.set(.013,1.361,.455);scene.add(sparks);
for(let i=0;i<10;i++){
 const a=i*2.39996,r=.16+i%3*.065,tip=V(Math.cos(a)*r,Math.sin(a)*r*.80,.07+.10*Math.cos(a+.5));
 const mid=tip.clone().multiplyScalar(.54).add(V(.015,-.014,.022));
 beam(V(0,0,0),mid,.010,sparkMat,sparks,6);beam(mid,tip,.007,sparkMat,sparks,6);
}
beam(V(0,.034,-.021),V(.017,.001,.006),.016,sparkMat,sparks,8);
beam(V(.017,.001,.006),V(.005,-.029,-.023),.014,sparkMat,sparks,8);

const sat=x=>Math.max(0,Math.min(1,x)),smooth=x=>{x=sat(x);return x*x*(3-2*x)},mix=(a,b,f)=>a+(b-a)*f;
const svg=$('leaders');
const labels=[
 {name:'火花塞',en:'SPARK PLUG',right:true,y:103,pt:()=>V(.06,2.78,.48)},
 {name:'进气门',en:'INTAKE VALVE',right:false,y:215,pt:()=>V(-.68,valves[0].g.position.y,.31),valve:0},
 {name:'排气门',en:'EXHAUST VALVE',right:true,y:244,pt:()=>V(.68,valves[1].g.position.y,.31),valve:1},
 {name:'活塞',en:'PISTON',right:false,y:384,pt:()=>V(-.56,piston.position.y+.24,.89)},
 {name:'连杆',en:'CONNECTING ROD',right:true,y:520,pt:()=>rod.localToWorld(V(.10,1.11,.15))},
 {name:'曲轴',en:'CRANKSHAFT',right:false,y:628,pt:()=>V(0,base,-.04)}
];
svg.innerHTML=labels.map(l=>`<g><path fill="none" stroke-width="1.25"/><circle r="4" fill="#182631" stroke-width="1.5"/><text x="${l.right?965:25}" y="${l.y-10}" text-anchor="${l.right?'end':'start'}">${l.name}</text><text class="en" x="${l.right?965:25}" y="${l.y+17}" text-anchor="${l.right?'end':'start'}">${l.en}</text></g>`).join('')+
 '<g id="arrows"></g><g id="pulse"><circle fill="none" stroke="#ffc36b" stroke-width="1.6"/><circle fill="none" stroke="#fff0b9" stroke-width="1.1"/></g>';
const arrows=$('arrows'),pulse=$('pulse');
arrows.innerHTML=Array.from({length:4},()=>'<path fill="none" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>').join('');
const project=v=>{v.project(camera);return [(v.x*.5+.5)*W,(.5-v.y*.5)*H]};
const segs=[...document.querySelectorAll('.seg')],fills=[...document.querySelectorAll('.fill')],badges=[...document.querySelectorAll('.valve')];
const names=['进气','压缩','做功','排气'],eng=['INTAKE','COMPRESSION','POWER','EXHAUST'];
const accent=['#50cfff','#98baff','#ff9b55','#cbd4dd'];
const desc=['活塞下行 · 吸入蓝色混合气','活塞上行 · 两门关闭，混合气受压','燃气膨胀 · 推动活塞下行','活塞上行 · 排出灰色废气'];
const finish=9.62;
window.seek=async(t)=>{
 t=Math.min(10,Math.max(0,Number(t)||0));
 const rev=t>=finish?4:t<7.5?t/2.5:3+(t-7.5)/(finish-7.5);
 const phase=Math.min(3,Math.floor(rev)),u=rev-phase,theta=rev*Math.PI,clock=Math.min(t,finish);
 const x=R*Math.sin(theta),y=base+R*Math.cos(theta),py=y+Math.sqrt(L*L-x*x),crown=py+.483;
 piston.position.y=py;crank.rotation.z=-theta;
 rod.position.set(x,y,.025);rod.rotation.z=Math.atan2(x,py-y);
 const lift=.25*smooth(u/.12)*smooth((1-u)/.14);
 const lifts=[phase===0?lift:0,phase===3?lift:0];
 valves.forEach(({g,spring},i)=>{
  g.position.y=1.53-lifts[i];spring.scale.y=.32-lifts[i];
  badges[i].classList.toggle('on',lifts[i]>.0001);
  badges[i].querySelector('b').textContent=lifts[i]>.0001?'开':'关';
 });
 const dt=t-5;
 const ignition=phase===2?Math.exp(-Math.pow((dt-.059)/.087,2))*(.87+.13*Math.cos(dt*82)):0;
 const burn=phase===2?smooth((dt-.057)/.23)*(1-smooth((u-.39)/.48)):0;
 for(let i=0;i<gas.n;i++){
  const [a,b,c,d,e]=traits[i],rad=.96*Math.sqrt(a),ang=6.283*b+.46*Math.sin(c*9+clock*2);
  const h=sat(c+.075*Math.sin(clock*5+d*16));
  const yy=mix(crown+.018,1.48,h);
  let col=cool,op=.15,size=15+23*e;
  if(phase===0)op=.20*smooth(u*3.7)*smooth((u*1.4+.13-h*.09-c*.33)*3.1);
  if(phase===1){op=.18+.043*u;size*=1-.37*u}
  if(phase===2){
   const spread=smooth((dt-.05)/.47+(h-.5)*.48);
   col=cool.map((k,j)=>mix(mix(k,ash[j],spread),hot[j],burn*spread));op=.16+.17*burn*spread;
  }
  if(phase===3){col=ash;op=.18*(1-smooth(u));}
  gas.put(i,rad*Math.cos(ang),yy,rad*Math.sin(ang),col,op*(.55+.45*d),size);
 }
 const flow=(phase===0||phase===3)?smooth(u/.105)*smooth((1-u)/.14):0;
 for(let i=0;i<stream.n;i++){
  const [a,b,c,d,e]=traits[i+296],f=(a+u*(phase===0?2.35:2.12))%1;
  let p,jitter=1,trail=0;
  if(phase===0){
   if(f<.18)p=V(mix(-3.72,-2.76,f/.18),2.46,.08);
   else if(f<.73)p=inCurve.getPointAt((f-.18)/.55);
   else{
    const v=(f-.73)/.27,sgn=b<.5?-1:1;
    p=V(-.68+.31*sgn*Math.sin(v*Math.PI*.75)+v*.28,mix(1.49,Math.max(crown+.055,1.03-u*1.55),v),.08+.38*v*Math.sin(c*6.283));
    p.x=Math.max(-1.02,p.x);jitter=.65;
   }
  }else if(f<.25){
   const v=f/.25;
   p=V(mix(.34+.47*Math.sin(b*6.283),.68+.24*Math.sin(v*Math.PI),v),mix(crown+.065,1.53,v),mix((c-.5)*.72,.08,v));jitter=.65;
  }else if(f<.76)p=outCurve.getPointAt((f-.25)/.51);
  else{
   trail=(f-.76)/.24;
   p=V(mix(2.76,3.8,trail),2.46+.19*trail*trail,.08);
  }
  const jy=(c-.5)*(.12+.37*trail)*jitter;
  stream.put(i,p.x+(b-.5)*.15*jitter,p.y+jy,p.z+(d-.5)*(.21+.30*trail),phase===0?cool:ash,flow*(.36+.30*e)*smooth(f*15)*smooth((1-f)*7),12+16*d+20*trail);
 }
 for(let i=0;i<fire.n;i++){
  const [a,b,c,d,e]=traits[i+424],ang=b*Math.PI*2+u*4,reach=smooth((dt-.06)/.70);
  const rr=Math.sqrt(a)*mix(.13,1.0,reach),zz=mix(.43,0,reach)+rr*Math.sin(ang);
  const yy=mix(1.406,Math.max(crown+.04,1.406-c*(1.406-crown-.037)),mix(.32,1,reach));
  fire.put(i,rr*Math.cos(ang),yy,zz,[1,mix(.24,.73,d),.07+.14*d],burn*(.11+.22*c),15+36*e);
 }
 sparkHalo.put(0,.022,1.365,.463,[1,.91,.65],ignition*.95,71);
 sparkHalo.put(1,.022,1.365,.463,[1,.41,.08],ignition*.68,124);
 sparkHalo.put(2,.022,1.365,.463,[1,1,.94],ignition,19);
 sparks.visible=ignition>.07;sparkMat.opacity=ignition;sparks.scale.setScalar(.65+.37*ignition);
 sparkLight.intensity=14*ignition+5.5*burn;
 for(const q of [gas,stream,fire,sparkHalo])q.update();

 scene.updateMatrixWorld(true);
 labels.forEach((l,i)=>{
  const [px,pY]=project(l.pt()),[path,circle]=svg.children[i].children;
  const edge=l.right?965:25,bend=l.right?Math.max(px+25,759):Math.min(px-25,231);
  path.setAttribute('d',`M${edge} ${l.y} H${bend} L${px.toFixed(2)} ${pY.toFixed(2)}`);
  const lit=l.valve!==undefined?lifts[l.valve]>.0001:i===0&&ignition>.11;
  path.setAttribute('stroke',lit?accent[phase]:'#829caf');
  circle.setAttribute('cx',px);circle.setAttribute('cy',pY);circle.setAttribute('stroke',lit?accent[phase]:'#b8cad7');
 });
 arrows.setAttribute('opacity',flow);
 for(let i=0;i<4;i++){
  const f=(i*.25+u*2.4)%1;
  const [ax,ay]=project(phase===0?V(mix(-3.83,-2.95,f),2.46,.12):V(mix(2.94,3.9,f),2.46+.15*f*f,.12));
  const e=arrows.children[i];
  e.setAttribute('d',`M${ax-4} ${ay-4} l5 4 -5 4`);
  e.setAttribute('stroke',phase===0?'#82ddff':'#d8e0e7');
  e.setAttribute('opacity',smooth(f*6)*smooth((1-f)*6)*.66);
 }
 const [sx,sy]=project(V(.021,1.36,.474));
 pulse.setAttribute('transform',`translate(${sx} ${sy})`);
 const pulseAge=sat(dt/.23);
 pulse.style.opacity=phase===2?String(ignition*.85):'0';
 pulse.children[0].setAttribute('r',9+19*pulseAge);
 pulse.children[1].setAttribute('r',5+12*pulseAge);

 $('hud').style.setProperty('--accent',accent[phase]);
 $('phaseTag').textContent=`0${phase+1} / ${eng[phase]}`;
 $('phase').textContent=names[phase];
 $('detail').textContent=rev===4?'循环完成 · 曲轴已转两圈':phase===2&&dt<.34?'火花塞点火 · 混合气开始燃烧':desc[phase];
 $('angle').innerHTML=`${Math.floor(rev*180+1e-9)}<span>°</span>`;
 for(let i=0;i<4;i++){
  segs[i].classList.toggle('active',i===phase);
  fills[i].style.transform=`scaleX(${sat(rev-i)})`;
 }
 renderer.render(scene,camera);
};
await document.fonts.ready;
await window.seek(0);
window.READY=true;
</script>
</body>
</html>
```