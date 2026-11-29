```html
<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=1080, initial-scale=1">
<title>18 — 体素小屋</title>
<style>
*{box-sizing:border-box}html,body{width:1080px;height:1440px;margin:0;overflow:hidden}
body{background:radial-gradient(ellipse at 48% 53%,#ecf2ef 0%,#dce8e6 60%,#c9d9d8 100%);color:#203f3b;font-family:"Noto Sans CJK SC","Microsoft YaHei",sans-serif}
canvas{position:absolute;inset:0;display:block}header,footer,.scale{position:absolute;pointer-events:none}
header{top:57px;left:62px;right:62px}.meta{font-size:24px;letter-spacing:3px;font-weight:600;display:flex;align-items:center;gap:16px}.meta:before{content:"";width:14px;height:14px;background:#a74937}
h1{font-size:96px;letter-spacing:5px;line-height:1.1;margin:26px 0 11px;font-weight:900}
.sub{font-size:32px;letter-spacing:3px}.sub b{color:#b24834}
.mark{position:absolute;right:0;top:0;text-align:right;color:#536e68;font:17px/1.6 monospace;letter-spacing:2px}.mark svg{display:block;margin:15px 0 0 auto}
.scale{left:63px;top:325px;color:#58716c;font:16px monospace;letter-spacing:2px;display:flex;align-items:center;gap:14px}.scale:before{content:"";width:42px;height:1px;background:#687d76}
footer{bottom:56px;left:62px;right:62px}.info{display:flex;align-items:center;justify-content:space-between;border-bottom:1px solid #95aaa3;padding-bottom:15px;color:#526e67;font:18px monospace;letter-spacing:2px}.steps{display:flex;gap:16px;margin-top:25px}.s{flex:1;color:#657c75;font-size:24px;font-weight:600}.s i{font:17px monospace;margin-right:12px}.track{height:5px;background:#afc3ba;margin-bottom:13px}.fill{height:100%;background:#295348;transform-origin:left}.on{color:#a44834}.on .fill{background:#ac5039}
</style>
<script type="importmap">{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js","three/addons/":"https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/"}}</script>
</head>
<body>
<header><div class="meta">18 — 测试 · 三维场景</div><h1>体素小屋</h1><div class="sub">一块一块，搭出<b>一个家</b></div>
<div class="mark">FIELD STUDIES<br>WINTER / 018
<svg width="80" height="78" viewBox="0 0 80 78" fill="none" stroke="#547267" stroke-width="1.6"><path d="M24 6H54L74 26V52L54 72H24L5 53V26Z M28 17H50L63 31V47L49 61H28L16 48V31Z"/><path d="M39 1V22M39 56V77M0 39H20M59 39H80"/></svg></div></header>
<div class="scale">SNOWFIELD &nbsp;/&nbsp; 林间建造手记</div>
<footer><div class="info"><span>ASSEMBLY SEQUENCE &nbsp; / &nbsp; 建造序列</span><span id="time"></span></div><div class="steps"></div></footer>
<script type="module">
import * as T from 'three';
window.DUR=10;
const scene=new T.Scene(),renderer=new T.WebGLRenderer({alpha:true,antialias:true,preserveDrawingBuffer:true});
renderer.setSize(1080,1440);renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFSoftShadowMap;document.body.prepend(renderer.domElement);
const cam=new T.OrthographicCamera(-13.4,13.4,17.8667,-17.8667,.1,120);
scene.add(new T.HemisphereLight(0xfffaf0,0xb2ced1,2.05));
const sun=new T.DirectionalLight(0xffedd2,2.5);sun.position.set(-10,20,9);sun.castShadow=true;sun.shadow.mapSize.set(2048,2048);Object.assign(sun.shadow.camera,{left:-17,right:17,top:17,bottom:-17});sun.shadow.normalBias=.025;scene.add(sun);
const geo=new T.BoxGeometry(),mats=new Map(),ani=[];
function mat(c){if(!mats.has(c))mats.set(c,new T.MeshStandardMaterial({color:c,roughness:.94}));return mats.get(c)}
function box(x,y,z,w,h,d,c,start=-1,drop=.45){let m=new T.Mesh(geo,typeof c==='string'?mat(c):c);m.position.set(x,y,z);m.scale.set(w,h,d);m.castShadow=m.receiveShadow=true;scene.add(m);if(start>=0)ani.push({m,y,start,drop,h});return m}
let seed=18295;function rand(){seed=(1664525*seed+1013904223)>>>0;return seed/4294967296}function pick(a){return a[Math.floor(rand()*a.length)]}
// Stepped terrain: snow cap, blue ice seam and exposed shale.
for(let z=-10;z<=10;z++){let span=Math.min(11,17-Math.abs(z));box(0,-.23,z,2*span+1,.49,1.005,'#edf4f0');box(0,-.62,z,2*span+.94,.3,1.002,'#a3c1c1');box(0,-1.08,z,2*span+.85,.65,1.001,pick(['#536c67','#61776e','#596e65']));box(0,-1.49,z,2*span+.35,.25,1,'#425956')}
const shadow=new T.Mesh(new T.PlaneGeometry(180,180),new T.ShadowMaterial({opacity:.095}));shadow.rotation.x=-Math.PI/2;shadow.position.y=-1.63;shadow.receiveShadow=true;scene.add(shadow);
function tree(x,z,s){
box(x,.8*s,z,.48*s,1.6*s,.48*s,'#665744');
for(let j=0;j<4;j++){let r=(1.42-.29*j)*s,y=(1.4+j*.9)*s,h=(1.02-j*.1)*s;
for(let k=0;k<2;k++){let w=r*(k?1.12:2),d=r*(k?2:1.12);
box(x,y,z,w,h,d,['#284e45','#34614f','#416c56','#4d765e'][j]);box(x-.025*s,y+h*.52,z,w*.94,.18*s,d*.94,'#e3efea')}}
box(x,4.56*s,z,.46*s,.65*s,.46*s,'#eaf3ed')}
[[-8,-5,1.32],[-6,-8,1.08],[-2,-8.8,1.43],[2,-8.5,1.16],[6,-7.4,1.52],[8.7,-4.8,1.08],[9,-1,1.29],[-9.2,-.9,1.04],[-8,3.2,.75],[8,4.2,.65],[-6.6,7.2,.46]].forEach(a=>tree(...a));
for(let i=0;i<94;i++){let x=rand()*21-10.5,z=rand()*19-9.5;if(Math.abs(x)+Math.abs(z)>16||Math.max(Math.abs(x),Math.abs(z))<5.1)continue;let s=.15+rand()*.64;box(x,.08,z,s,.16,s*.7,pick(['#cfdfda','#dce8e3','#a6bcb4']));if(s>.55)box(x,.19,z,s*.84,.09,s*.6,'#eff5ef')}
const U=.82,inside=(x,z,r)=>Math.max(Math.abs(x),Math.abs(z))<=r&&Math.abs(x)+Math.abs(z)<=Math.floor(r*1.5);
function ring(x,z,r){return inside(x,z,r)&&[[1,0],[-1,0],[0,1],[0,-1]].some(([a,b])=>!inside(x+a,z+b,r))}
const angle=(x,z)=>(Math.atan2(x,z)+Math.PI)/(2*Math.PI);
for(let x=-5;x<=5;x++)for(let z=-5;z<=5;z++)if(inside(x,z,5)){
let edge=ring(x,z,5);box(x*U,.25,z*U,U*.994,.5,U*.994,edge?pick(['#768580','#88948a','#697b77']):'#a48a66',edge?.06+angle(x,z)*1.13:1+rand()*.34)
}
for(let k=0;k<8;k++)for(let x=-5;x<=5;x++)for(let z=-5;z<=5;z++)if(ring(x,z,5)){
if(z===5&&x===0&&k<6)continue;
if(((Math.abs(x)===5&&Math.abs(z)<=1)||(z===-5&&Math.abs(x)<=1)||(z===4&&Math.abs(x)===3))&&k>=2&&k<=5)continue;
box(x*U,.5+(k+.5)*.48,z*U,U*.997,.468,U*.997,pick(['#d7ad79','#e2bd8e','#d2a575','#ddba89','#dcb382']),1.45+k*.447+angle(x,z)*.37)
}
const roofY=4.34;
for(let k=0;k<7;k++){let r=6-k;for(let x=-r;x<=r;x++)for(let z=-r;z<=r;z++)if(inside(x,z,r)&&(!inside(x,z,r-1)||ring(x,z,r)||!k)){
let y=roofY+(k+.5)*.405;box(x*U,y,z*U,U*.996,.401,U*.996,pick(['#533e33','#62493b','#634d40','#705546','#5d4638']),5.43+k*.388+angle(x,z)*.21);
if(k===6||(rand()<.11&&z<0))box(x*U,y+.22,z*U,U*.92,.075,U*.92,'#dae5df',5.62+k*.388+angle(x,z)*.21)
}}
for(let j=0;j<3;j++)box(0,.1+j*.065,6.4-j*.58,2.18,.2+j*.13,.62,'#ae906d',1.13+j*.09);
const glass=new T.MeshStandardMaterial({color:0x463c30,emissive:0xff9e39,emissiveIntensity:0});
function win(x,z,side,w){let y=2.42;function p(a,b,w1,h,d,c){box(x+(side?0:a),y+b,z+(side?a:0),side?d:w1,h,side?w1:d,c,8.06,.1)}
p(0,0,w,1.9,.1,glass);for(let a of [-1,0,1])p(a*(w/2-.045),0,.09,1.94,.19,'#68503c');for(let b of [-.93,.03,.93])p(0,b,w,.095,.2,'#68503c')}
win(4.24,0,true,2.44);win(-4.24,0,true,2.44);win(0,-4.24,false,2.44);win(2.46,3.42,false,.81);win(-2.46,3.42,false,.81);
for(let i=-1;i<=1;i++)box(i*.265,1.93,4.21,.258,2.85,.19,'#805d42',8.02);
box(.24,1.83,4.35,.105,.105,.105,'#dfba75',8.13);
const lamp=new T.MeshStandardMaterial({color:0xc2a87a,emissive:0xffad43,emissiveIntensity:0}),lights=[];
for(let x of [-1.38,1.38]){box(x,2.57,4.6,.32,.48,.33,lamp,8.25);for(let y of [2.29,2.86])box(x,y,4.6,.45,.1,.45,'#41443a',8.22);box(x,2.88,4.46,.1,.1,.35,'#41443a',8.21);let l=new T.PointLight(0xffad4c,0,4);l.position.set(x,2.59,5);lights.push(l);scene.add(l)}
const labels=['地基定位','木墙叠筑','屋顶合拢','灯火入夜'],starts=[0,1.45,5.43,8.07,10];
document.querySelector('.steps').innerHTML=labels.map((s,i)=>`<div class="s"><div class="track"><div class="fill"></div></div><i>0${i+1}</i>${s}</div>`).join('');
const clamp=v=>Math.min(1,Math.max(0,v));
window.seek=async(t)=>{t=Math.max(0,Math.min(10,t));for(const a of ani){let u=clamp((t-a.start)/.29);a.m.visible=u>0;a.m.position.y=a.y+a.drop*(1-u)**2;a.m.scale.y=a.h*(.55+.45*u)}
let g=clamp((t-8.64)/.79);g=g*g*(3-2*g);glass.emissiveIntensity=g*1.65;lamp.emissiveIntensity=g*2.9;lights.forEach(l=>l.intensity=g*9);
let theta=-.61+t*.118;cam.position.set(35*Math.sin(theta),20.8,35*Math.cos(theta));cam.lookAt(0,2.05,0);cam.setViewOffset(1080,1440,0,-56,1080,1440);
document.querySelectorAll('.s').forEach((el,i)=>{el.classList.toggle('on',t>=starts[i]&&(t<starts[i+1]||i===3));el.querySelector('.fill').style.transform=`scaleX(${clamp((t-starts[i])/(starts[i+1]-starts[i]))})`});
document.querySelector('#time').textContent=t.toFixed(2).padStart(5,'0')+' s  /  10.00 s';renderer.render(scene,cam)};
await document.fonts.ready;await window.seek(0);window.READY=true;
</script></body></html>
```