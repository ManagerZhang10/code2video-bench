改动：把进气/压缩阶段的淡黄色火焰球改成「压缩气体」，使其透明度与颜色随活塞高度变化（不再在进气/压缩阶段把画面糊成一团白黄），并加强剖视结构与火花-燃烧的清晰度。

```html
<!DOCTYPE html>
<html lang="zh">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
  html,body{margin:0;padding:0;width:100%;height:100%;overflow:hidden;background:#0a0e16;font-family:"PingFang SC","Microsoft YaHei",system-ui,sans-serif;-webkit-font-smoothing:antialiased}
  #gl{position:fixed;inset:0;width:100%;height:100%;display:block}
  .hud{position:fixed;z-index:5;pointer-events:none;color:#eaf0ff}
  .tl{top:34px;left:38px}
  .tag{font-size:20px;letter-spacing:2px;color:#8a97b3;font-weight:600}
  h1{margin:10px 0 0;font-size:84px;font-weight:800;letter-spacing:4px;line-height:1;color:#f2f6ff}
  .sub{margin-top:16px;font-size:30px;font-weight:500;color:#aeb8d4;letter-spacing:1px}
  .sub .hl{color:#ff5240;font-weight:800}
  .badge{top:40px;right:40px;width:300px;background:linear-gradient(160deg,rgba(20,28,46,.92),rgba(10,14,24,.92));border:1px solid rgba(120,140,180,.28);border-radius:20px;padding:24px 26px;box-shadow:0 18px 50px rgba(0,0,0,.5)}
  .badge .blabel{font-size:19px;color:#8592ad;letter-spacing:3px}
  .badge .bname{font-size:44px;font-weight:800;margin:6px 0 4px;letter-spacing:2px}
  .badge .bdeg{font-size:76px;font-weight:800;font-variant-numeric:tabular-nums;letter-spacing:-1px;line-height:1}
  .bar{margin-top:16px;height:10px;background:rgba(120,140,180,.2);border-radius:6px;overflow:hidden}
  .bar i{display:block;height:100%;width:0;border-radius:6px;background:#ffb020}
  .stroke-legend{bottom:38px;left:50%;transform:translateX(-50%);display:flex;gap:12px;flex-wrap:wrap;justify-content:center;width:900px}
  .stroke-legend .item{flex:1;min-width:150px;background:rgba(14,20,34,.82);border:1px solid rgba(120,140,180,.22);border-radius:14px;padding:12px 10px;text-align:center;color:#7f8caa}
  .stroke-legend .item .n{font-size:18px;letter-spacing:2px;font-weight:600}
  .stroke-legend .item .dot{width:12px;height:12px;border-radius:50%;display:inline-block;margin-right:8px;vertical-align:middle;background:#333}
  .stroke-legend .item.active{transform:translateY(-6px);color:#fff;box-shadow:0 14px 34px rgba(0,0,0,.5)}
  .gate{top:50%;left:50%;transform:translate(-50%,-50%);text-align:center;width:1080px;opacity:0;transition:opacity .5s}
  .gate .g1{font-size:64px;font-weight:800;letter-spacing:6px}
  .gate .g2{margin-top:10px;font-size:26px;color:#8a97b3;letter-spacing:2px}
</style>
</head>
<body>
<canvas id="gl"></canvas>

<div class="hud tl">
  <div class="tag">14 — 测试 · 三维机械</div>
  <h1>四冲程</h1>
  <div class="sub">一个活塞，<span class="hl">曲轴转两圈</span></div>
</div>

<div class="hud badge">
  <div class="blabel">当前冲程</div>
  <div class="bname" id="bname">进气</div>
  <div class="bdeg" id="bdeg">0°</div>
  <div class="bar"><i id="bar"></i></div>
</div>

<div class="hud stroke-legend" id="legend">
  <div class="item" data-i="0"><span class="dot" style="background:#3aa0ff"></span><span class="n">进气</span></div>
  <div class="item" data-i="1"><span class="dot" style="background:#c9a24a"></span><span class="n">压缩</span></div>
  <div class="item" data-i="2"><span class="dot" style="background:#ff7a1a"></span><span class="n">做功</span></div>
  <div class="item" data-i="3"><span class="dot" style="background:#9aa6b4"></span><span class="n">排气</span></div>
</div>

<div class="hud gate" id="gate">
  <div class="g1">READY</div>
  <div class="g2">引擎初始化中</div>
</div>

<script type="importmap">
{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js","three/addons/":"https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/"}}
</script>
<script type="module">
import * as THREE from 'three';

const DUR = 10;
const TAU = Math.PI*2;
window.DUR = DUR;

/* ---------- 几何参数 ---------- */
const R=0.7, L=2.6, BORE=1.05, CHAMBER=0.5, CR=1.9, CAMBASE=3.3;
const PIST_H=1.1, PIST_TOP=0.5;
function pistonY(a){const th=a*TAU/360;return CR+R*(Math.cos(th)+Math.sqrt((L/R)**2-Math.sin(th)**2));}

/* ---------- 渲染器 / 场景 ---------- */
const canvas=document.getElementById('gl');
const renderer=new THREE.WebGLRenderer({canvas,antialias:true,alpha:true});
renderer.setPixelRatio(Math.min(devicePixelRatio,2));
renderer.setSize(innerWidth,innerHeight,false);
renderer.toneMapping=THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure=1.1;
renderer.setClearColor(0x0a0e16,1);

const scene=new THREE.Scene();
scene.background=new THREE.Color(0x0a0e16);
scene.fog=new THREE.Fog(0x0a0e16,12,26);

const camera=new THREE.PerspectiveCamera(40,innerWidth/innerHeight,0.1,100);
const TARGET=new THREE.Vector3(0,2.0,0);
const CAMPOS=new THREE.Vector3(0.2,2.9,10.8);
camera.position.copy(CAMPOS);
camera.lookAt(TARGET);

function resize(){camera.aspect=innerWidth/innerHeight;camera.updateProjectionMatrix();renderer.setSize(innerWidth,innerHeight,false);}
addEventListener('resize',resize);resize();

/* ---------- 灯光 ---------- */
scene.add(new THREE.AmbientLight(0x33405a,0.95));
const key=new THREE.DirectionalLight(0xffffff,1.5);key.position.set(5,8,9);scene.add(key);
const fill=new THREE.DirectionalLight(0x88a6ff,0.7);fill.position.set(-8,4,5);scene.add(fill);
const rim=new THREE.DirectionalLight(0xffb070,0.4);rim.position.set(-2,4,-9);scene.add(rim);
const sparkLight=new THREE.PointLight(0xffb347,0,9,2);sparkLight.position.set(0,CAMBASE-0.3,0.35);scene.add(sparkLight);
const gasLight=new THREE.PointLight(0x88bbff,0,7,2);gasLight.position.set(0,2.2,0.3);scene.add(gasLight);

/* ---------- 材质 ---------- */
const mPiston=new THREE.MeshStandardMaterial({color:0xc2c8d2,metalness:0.88,roughness:0.32});
const mPistonTop=new THREE.MeshStandardMaterial({color:0xd7dce3,metalness:0.85,roughness:0.3});
const mRod=new THREE.MeshStandardMaterial({color:0x98a2af,metalness:0.9,roughness:0.28});
const mCrank=new THREE.MeshStandardMaterial({color:0x585f6c,metalness:0.85,roughness:0.4});
const mHub=new THREE.MeshStandardMaterial({color:0x3a4150,metalness:0.8,roughness:0.45});
const mCylOut=new THREE.MeshStandardMaterial({color:0x5a6474,metalness:0.6,roughness:0.5,side:THREE.DoubleSide});
const mBore=new THREE.MeshStandardMaterial({color:0x14181f,metalness:0.4,roughness:0.8,side:THREE.DoubleSide});
const mBlock=new THREE.MeshStandardMaterial({color:0x2b3340,metalness:0.7,roughness:0.55,side:THREE.DoubleSide});
const mBlockIn=new THREE.MeshStandardMaterial({color:0x1a212c,metalness:0.5,roughness:0.7,side:THREE.DoubleSide});
const mHead=new THREE.MeshStandardMaterial({color:0x39414f,metalness:0.7,roughness:0.5});
const mHeadIn=new THREE.MeshStandardMaterial({color:0x161c26,metalness:0.5,roughness:0.7,side:THREE.DoubleSide});
const mPort=new THREE.MeshStandardMaterial({color:0x222a38,metalness:0.5,roughness:0.6,side:THREE.DoubleSide});
const mValveIn=new THREE.MeshStandardMaterial({color:0xdfe4ec,metalness:0.95,roughness:0.25});
const mValveEx=new THREE.MeshStandardMaterial({color:0xc48a52,metalness:0.9,roughness:0.3});
const mSpring=new THREE.MeshStandardMaterial({color:0x7c8592,metalness:0.9,roughness:0.4});
const mPlug=new THREE.MeshStandardMaterial({color:0xe8ebef,metalness:0.3,roughness:0.5});
const mPlugHex=new THREE.MeshStandardMaterial({color:0x8a93a2,metalness:0.8,roughness:0.4});
const mPlugTip=new THREE.MeshStandardMaterial({color:0xff5230,emissive:0xff5230,emissiveIntensity:0,metalness:0.2,roughness:0.4});
// 压缩气体（半透明蓝黄渐变）
const mGas=new THREE.MeshBasicMaterial({color:0x7fb0ff,transparent:true,opacity:0,depthWrite:false,blending:THREE.AdditiveBlending});
// 火花闪光（很小）
const mFlash=new THREE.MeshBasicMaterial({color:0xfff2c0,transparent:true,opacity:0,depthWrite:false,blending:THREE.AdditiveBlending});
// 火焰（橙红，小范围，做功能量释放）
const mFlame=new THREE.MeshBasicMaterial({color:0xff6a1a,transparent:true,opacity:0,depthWrite:false,blending:THREE.AdditiveBlending});
// 燃烧后气体（灰蓝，排出前）
const mBurnGas=new THREE.MeshBasicMaterial({color:0xb97b3a,transparent:true,opacity:0,depthWrite:false,blending:THREE.AdditiveBlending});
const mGround=new THREE.MeshStandardMaterial({color:0x0c1018,metalness:0.1,roughness:0.95});

/* ---------- 曲轴箱（剖视，正面切面） ---------- */
{
  const box=new THREE.Mesh(new THREE.BoxGeometry(3.2,2.3,2.4),mBlock);box.position.set(0,-0.15,0);scene.add(box);
  const inset=new THREE.Mesh(new THREE.BoxGeometry(2.7,1.95,1.98),mBlockIn);inset.position.set(0,-0.15,0.21);scene.add(inset);
  const face=new THREE.Mesh(new THREE.BoxGeometry(2.7,1.95,0.02),new THREE.MeshStandardMaterial({color:0x10141c,metalness:0.3,roughness:0.9}));face.position.set(0,-0.15,1.21);scene.add(face);
}

/* ---------- 曲轴 ---------- */
const crankGroup=new THREE.Group();
{
  const journal=new THREE.Mesh(new THREE.CylinderGeometry(0.32,0.32,1.5,28),mHub);journal.rotation.x=Math.PI/2;crankGroup.add(journal);
  const arm=new THREE.Mesh(new THREE.BoxGeometry(0.95,R+0.2,0.5),mCrank);arm.position.set(0,R/2,0);crankGroup.add(arm);
  const cw=new THREE.Mesh(new THREE.BoxGeometry(1.15,0.75,0.5),mHub);cw.position.set(0,-(R/2+0.15),0);crankGroup.add(cw);
  const pin=new THREE.Mesh(new THREE.CylinderGeometry(0.22,0.22,0.7,24),mCrank);pin.rotation.x=Math.PI/2;pin.position.set(0,R,0);crankGroup.add(pin);
  const face=new THREE.Mesh(new THREE.CylinderGeometry(0.5,0.5,0.06,28),mCrank);face.rotation.x=Math.PI/2;face.position.set(0,0,0.78);crankGroup.add(face);
}
scene.add(crankGroup);

/* ---------- 气缸（剖视：左右半壁 + 背面） ---------- */
{
  const cylLen=CR+0.8, cylY=CR/2+0.25;
  const outer=new THREE.Mesh(new THREE.CylinderGeometry(BORE+0.18,BORE+0.18,cylLen,48,1,true),mCylOut);
  outer.position.set(0,cylY,0);scene.add(outer);
  const inner=new THREE.Mesh(new THREE.CylinderGeometry(BORE,BORE,cylLen-0.05,48,1,true),mBore);
  inner.position.set(0,cylY,0);scene.add(inner);
  const top=new THREE.Mesh(new THREE.RingGeometry(BORE,BORE+0.18,48),mCylOut);
  top.rotation.x=-Math.PI/2;top.position.set(0,cylY+cylLen/2,0);scene.add(top);
  const bot=new THREE.Mesh(new THREE.RingGeometry(BORE,BORE+0.18,48),mCylOut);
  bot.rotation.x=Math.PI/2;bot.position.set(0,cylY-cylLen/2,0);scene.add(bot);
}

/* ---------- 缸盖（剖视） ---------- */
{
  const hg=new THREE.Group();
  const topCap=new THREE.Mesh(new THREE.BoxGeometry(2.6,0.18,2.0),mHead);topCap.position.y=0.30;hg.add(topCap);
  const halfL=new THREE.Mesh(new THREE.BoxGeometry(0.7,0.55,1.9),mHead);halfL.position.set(-0.78,0,0);hg.add(halfL);
  const halfR=new THREE.Mesh(new THREE.BoxGeometry(0.7,0.55,1.9),mHead);halfR.position.set(0.78,0,0);hg.add(halfR);
  const back=new THREE.Mesh(new THREE.BoxGeometry(0.86,0.55,0.12),mHeadIn);back.position.set(0,0,-0.92);hg.add(back);
  const floor=new THREE.Mesh(new THREE.BoxGeometry(0.86,0.06,1.8),mHeadIn);floor.position.set(0,-0.24,0);hg.add(floor);
  hg.position.set(0,CR+0.2,0);
  scene.add(hg);
}

/* ---------- 进/排气道 ---------- */
{
  const inPipe=new THREE.Mesh(new THREE.CylinderGeometry(0.22,0.24,1.3,20,1,true),mPort);
  inPipe.rotation.z=0.6;inPipe.position.set(-0.62,CR+0.55,0.35);scene.add(inPipe);
  const inEnd=new THREE.Mesh(new THREE.TorusGeometry(0.22,0.04,10,20),mPort);
  inEnd.position.set(-0.62,CR+0.55,1.0);inEnd.rotation.y=0;scene.add(inEnd);

  const exPipe=new THREE.Mesh(new THREE.CylinderGeometry(0.22,0.24,1.3,20,1,true),mPort);
  exPipe.rotation.z=-0.6;exPipe.position.set(0.62,CR+0.55,0.35);scene.add(exPipe);
  const exEnd=new THREE.Mesh(new THREE.TorusGeometry(0.22,0.04,10,20),mPort);
  exEnd.position.set(0.62,CR+0.55,1.0);exEnd.rotation.y=0;scene.add(exEnd);
}

/* ---------- 气门 ---------- */
const valveIn=new THREE.Group();
const valveEx=new THREE.Group();
function buildValve(mat){
  const g=new THREE.Group();
  const head=new THREE.Mesh(new THREE.CylinderGeometry(0.28,0.32,0.09,28),mat);g.add(head);
  const stem=new THREE.Mesh(new THREE.CylinderGeometry(0.06,0.06,1.0,16),mat);stem.position.y=0.52;g.add(stem);
  const spring=new THREE.Mesh(new THREE.CylinderGeometry(0.16,0.16,0.55,20,1,true),mSpring);spring.position.y=0.75;g.add(spring);
  const retainer=new THREE.Mesh(new THREE.CylinderGeometry(0.2,0.2,0.06,20),mSpring);retainer.position.y=1.05;g.add(retainer);
  return g;
}
valveIn.add(buildValve(mValveIn));valveIn.position.set(-0.42,CR+0.15,0.05);
valveEx.add(buildValve(mValveEx));valveEx.position.set(0.42,CR+0.15,0.05);
scene.add(valveIn,valveEx);

/* ---------- 火花塞 ---------- */
const plugGroup=new THREE.Group();
const plugTipMesh=new THREE.Mesh(new THREE.CylinderGeometry(0.05,0.05,0.06,12),mPlugTip);
{
  const g=new THREE.Group();
  const insu=new THREE.Mesh(new THREE.CylinderGeometry(0.1,0.1,0.35,16),mPlug);g.add(insu);
  const body=new THREE.Mesh(new THREE.CylinderGeometry(0.13,0.13,0.2,20),mPlug);body.position.y=-0.26;g.add(body);
  const hex=new THREE.Mesh(new THREE.CylinderGeometry(0.15,0.15,0.1,6),mPlugHex);hex.position.y=-0.44;g.add(hex);
  plugTipMesh.position.y=-0.52;g.add(plugTipMesh);
  plugGroup.add(g);
  plugGroup.position.set(0,CAMBASE+0.5,0.2);
  scene.add(plugGroup);
}

/* ---------- 活塞 / 连杆 ---------- */
const piston=new THREE.Group();
{
  const p=new THREE.Mesh(new THREE.CylinderGeometry(BORE-0.04,BORE-0.04,PIST_H,48),mPiston);piston.add(p);
  const top=new THREE.Mesh(new THREE.CylinderGeometry(BORE-0.04,BORE-0.04,0.05,48),mPistonTop);top.position.y=PIST_TOP/2;piston.add(top);
  for(let i=0;i<3;i++){
    const g=new THREE.Mesh(new THREE.TorusGeometry(BORE-0.06,0.02,8,40),new THREE.MeshStandardMaterial({color:0x4a5260,metalness:0.9,roughness:0.4}));
    g.rotation.x=Math.PI/2;g.position.y=PIST_TOP/2-0.14-i*0.12;piston.add(g);
  }
  scene.add(piston);
}
const rod=new THREE.Group();
const rodMesh=new THREE.Mesh(new THREE.BoxGeometry(0.28,1,0.42),mRod);rod.add(rodMesh);
const rodBig=new THREE.Mesh(new THREE.CylinderGeometry(0.26,0.26,0.52,24),mCrank);rodBig.rotation.x=Math.PI/2;rod.add(rodBig);
scene.add(rod);

/* ---------- 气体/燃烧体积（限制在燃烧室内，不会糊屏） ---------- */
// 压缩气体：填充活塞顶到缸盖之间（蓝色→黄色，压缩度越高越亮）
const gasGeo=new THREE.CylinderGeometry(BORE*0.85,BORE*0.85,1,32,1,true);
const gas=new THREE.Mesh(gasGeo,mGas);
scene.add(gas);
// 火花闪光：火花塞尖端小闪光
const flash=new THREE.Mesh(new THREE.SphereGeometry(0.14,16,16),mFlash);
scene.add(flash);
// 火焰锥：从火花塞向下展开
const flame=new THREE.Mesh(new THREE.ConeGeometry(0.55,0.9,24,1,true),mFlame);
scene.add(flame);
// 燃烧后气体（橙红→灰）
const burnGas=new THREE.Mesh(new THREE.CylinderGeometry(BORE*0.85,BORE*0.85,1,32,1,true),mBurnGas);
scene.add(burnGas);

/* ---------- 气流粒子 ---------- */
function rand(n){const x=Math.sin(n*127.1+311.7)*43758.5453;return x-Math.floor(x);}
function lerpVec(arr,f){
  let fc = Math.max(0, Math.min(0.999, f));
  const n = arr.length;
  const seg = fc * (n-1);
  const i = Math.min(Math.floor(seg), n-2);
  const fr = seg - i;
  const a = arr[i], b = arr[i+1];
  return new THREE.Vector3(a[0]+(b[0]-a[0])*fr, a[1]+(b[1]-a[1])*fr, a[2]+(b[2]-a[2])*fr);
}
class Particles{
  constructor(count,color,pathArr){
    this.count=count;this.pathArr=pathArr;this.items=[];
    const geo=new THREE.SphereGeometry(0.07,10,10);
    const grp=new THREE.Group();
    for(let i=0;i<count;i++){
      const mat=new THREE.MeshBasicMaterial({color,transparent:true,opacity:0,blending:THREE.AdditiveBlending,depthWrite:false});
      const m=new THREE.Mesh(geo,mat);m.visible=false;grp.add(m);
      this.items.push({m,phase:rand(i*3+1),speed:rand(i*5+2),jitX:(rand(i*7+3)-0.5),jitZ:(rand(i*11+9)-0.5)});
    }
    scene.add(grp);this.grp=grp;
  }
  update(act,f){
    if(act<0.02){this.items.forEach(o=>{o.m.visible=false;o.m.material.opacity=0;});return;}
    for(let i=0;i<this.count;i++){
      const o=this.items[i];
      let local=(f+o.speed*0.4+o.phase)%1;
      const p=lerpVec(this.pathArr,local);
      p.x+=o.jitX*0.1;p.z+=o.jitZ*0.1;
      o.m.position.copy(p);o.m.visible=true;
      const fade=Math.sin(local*Math.PI);
      o.m.material.opacity=Math.min(1,act)*0.9*fade;
      const s=0.6+0.4*fade;o.m.scale.setScalar(s);
    }
  }
}
const inPathArr=[
  [-0.78,CR+0.95,0.85],[-0.6,CR+0.45,0.35],[-0.42,CR+0.1,0.05],
  [-0.2,CR-0.35,0.05],[0,0.95,0.05],[0,0.6,0.05]
];
const exPathArr=[
  [0,0.95,0.05],[0.2,CR-0.35,0.05],[0.42,CR+0.1,0.05],
  [0.6,CR+0.45,0.35],[0.78,CR+0.95,0.85]
];
const inP=new Particles(28,0x54c8ff,inPathArr);
const exP=new Particles(24,0x9aa6b4,exPathArr);

/* ---------- 曲轴转角表盘 ---------- */
const dial=new THREE.Group();
const dialPivot=new THREE.Group();
{
  const base=new THREE.Mesh(new THREE.CylinderGeometry(0.55,0.55,0.05,48),new THREE.MeshStandardMaterial({color:0x1a2230,metalness:0.4,roughness:0.6}));
  dial.add(base);
  const ring=new THREE.Mesh(new THREE.TorusGeometry(0.48,0.035,12,60),new THREE.MeshBasicMaterial({color:0xffb020}));
  ring.rotation.x=Math.PI/2;dial.add(ring);
  for(let i=0;i<12;i++){
    const a=i/12*TAU;
    const tick=new THREE.Mesh(new THREE.BoxGeometry(0.025,0.1,0.02),new THREE.MeshBasicMaterial({color:i%3===0?0xffffff:0x6b7790}));
    tick.position.set(Math.sin(a)*0.42,Math.cos(a)*0.42,0.03);tick.rotation.z=-a;dial.add(tick);
  }
  const needle=new THREE.Mesh(new THREE.ConeGeometry(0.06,0.46,12),new THREE.MeshBasicMaterial({color:0xff5240}));
  needle.rotation.z=-Math.PI/2;needle.position.set(0,0.22,0.05);dialPivot.add(needle);
  const hub=new THREE.Mesh(new THREE.CylinderGeometry(0.09,0.09,0.09,20),new THREE.MeshBasicMaterial({color:0xfff2cc}));
  hub.position.z=0.05;dial.add(hub);
  dial.add(dialPivot);
  dial.position.set(2.1,3.3,1.4);
  dial.rotation.x=-0.28;
  scene.add(dial);
}

/* ---------- 地面 ---------- */
{
  const g=new THREE.Mesh(new THREE.PlaneGeometry(40,40),mGround);g.rotation.x=-Math.PI/2;g.position.y=-1.45;scene.add(g);
  const grid=new THREE.GridHelper(40,40,0x2a3446,0x18202e);grid.position.y=-1.44;scene.add(grid);
}

/* ---------- 冲程颜色 ---------- */
const SC=[
  {name:'进气',css:'#3aa0ff'},
  {name:'压缩',css:'#d9b23e'},
  {name:'做功',css:'#ff7a1a'},
  {name:'排气',css:'#9aa6b4'}
];
const strokeOf=a=>a<180?0:a<360?1:a<540?2:3;
function gate(a,center,half){
  let d=Math.abs(a-center);
  if(d>180)d=360-d;
  if(d>half)return 0;
  return 1-0.5*(1-Math.cos(Math.PI*(1-d/half)));
}

/* ---------- HUD ---------- */
const bname=document.getElementById('bname'),bdeg=document.getElementById('bdeg'),bar=document.getElementById('bar');
const legend=document.getElementById('legend'),legendItems=[...legend.children];
const gateEl=document.getElementById('gate');
let lastStroke=-1;

/* ---------- 主更新 ---------- */
function update(t){
  const a=(t/DUR)*720;
  const stroke=strokeOf(a);

  // 曲轴 & 活塞 & 连杆
  crankGroup.rotation.z=-a*TAU/360;
  const y=pistonY(a);
  piston.position.set(0,y,0);
  const theta=-a*TAU/360;
  const px=0, py=y-PIST_TOP/2;
  const cx=R*Math.sin(theta), cy=R*Math.cos(theta);
  const len=Math.hypot(cx-px,cy-py);
  rod.position.set(px,py,0);
  rodMesh.position.y=len/2;
  rodMesh.scale.y=len;
  rod.rotation.z=Math.atan2(cx-px,cy-py);
  rodBig.position.y=len;

  // 气门开闭
  const liftIn=0.30*gate(a,90,100);
  const liftEx=0.30*gate(a,630,100);
  valveIn.children[0].position.y=-liftIn;
  valveEx.children[0].position.y=-liftEx;

  // ---- 气体可视化 ----
  const pistonTop = y + PIST_TOP/2;  // 活塞顶面 y
  const headBottom = CR + 0.05;      // 缸盖内底 y
  const gasH = Math.max(0.05, headBottom - pistonTop);
  const gasCenterY = (headBottom + pistonTop) / 2;

  // 进气阶段（0-180）：蓝色混合气，透明度随活塞下降增加
  const inPhase = gate(a,90,90);
  // 压缩阶段（180-360）：气体被压缩，颜色从蓝→黄，亮度增加
  const compPhase = gate(a,270,90);
  // 做功阶段（360-540）：燃烧，橙红色，火花塞闪光
  const burnPhase = Math.max(0, 1 - Math.max(0,(a-360))/120);
  const sparkT = gate(a,360,25);
  // 排气阶段（540-720）：灰褐色废气，透明度递减
  const exPhase = Math.max(0, 1 - Math.max(0,(a-540))/100);

  // 压缩气体（蓝→黄）
  const gasIntensity = Math.max(inPhase*0.5, compPhase*0.8);
  mGas.opacity = gasIntensity * 0.45;
  mGas.color.setHex(compPhase>0.3 ? 0xd4a844 : 0x6aacee);
  gas.scale.set(1, gasH, 1);
  gas.position.set(0, gasCenterY, 0.02);
  gas.visible = gasIntensity > 0.03;

  // 火花塞闪光
  flash.position.set(0, CAMBASE - 0.42, 0.08);
  flash.scale.setScalar(0.5 + sparkT * 2.5);
  mFlash.opacity = sparkT * 0.95;
  plugTipMesh.material.emissiveIntensity = sparkT * 3.5 + burnPhase * 2.0;
  sparkLight.intensity = (sparkT * 10 + burnPhase * 5);
  sparkLight.color.setHex(sparkT>0.5 ? 0xffe8aa : 0xff6a1a);

  // 火焰锥（做功阶段前 120° 内）
  flame.position.set(0, gasCenterY + gasH*0.3, 0.02);
  flame.scale.set(1 + burnPhase*0.6, 0.8 + burnPhase*1.2, 1 + burnPhase*0.6);
  flame.rotation.x = Math.PI; // 尖端朝下
  mFlame.opacity = burnPhase * 0.7;
  flame.visible = burnPhase > 0.05;

  // 燃烧后气体（橙红，做功阶段）
  burnGas.scale.set(1, gasH * (1 + burnPhase*0.5), 1);
  burnGas.position.set(0, gasCenterY, 0.02);
  mBurnGas.opacity = burnPhase * 0.35;
  mBurnGas.color.setHex(0xcc5520);
  burnGas.visible = burnPhase > 0.05;

  // 排气阶段气体（灰）
  if(exPhase > 0.05 && burnPhase < 0.1){
    mBurnGas.opacity = exPhase * 0.25;
    mBurnGas.color.setHex(0x7a7a72);
    burnGas.visible = true;
  }

  // 气体内光
  gasLight.intensity = Math.max(inPhase*1.5, compPhase*1.0, burnPhase*4.0, exPhase*0.5);
  gasLight.color.setHex(burnPhase>0.3 ? 0xff8844 : 0x66aaff);

  // 气流粒子
  const inAct = gate(a, 90, 80);
  const exAct = gate(a, 630, 80);
  inP.update(inAct, a/180);
  exP.update(exAct, Math.max(0,(a-540))/180);

  // 表盘
  dialPivot.rotation.z = -a*TAU/360;

  // 固定机位，微视差
  const sw = Math.sin(t*TAU/DUR)*0.1;
  camera.position.set(CAMPOS.x+sw, CAMPOS.y, CAMPOS.z);
  camera.lookAt(TARGET);

  // HUD
  bdeg.textContent = Math.round(a) + '°';
  if(stroke !== lastStroke){
    lastStroke = stroke;
    bname.textContent = SC[stroke].name;
    bname.style.color = SC[stroke].css;
    legendItems.forEach((el,i)=>{
      el.classList.toggle('active',i===stroke);
      if(i===stroke){
        el.style.background='linear-gradient(160deg,'+SC[stroke].css+'33,rgba(10,14,24,.9))';
        el.style.borderColor=SC[stroke].css;
      }else{
        el.style.background='rgba(14,20,34,.82)';
        el.style.borderColor='rgba(120,140,180,.22)';
      }
    });
  }
  bar.style.width=(a/720*100)+'%';
  bar.style.background=SC[stroke].css;
}

/* ---------- 求值入口 ---------- */
window.seek=async function(t){
  t=Math.max(0,Math.min(DUR,t));
  update(t);
  renderer.render(scene,camera);
};

/* ---------- 就绪 ---------- */
await new Promise(r=>requestAnimationFrame(r));
update(0);
renderer.render(scene,camera);
gateEl.style.opacity=0;
window.READY=true;
</script>
</body>
</html>
```