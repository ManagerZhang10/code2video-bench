改动：修正冷却片与曲轴箱外壳的剖切方向，让散热片只保留后半圈、曲轴箱改为后半下壳；同时拉远并上移镜头，消除发动机与底部信息面板、副标题的重叠。

```html
<!DOCTYPE html>
<html lang="zh">
<head>
<meta charset="utf-8">
<title>四冲程</title>
<style>
  html,body{margin:0;padding:0;overflow:hidden;background:#0d1117;}
  #stage{position:relative;width:1080px;height:1440px;overflow:hidden;
    background:radial-gradient(ellipse at 50% 45%,#1d2733 0%,#0f141b 60%,#090c10 100%);
    font-family:"PingFang SC","Noto Sans CJK SC","Microsoft YaHei","Source Han Sans SC",sans-serif;color:#e8edf2;}
  canvas{position:absolute;left:0;top:0;width:1080px;height:1440px;display:block;}
  .tag{position:absolute;left:64px;top:56px;font-size:26px;letter-spacing:2px;color:#8a97a6;}
  h1{position:absolute;left:60px;top:96px;margin:0;font-size:104px;font-weight:800;letter-spacing:8px;}
  .sub{position:absolute;left:64px;top:232px;font-size:40px;color:#c4ccd6;letter-spacing:2px;}
  .sub em{font-style:normal;color:#ff3b3b;font-weight:800;}
  #panel{position:absolute;left:60px;right:60px;bottom:52px;height:250px;}
  #strokeName{position:absolute;left:0;top:0;font-size:78px;font-weight:800;letter-spacing:6px;}
  #strokeIdx{position:absolute;left:4px;top:98px;font-size:28px;color:#8a97a6;letter-spacing:2px;}
  #angle{position:absolute;right:0;top:4px;text-align:right;font-family:"SF Mono",Menlo,Consolas,monospace;}
  #angle .lab{font-size:26px;color:#8a97a6;font-family:"PingFang SC","Noto Sans CJK SC","Microsoft YaHei",sans-serif;}
  #angle .num{font-size:84px;font-weight:700;color:#fff;line-height:1;}
  #bar{position:absolute;left:0;right:0;top:160px;height:26px;display:flex;gap:6px;}
  .seg{flex:1;border-radius:6px;background:#26303b;position:relative;overflow:hidden;}
  .seg .fill{position:absolute;left:0;top:0;bottom:0;width:0;}
  #labels{position:absolute;left:0;right:0;top:196px;display:flex;gap:6px;font-size:24px;color:#8a97a6;}
  #labels div{flex:1;text-align:center;}
  #valves{position:absolute;left:420px;top:30px;font-size:26px;line-height:44px;color:#9aa6b3;}
  #valves b{display:inline-block;min-width:56px;text-align:center;border-radius:6px;margin-left:10px;padding:0 8px;}
</style>
<script type="importmap">{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js","three/addons/":"https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/"}}</script>
</head>
<body>
<div id="stage">
  <canvas id="c" width="1080" height="1440"></canvas>
  <div class="tag">14 — 测试 · 三维机械</div>
  <h1>四冲程</h1>
  <div class="sub">一个活塞，曲轴转<em>两圈</em></div>
  <div id="panel">
    <div id="strokeName">进气</div>
    <div id="strokeIdx">第 1 冲程 / 4</div>
    <div id="valves">进气门<b id="vi">开</b><br>排气门<b id="ve">关</b></div>
    <div id="angle"><div class="lab">曲轴转角</div><div class="num" id="angNum">0°</div></div>
    <div id="bar">
      <div class="seg"><div class="fill" style="background:#3fa9ff"></div></div>
      <div class="seg"><div class="fill" style="background:#6f7dff"></div></div>
      <div class="seg"><div class="fill" style="background:#ff8a1f"></div></div>
      <div class="seg"><div class="fill" style="background:#9aa3ad"></div></div>
    </div>
    <div id="labels"><div>进气 0–180°</div><div>压缩 180–360°</div><div>做功 360–540°</div><div>排气 540–720°</div></div>
  </div>
</div>
<script type="module">
import * as THREE from 'three';
window.DUR = 10;

const W=1080,Hpx=1440;
const renderer=new THREE.WebGLRenderer({canvas:document.getElementById('c'),antialias:true,alpha:true,preserveDrawingBuffer:true});
renderer.setPixelRatio(1);
renderer.setSize(W,Hpx,false);
renderer.setClearColor(0x000000,0);
const scene=new THREE.Scene();
const camera=new THREE.PerspectiveCamera(36,W/Hpx,0.1,200);
const target=new THREE.Vector3(0.15,2.45,0);
const dir=new THREE.Vector3(0.40,0.24,0.88).normalize();
camera.position.copy(target).addScaledVector(dir,23);
camera.lookAt(target);

scene.add(new THREE.HemisphereLight(0xcfe3ff,0x1a1410,0.9));
const key=new THREE.DirectionalLight(0xffffff,2.2);key.position.set(6,10,9);scene.add(key);
const rim=new THREE.DirectionalLight(0x88aaff,0.8);rim.position.set(-8,4,-6);scene.add(rim);

const R=0.9,L=2.6,HEAD=4.3,BORE=1.0;
const metal=new THREE.MeshStandardMaterial({color:0x9aa6b2,metalness:0.75,roughness:0.35});
const dark=new THREE.MeshStandardMaterial({color:0x56606b,metalness:0.7,roughness:0.45});
const steel=new THREE.MeshStandardMaterial({color:0xc9d1d9,metalness:0.85,roughness:0.25});
const block=new THREE.MeshStandardMaterial({color:0x6b7684,metalness:0.4,roughness:0.6,side:THREE.DoubleSide});
const cut=new THREE.MeshStandardMaterial({color:0xd9774b,metalness:0.1,roughness:0.7,side:THREE.DoubleSide});

// ---- cylinder block (back half) ----
const cylBot=1.0,cylH=HEAD-cylBot;
const inner=new THREE.Mesh(new THREE.CylinderGeometry(BORE+0.02,BORE+0.02,cylH,64,1,true,Math.PI/2,Math.PI),block);
inner.position.y=cylBot+cylH/2;scene.add(inner);
const outer=new THREE.Mesh(new THREE.CylinderGeometry(1.32,1.32,cylH,64,1,true,Math.PI/2,Math.PI),block);
outer.position.y=cylBot+cylH/2;scene.add(outer);
for(const s of [-1,1]){
  const f=new THREE.Mesh(new THREE.BoxGeometry(0.30,cylH,0.02),cut);
  f.position.set(s*1.17,cylBot+cylH/2,0);scene.add(f);
}
// cooling fins (back half only)
for(let i=0;i<6;i++){
  const y=1.5+i*0.5;
  const fin=new THREE.Mesh(new THREE.CylinderGeometry(1.62,1.62,0.08,64,1,true,Math.PI/2,Math.PI),block);
  fin.position.y=y;scene.add(fin);
  for(const dy of [0.04,-0.04]){
    const ring=new THREE.Mesh(new THREE.RingGeometry(1.32,1.62,64,1,Math.PI,Math.PI),block);
    ring.rotation.x=Math.PI/2;ring.position.y=y+dy;scene.add(ring);
  }
  for(const s of [-1,1]){
    const fc=new THREE.Mesh(new THREE.BoxGeometry(0.30,0.08,0.02),cut);
    fc.position.set(s*1.47,y,0);scene.add(fc);
  }
}
// head
const headBox=new THREE.Mesh(new THREE.BoxGeometry(3.4,1.5,1.5),block);
headBox.position.set(0,HEAD+0.75,-0.75);scene.add(headBox);
const headCut=new THREE.Mesh(new THREE.PlaneGeometry(3.4,1.5),cut);
headCut.position.set(0,HEAD+0.75,0.002);scene.add(headCut);
const roof=new THREE.Mesh(new THREE.CircleGeometry(BORE+0.02,48),new THREE.MeshStandardMaterial({color:0x3a424c,side:THREE.DoubleSide,roughness:0.8}));
roof.rotation.x=Math.PI/2;roof.position.y=HEAD+0.001;scene.add(roof);
// crankcase: back plate + lower back half shell
const caseBack=new THREE.Mesh(new THREE.CylinderGeometry(1.9,1.9,0.25,64),block);
caseBack.rotation.x=Math.PI/2;caseBack.position.set(0,0,-1.25);scene.add(caseBack);
const caseShell=new THREE.Mesh(new THREE.CylinderGeometry(1.9,1.9,1.25,64,1,true,Math.PI*1.5,Math.PI),block);
caseShell.rotation.x=Math.PI/2;caseShell.position.set(0,0,-0.625);scene.add(caseShell);
const caseCut=new THREE.Mesh(new THREE.RingGeometry(1.7,1.9,64,1,Math.PI,Math.PI),cut);
caseCut.position.set(0,0,0.001);scene.add(caseCut);

// ---- ports ----
function port(sx,color){
  const c=new THREE.QuadraticBezierCurve3(new THREE.Vector3(sx*0.5,HEAD+0.1,0),new THREE.Vector3(sx*0.6,HEAD+1.2,0),new THREE.Vector3(sx*2.7,HEAD+1.35,0));
  const m=new THREE.Mesh(new THREE.TubeGeometry(c,40,0.3,20,false),new THREE.MeshStandardMaterial({color,transparent:true,opacity:0.32,roughness:0.4,side:THREE.DoubleSide,depthWrite:false}));
  scene.add(m);return m;
}
port(-1,0x5fb6ff);port(1,0xb0b6bd);

// ---- valves ----
function valve(){
  const g=new THREE.Group();
  const head=new THREE.Mesh(new THREE.CylinderGeometry(0.12,0.33,0.09,40),steel);head.position.y=0.045;g.add(head);
  const stem=new THREE.Mesh(new THREE.CylinderGeometry(0.055,0.055,2.0,16),steel);stem.position.y=1.05;g.add(stem);
  const cap=new THREE.Mesh(new THREE.CylinderGeometry(0.2,0.2,0.08,24),dark);cap.position.y=1.95;g.add(cap);
  const pts=[];for(let i=0;i<=120;i++){const a=i/120*Math.PI*2*6;pts.push(new THREE.Vector3(Math.cos(a)*0.17,1.45+i/120*0.48,Math.sin(a)*0.17));}
  const spring=new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts),240,0.025,6),dark);g.add(spring);
  scene.add(g);return {g,spring};
}
const vIn=valve(),vEx=valve();
vIn.g.position.x=-0.5;vEx.g.position.x=0.5;

// ---- spark plug ----
const plug=new THREE.Group();
const ceramic=new THREE.Mesh(new THREE.CylinderGeometry(0.14,0.17,0.8,24),new THREE.MeshStandardMaterial({color:0xf2efe8,roughness:0.3}));ceramic.position.y=HEAD+2.25;plug.add(ceramic);
const hex=new THREE.Mesh(new THREE.CylinderGeometry(0.26,0.26,0.3,6),steel);hex.position.y=HEAD+1.7;plug.add(hex);
const thread=new THREE.Mesh(new THREE.CylinderGeometry(0.13,0.13,1.5,16),dark);thread.position.y=HEAD+0.8;plug.add(thread);
const elec=new THREE.Mesh(new THREE.CylinderGeometry(0.035,0.035,0.25,8),steel);elec.position.y=HEAD-0.03;plug.add(elec);
const term=new THREE.Mesh(new THREE.CylinderGeometry(0.06,0.06,0.2,12),steel);term.position.y=HEAD+2.75;plug.add(term);
scene.add(plug);

const gc=document.createElement('canvas');gc.width=gc.height=128;
{const x=gc.getContext('2d');const gr=x.createRadialGradient(64,64,0,64,64,64);
gr.addColorStop(0,'rgba(255,255,255,1)');gr.addColorStop(0.2,'rgba(200,230,255,0.9)');gr.addColorStop(0.5,'rgba(120,170,255,0.35)');gr.addColorStop(1,'rgba(80,120,255,0)');
x.fillStyle=gr;x.fillRect(0,0,128,128);}
const glowTex=new THREE.CanvasTexture(gc);
const spark=new THREE.Sprite(new THREE.SpriteMaterial({map:glowTex,blending:THREE.AdditiveBlending,depthWrite:false,depthTest:false,transparent:true}));
spark.position.set(0,HEAD-0.15,0.05);scene.add(spark);
const sparkLight=new THREE.PointLight(0xcfe6ff,0,8,1.5);sparkLight.position.set(0,HEAD-0.3,0.3);scene.add(sparkLight);
const fireLight=new THREE.PointLight(0xff7a1a,0,10,1.4);fireLight.position.set(0,3.6,0.6);scene.add(fireLight);
const boltGeo=new THREE.BufferGeometry();
boltGeo.setAttribute('position',new THREE.Float32BufferAttribute([0,HEAD-0.15,0, 0.06,HEAD-0.2,0.05, -0.05,HEAD-0.26,0.05, 0.05,HEAD-0.32,0.05, -0.03,HEAD-0.38,0.05],3));
const bolt=new THREE.Line(boltGeo,new THREE.LineBasicMaterial({color:0xffffff,transparent:true,depthTest:false}));scene.add(bolt);

const gasMat=new THREE.MeshStandardMaterial({color:0x3fa9ff,emissive:0x000000,transparent:true,opacity:0.3,depthWrite:false,roughness:1});
const gas=new THREE.Mesh(new THREE.CylinderGeometry(0.985,0.985,1,48),gasMat);scene.add(gas);

const piston=new THREE.Group();
const pBody=new THREE.Mesh(new THREE.CylinderGeometry(0.98,0.98,1.0,64),metal);piston.add(pBody);
for(let i=0;i<3;i++){const ring=new THREE.Mesh(new THREE.TorusGeometry(0.985,0.025,8,64),dark);ring.rotation.x=Math.PI/2;ring.position.y=0.38-i*0.12;piston.add(ring);}
const pin=new THREE.Mesh(new THREE.CylinderGeometry(0.16,0.16,1.6,24),steel);pin.rotation.x=Math.PI/2;piston.add(pin);
scene.add(piston);

const rod=new THREE.Group();
const beam=new THREE.Mesh(new THREE.BoxGeometry(0.3,L,0.22),steel);beam.position.y=L/2;rod.add(beam);
const smallEnd=new THREE.Mesh(new THREE.CylinderGeometry(0.27,0.27,0.26,32),steel);smallEnd.rotation.x=Math.PI/2;smallEnd.position.y=L;rod.add(smallEnd);
const bigEnd=new THREE.Mesh(new THREE.CylinderGeometry(0.42,0.42,0.28,32),steel);bigEnd.rotation.x=Math.PI/2;rod.add(bigEnd);
scene.add(rod);

const crank=new THREE.Group();
const journal=new THREE.Mesh(new THREE.CylinderGeometry(0.26,0.26,3.0,32),steel);journal.rotation.x=Math.PI/2;crank.add(journal);
const cpin=new THREE.Mesh(new THREE.CylinderGeometry(0.22,0.22,0.9,24),steel);cpin.rotation.x=Math.PI/2;cpin.position.y=R;crank.add(cpin);
for(const z of [-0.3,0.3]){
  const shape=new THREE.Shape();
  shape.absarc(0,-0.15,0.95,Math.PI*1.05,Math.PI*1.95,false);
  shape.lineTo(0.38,R);shape.absarc(0,R,0.38,0,Math.PI,false);shape.lineTo(-0.9,-0.45);
  const web=new THREE.Mesh(new THREE.ExtrudeGeometry(shape,{depth:0.18,bevelEnabled:false,curveSegments:32}),dark);
  web.position.z=z>0?z:z-0.18;crank.add(web);
}
const mark=new THREE.Mesh(new THREE.BoxGeometry(0.08,0.5,0.02),new THREE.MeshBasicMaterial({color:0xff3b3b}));
mark.position.set(0,0.65,0.49);crank.add(mark);
const pulley=new THREE.Mesh(new THREE.CylinderGeometry(0.6,0.6,0.2,48),dark);pulley.rotation.x=Math.PI/2;pulley.position.z=1.35;crank.add(pulley);
const pmark=new THREE.Mesh(new THREE.BoxGeometry(0.08,0.45,0.02),new THREE.MeshBasicMaterial({color:0xff3b3b}));pmark.position.set(0,0.32,1.46);crank.add(pmark);
scene.add(crank);
const tdc=new THREE.Mesh(new THREE.ConeGeometry(0.1,0.25,12),new THREE.MeshBasicMaterial({color:0xffffff}));
tdc.rotation.z=Math.PI;tdc.position.set(0,0.8,1.46);scene.add(tdc);

function mulberry32(a){return function(){a|=0;a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296;}}
const rnd=mulberry32(14);
const N=70;
const partMat=new THREE.MeshBasicMaterial({color:0x6cc4ff,transparent:true,opacity:0.95});
const partGeo=new THREE.SphereGeometry(0.075,10,8);
const parts=[];
for(let i=0;i<N;i++){
  const m=new THREE.Mesh(partGeo,partMat);scene.add(m);
  const a=rnd()*Math.PI*2,rr=Math.sqrt(rnd())*0.85;
  parts.push({m,s:i/N,hx:Math.cos(a)*rr,hz:Math.sin(a)*rr,hy:0.08+rnd()*0.84,j:rnd()});
}
function bez(a,c,b,u,out){const k=1-u;out.set(k*k*a.x+2*k*u*c.x+u*u*b.x,k*k*a.y+2*k*u*c.y+u*u*b.y,k*k*a.z+2*k*u*c.z+u*u*b.z);}
const PA=new THREE.Vector3(-2.7,HEAD+1.35,0),PC=new THREE.Vector3(-0.6,HEAD+1.2,0),PG=new THREE.Vector3(-0.5,HEAD-0.12,0);
const EA=new THREE.Vector3(2.7,HEAD+1.35,0),EC=new THREE.Vector3(0.6,HEAD+1.2,0),EG=new THREE.Vector3(0.5,HEAD-0.12,0);
const clamp=(x,a,b)=>Math.min(b,Math.max(a,x));
const smooth=x=>x*x*(3-2*x);

const elName=document.getElementById('strokeName'),elIdx=document.getElementById('strokeIdx'),elAng=document.getElementById('angNum');
const fills=[...document.querySelectorAll('.seg .fill')];
const elVi=document.getElementById('vi'),elVe=document.getElementById('ve');
const names=['进气','压缩','做功','排气'],cols=['#3fa9ff','#8e9bff','#ff8a1f','#aab3bd'];
const cBlue=new THREE.Color(0x3fa9ff),cDeep=new THREE.Color(0x4c6dff),cOr=new THREE.Color(0xff8a1f),cRed=new THREE.Color(0xff4a10),cGray=new THREE.Color(0x8e959c);
const cP1=new THREE.Color(0x9fb4ff),cP2=new THREE.Color(0xffd27a),cP3=new THREE.Color(0x9a9ea3),cP4=new THREE.Color(0xa7adb3);
const tmpC=new THREE.Color();

function setValveTag(el,open){el.textContent=open?'开':'关';el.style.background=open?'#2fbf71':'#3a434e';el.style.color=open?'#04130a':'#9aa6b3';}

function update(t){
  const th=720*clamp(t/window.DUR,0,1);
  const rad=th*Math.PI/180;
  const sx=R*Math.sin(rad),cy=R*Math.cos(rad);
  const yp=cy+Math.sqrt(L*L-sx*sx);
  crank.rotation.z=-rad;
  piston.position.set(0,yp,0);
  rod.position.set(sx,cy,0);
  rod.rotation.z=-Math.atan2(sx,yp-cy);
  rod.rotation.z=Math.atan2(sx,yp-cy);
  const top=yp+0.5;

  const li=th<180?0.3*Math.sin(Math.PI*th/180):0;
  const le=th>540?0.3*Math.sin(Math.PI*(th-540)/180):0;
  vIn.g.position.y=HEAD-li;vEx.g.position.y=HEAD-le;
  setValveTag(elVi,li>0.005);setValveTag(elVe,le>0.005);

  const gh=HEAD-top;gas.scale.y=Math.max(gh,0.001);gas.position.y=top+gh/2;
  const st=Math.min(3,Math.floor(th/180));const f=(th-st*180)/180;
  let gOp=0.3,emis=0;
  if(st===0){tmpC.copy(cBlue);gOp=0.08+0.22*smooth(f);}
  else if(st===1){tmpC.copy(cBlue).lerp(cDeep,f);gOp=0.3+0.2*f;}
  else if(st===2){const b=th<362?0:Math.exp(-(th-362)/70);tmpC.copy(cRed).lerp(cOr,clamp((th-362)/40,0,1)).lerp(cGray,clamp(f*1.1-0.2,0,1)*0.8);gOp=0.35+0.4*b;emis=b;}
  else {tmpC.copy(cGray);gOp=0.35*(1-smooth(f))+0.05;}
  gasMat.color.copy(tmpC);gasMat.emissive.copy(tmpC).multiplyScalar(emis*1.2);gasMat.opacity=gOp;
  gas.visible=gh>0.01;

  const sp=Math.exp(-Math.pow((th-358)/5,2));
  spark.scale.setScalar(0.2+1.6*sp);spark.material.opacity=sp;spark.visible=sp>0.01;
  bolt.material.opacity=sp;bolt.visible=sp>0.2;
  sparkLight.intensity=sp*40;
  const fire=th>360&&th<540?Math.exp(-(th-362)/60)*clamp((th-358)/6,0,1):0;
  fireLight.intensity=fire*60;fireLight.position.y=(top+HEAD)/2;

  if(st<=1) tmpC.copy(cBlue).lerp(cP1,st===1?f:0);
  else if(st===2) tmpC.copy(cP2).lerp(cOr,clamp((th-370)/40,0,1)).lerp(cP3,clamp(f*1.1-0.15,0,1));
  else tmpC.copy(cP4);
  partMat.color.copy(tmpC);
  for(const p of parts){
    const hy=top+0.06+p.hy*Math.max(gh-0.12,0.02);
    const wob=0.04*Math.sin(th*0.09+p.j*20);
    let vis=true;const pos=p.m.position;
    if(st===0){
      const u=clamp((f-0.62*p.s)/0.38,0,1);
      if(u<=0)vis=false;
      else if(u<0.5)bez(PA,PC,PG,u/0.5,pos);
      else{const k=smooth((u-0.5)/0.5);pos.set(PG.x+(p.hx-PG.x)*k,PG.y+(hy-PG.y)*k,PG.z+(p.hz-PG.z)*k);}
    } else if(st===3){
      const u=clamp((f-0.62*p.s)/0.38,0,1);
      if(u>=1)vis=false;
      else if(u<0.5){const k=smooth(u/0.5);pos.set(p.hx+(EG.x-p.hx)*k,hy+(EG.y-hy)*k,p.hz+(EG.z-p.hz)*k);}
      else bez(EG,EC,EA,(u-0.5)/0.5,pos);
    } else {
      pos.set(p.hx+wob*(st===2?2.5:1),hy,p.hz);
    }
    p.m.visible=vis;
  }
  partMat.opacity=st===2?0.95:0.9;

  elName.textContent=names[st];elName.style.color=cols[st];
  elIdx.textContent='第 '+(st+1)+' 冲程 / 4　·　曲轴第 '+(th<360?1:2)+' 圈';
  elAng.textContent=Math.round(th)+'°';
  fills.forEach((el,i)=>{el.style.width=(clamp((th-i*180)/180,0,1)*100)+'%';});
}

window.seek=async(t)=>{update(t);renderer.render(scene,camera);};
await document.fonts.ready;
await window.seek(0);
window.READY=true;
</script>
</body>
</html>
```