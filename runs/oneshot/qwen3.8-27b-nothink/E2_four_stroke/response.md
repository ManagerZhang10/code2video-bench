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
  .stroke-legend .item{flex:1;min-width:150px;background:rgba(14,20,34,.82);border:1px solid rgba(120,140,180,.22);border-radius:14px;padding:12px 10px;text-align:center;transition:all .1s;color:#7f8caa}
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
function lerpAngle(a,b,t){let d=((b-a)%TAU+TAU)%TAU;return a+((t<0.5)?d:d-TAU)*t;}

/* ---------- 渲染器 / 场景 ---------- */
const canvas=document.getElementById('gl');
const renderer=new THREE.WebGLRenderer({canvas,antialias:true,alpha:true});
renderer.setPixelRatio(Math.min(devicePixelRatio,2));
renderer.setSize(innerWidth,innerHeight,false);
renderer.toneMapping=THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure=1.15;
renderer.setClearColor(0x000000,0);

const scene=new THREE.Scene();
scene.background=new THREE.Color(0x0a0e16);
scene.fog=new THREE.Fog(0x0a0e16,9,20);

const camera=new THREE.PerspectiveCamera(42,innerWidth/innerHeight,0.1,100);
const TARGET=new THREE.Vector3(0,2.15,0);
const CAMPOS=new THREE.Vector3(6.8,3.9,9.2);
camera.position.copy(CAMPOS);
camera.lookAt(TARGET);

function resize(){camera.aspect=innerWidth/innerHeight;camera.updateProjectionMatrix();renderer.setSize(innerWidth,innerHeight,false);}
addEventListener('resize',resize);resize();

/* ---------- 灯光 ---------- */
scene.add(new THREE.AmbientLight(0x30394f,0.7));
const key=new THREE.DirectionalLight(0xffffff,1.5);key.position.set(6,9,8);scene.add(key);
const fill=new THREE.DirectionalLight(0x88a6ff,0.55);fill.position.set(-7,4,3);scene.add(fill);
const rim=new THREE.DirectionalLight(0xffb070,0.5);rim.position.set(-2,3,-8);scene.add(rim);
const sparkLight=new THREE.PointLight(0xffb347,0,7,2);sparkLight.position.set(0,CAMBASE+0.12,0);scene.add(sparkLight);

/* ---------- 材质 ---------- */
const mPiston=new THREE.MeshStandardMaterial({color:0xb9c0ca,metalness:0.85,roughness:0.34});
const mRod=new THREE.MeshStandardMaterial({color:0x98a2af,metalness:0.9,roughness:0.3});
const mCrank=new THREE.MeshStandardMaterial({color:0x585f6c,metalness:0.85,roughness:0.4});
const mHub=new THREE.MeshStandardMaterial({color:0x3a4150,metalness:0.8,roughness:0.45});
const mCylinder=new THREE.MeshStandardMaterial({color:0x5a6474,metalness:0.6,roughness:0.55,side:THREE.DoubleSide});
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
const mPlugTip=new THREE.MeshStandardMaterial({color:0xff5230,emissive:0xff5230,emissiveIntensity:0,metalness:0.2,roughness:0.4});
const mFlash=new THREE.MeshBasicMaterial({color:0xffb050,transparent:true,opacity:0});
const mFlame=new THREE.MeshStandardMaterial({color:0xff6a1a,emissive:0xff7a1a,emissiveIntensity:0,roughness:0.4,transparent:true,opacity:0});
const mGround=new THREE.MeshStandardMaterial({color:0x0c1018,metalness:0.1,roughness:0.95});

/* ---------- 曲轴箱 / 曲轴 ---------- */
const crankGroup=new THREE.Group();
{
  const box=new THREE.Mesh(new THREE.BoxGeometry(3.4,2.2,2.4),mBlock);box.position.set(0,-0.15,0);scene.add(box);
  const inset=new THREE.Mesh(new THREE.BoxGeometry(2.9,1.9,1.95),mBlockIn);inset.position.set(0,-0.15,0);scene.add(inset);
  const hole=new THREE.Mesh(new THREE.CylinderGeometry(1.15,1.15,2.0,32),mBlockIn);hole.position.set(0,-0.15,0);scene.add(hole);

  // 主轴颈
  const journal=new THREE.Mesh(new THREE.CylinderGeometry(0.3,0.3,1.5,28),mHub);journal.rotation.x=Math.PI/2;crankGroup.add(journal);
  // 曲柄臂（连杆侧）
  const arm=new THREE.Mesh(new THREE.BoxGeometry(0.95,R+0.2,0.5),mCrank);arm.position.set(0,R/2,0);crankGroup.add(arm);
  // 配重
  const cw=new THREE.Mesh(new THREE.BoxGeometry(1.15,0.75,0.5),mHub);cw.position.set(0,-(R/2+0.15),0);crankGroup.add(cw);
  // 曲柄销
  const pin=new THREE.Mesh(new THREE.CylinderGeometry(0.22,0.22,0.7,24),mCrank);pin.rotation.x=Math.PI/2;pin.position.set(0,R,0);crankGroup.add(pin);
  // 端面装饰
  const face=new THREE.Mesh(new THREE.CylinderGeometry(0.5,0.5,0.06,28),mCrank);face.rotation.x=Math.PI/2;face.position.set(0,0,0.78);crankGroup.add(face);
}
scene.add(crankGroup);

/* ---------- 气缸 ---------- */
{
  const cyl=new THREE.Mesh(new THREE.CylinderGeometry(BORE+0.16,BORE+0.16,CR+0.7,48,1,true),mCylinder);
  cyl.position.set(0,CR/2+0.2,0);scene.add(cyl);
  const bore=new THREE.Mesh(new THREE.CylinderGeometry(BORE,BORE,CR+0.6,48,1,true),mBore);
  bore.position.set(0,CR/2+0.2,0);scene.add(bore);
}

/* ---------- 缸盖 ---------- */
const headGroup=new THREE.Group();
{
  const hg=new THREE.Group();
  const shell=new THREE.Mesh(new THREE.CylinderGeometry(BORE+0.2,BORE+0.2,0.55,48),mHead);hg.add(shell);
  const cap=new THREE.Mesh(new THREE.CylinderGeometry(BORE+0.2,BORE+0.2,0.02,48),mHead);cap.position.y=0.28;hg.add(cap);
  const inner=new THREE.Mesh(new THREE.CylinderGeometry(BORE,BORE,0.5,48,1,true),mHeadIn);hg.add(inner);
  // 进/排气道（斜切）
  const ip=new THREE.Mesh(new THREE.CylinderGeometry(0.16,0.16,0.9,20),mPort);ip.rotation.z=0.5;ip.position.set(-0.55,0.4,0);hg.add(ip);
  const ep=new THREE.Mesh(new THREE.CylinderGeometry(0.16,0.16,0.9,20),mPort);ep.rotation.z=-0.5;ep.position.set(0.55,0.4,0);hg.add(ep);
  headGroup.position.set(0,CR+0.15,0);
  headGroup.add(hg);
  scene.add(headGroup);
}

/* ---------- 气门 ---------- */
const valveIn=new THREE.Group();
const valveEx=new THREE.Group();
function buildValve(mat){
  const g=new THREE.Group();
  const head=new THREE.Mesh(new THREE.CylinderGeometry(0.27,0.31,0.09,28),mat);g.add(head);
  const stem=new THREE.Mesh(new THREE.CylinderGeometry(0.06,0.06,1.0,16),mat);stem.position.y=0.52;g.add(stem);
  const spring=new THREE.Mesh(new THREE.CylinderGeometry(0.16,0.16,0.55,20,1,true),mSpring);spring.position.y=0.75;g.add(spring);
  const retainer=new THREE.Mesh(new THREE.CylinderGeometry(0.2,0.2,0.06,20),mSpring);retainer.position.y=1.05;g.add(retainer);
  return g;
}
valveIn.add(buildValve(mValveIn));valveIn.position.set(-0.4,CR,0);
valveEx.add(buildValve(mValveEx));valveEx.position.set(0.4,CR,0);
scene.add(valveIn,valveEx);

/* ---------- 火花塞 ---------- */
const plugGroup=new THREE.Group();
const plugTipMesh=new THREE.Mesh(new THREE.CylinderGeometry(0.05,0.05,0.05,12),mPlugTip);
{
  const g=new THREE.Group();
  const insu=new THREE.Mesh(new THREE.CylinderGeometry(0.09,0.09,0.35,16),mPlug);g.add(insu);
  const body=new THREE.Mesh(new THREE.CylinderGeometry(0.12,0.12,0.18,20),mPlug);body.position.y=-0.24;g.add(body);
  const hex=new THREE.Mesh(new THREE.CylinderGeometry(0.14,0.14,0.1,6),new THREE.MeshStandardMaterial({color:0x8a93a2,metalness:0.8,roughness:0.4}));hex.position.y=-0.4;g.add(hex);
  plugTipMesh.position.y=-0.42;g.add(plugTipMesh);
  plugGroup.add(g);
  plugGroup.position.set(0,CAMBASE+0.4,0);
  scene.add(plugGroup);
}

/* ---------- 活塞 / 连杆 ---------- */
const piston=new THREE.Group();
{
  const p=new THREE.Mesh(new THREE.CylinderGeometry(BORE-0.03,BORE-0.03,PIST_H,48),mPiston);piston.add(p);
  const top=new THREE.Mesh(new THREE.CylinderGeometry(BORE-0.03,BORE-0.03,0.04,48),new THREE.MeshStandardMaterial({color:0xd7dce3,metalness:0.85,roughness:0.3}));top.position.y=PIST_TOP/2;piston.add(top);
  for(let i=0;i<3;i++){const g=new THREE.Mesh(new THREE.TorusGeometry(BORE-0.05,0.02,8,40),new THREE.MeshStandardMaterial({color:0x4a5260,metalness:0.9,roughness:0.4}));g.rotation.x=Math.PI/2;g.position.y=PIST_TOP/2-0.12-i*0.12;piston.add(g);}
  scene.add(piston);
}
const rod=new THREE.Group();
const rodMesh=new THREE.Mesh(new THREE.BoxGeometry(0.28,1,0.42),mRod);rod.add(rodMesh);
const rodBig=new THREE.Mesh(new THREE.CylinderGeometry(0.24,0.24,0.5,24),mCrank);rodBig.rotation.x=Math.PI/2;rod.add(rodBig);
scene.add(rod);

/* ---------- 燃烧 / 闪光 ---------- */
const flashLight=sparkLight;
const flame=new THREE.Mesh(new THREE.ConeGeometry(0.7,0.7,24,1,true),mFlame);
const flash=new THREE.Mesh(new THREE.SphereGeometry(0.28,16,16),mFlash);
const sparkLight2=new THREE.PointLight(0xffcc88,0,5,2);
scene.add(flame,flash,sparkLight2);

/* ---------- 气流粒子（固定种子） ---------- */
function rand(n){const x=Math.sin(n*127.1+311.7)*43758.5453;return x-Math.floor(x);}
class Particles{
  constructor(count,color){
    this.count=count;this.color=color;this.items=[];
    const geo=new THREE.SphereGeometry(0.085,10,10);
    const mat=new THREE.MeshBasicMaterial({color,transparent:true,opacity:0,blending:THREE.AdditiveBlending,depthWrite:false});
    const grp=new THREE.Group();
    for(let i=0;i<count;i++){
      const m=new THREE.Mesh(geo,mat.clone());m.visible=false;grp.add(m);
      this.items.push({m,phase:rand(i*3+1),speed:rand(i*5+2),jit:(rand(i*7+3)-0.5)});
    }
    scene.add(grp);this.grp=grp;
  }
  update(act,f){
    if(act<0.02){this.items.forEach(o=>o.m.visible=false);return;}
    for(let i=0;i<this.count;i++){
      const o=this.items[i];
      let local=(f+o.speed*(i/this.count)+o.phase)%1;
      const p=new THREE.Vector3(this.path(local));
      p.x+=o.jit*0.12;p.z+=(rand(i*13+5)-0.5)*0.15;
      o.m.position.copy(p);o.m.visible=true;
      o.m.material.opacity=Math.min(1,act)*0.9;
      const s=0.7+0.6*Math.sin(local*Math.PI);o.m.scale.setScalar(s);
    }
  }
  path(){return [0,0,0];}
}
class InPart extends Particles{
  constructor(c){super(20,c);}
  path(t){const l=[-0.55,CR+0.7,0],[-0.35,CR+0.15,0],[0,CR-0.5,0],[0,1.2,0],[0,1.0,0];
    const seg=Math.min(3.999,t*4),i=Math.floor(seg),fr=seg-i,a=l[i],b=l[i+1];
    return new THREE.Vector3().lerpVectors(a,b,fr);}
}
class ExPart extends Particles{
  constructor(c){super(18,c);}
  path(t){const l=[0,1.2,0],[0.2,CR-0.4,0],[0.4,CR+0.2,0],[0.6,CR+0.9,0],[1.0,CR+1.3,0];
    const seg=Math.min(3.999,t*4),i=Math.floor(seg),fr=seg-i,a=l[i],b=l[i+1];
    return new THREE.Vector3().lerpVectors(a,b,fr);}
}
const inP=new InPart(0x54c8ff);
const exP=new ExPart(0xa8b2bd);

/* ---------- 曲轴转角指示器 ---------- */
const dial=new THREE.Group();
{
  const base=new THREE.Mesh(new THREE.CylinderGeometry(0.5,0.5,0.04,48),new THREE.MeshStandardMaterial({color:0x1a2230,metalness:0.4,roughness:0.6}));
  dial.add(base);
  const ring=new THREE.Mesh(new THREE.TorusGeometry(0.44,0.03,12,60),new THREE.MeshBasicMaterial({color:0xffb020}));ring.rotation.x=Math.PI/2;dial.add(ring);
  const needle=new THREE.Mesh(new THREE.ConeGeometry(0.05,0.42,12),new THREE.MeshBasicMaterial({color:0xff5240}));
  needle.rotation.z=-Math.PI/2;needle.position.set(0,0.21,0.05);
  const needlePivot=new THREE.Group();needlePivot.add(needle);dial.add(needlePivot);dial.userData.pivot=needlePivot;
  const hub=new THREE.Mesh(new THREE.CylinderGeometry(0.08,0.08,0.08,20),new THREE.MeshBasicMaterial({color:0xfff2cc}));hub.position.z=0.05;dial.add(hub);
  // 刻度：每90°（半转一圈对应360° => 表盘转两圈=720°，用 angle*2）
  for(let i=0;i<12;i++){
    const a=i/12*TAU;
    const tick=new THREE.Mesh(new THREE.BoxGeometry(0.02,0.08,0.02),new THREE.MeshBasicMaterial({color:i%3===0?0xffffff:0x6b7790}));
    tick.position.set(Math.sin(a)*0.38,Math.cos(a)*0.38,0.03);tick.rotation.z=-a;dial.add(tick);
  }
  dial.position.set(0.5,0.0,1.55);
  scene.add(dial);
}

/* ---------- 地面 ---------- */
{
  const g=new THREE.Mesh(new THREE.PlaneGeometry(40,40),mGround);g.rotation.x=-Math.PI/2;g.position.y=-1.35;scene.add(g);
  const grid=new THREE.GridHelper(40,40,0x2a3446,0x18202e);grid.position.y=-1.34;scene.add(grid);
}

/* ---------- 冲程颜色映射 ---------- */
const SC=[
  {name:'进气',hex:0x3aa0ff,css:'#3aa0ff'},
  {name:'压缩',hex:0xd9b23e,css:'#d9b23e'},
  {name:'做功',hex:0xff7a1a,css:'#ff7a1a'},
  {name:'排气',hex:0x9aa6b4,css:'#9aa6b4'}
];
const strokeOf=a=>a<180?0:a<360?1:a<540?2:3;
function gate(a,center,half){const h=Math.abs(a-center);return h<half?1:0;}

/* ---------- HUD ---------- */
const bname=document.getElementById('bname'),bdeg=document.getElementById('bdeg'),bar=document.getElementById('bar');
const legend=document.getElementById('legend'),legendItems=[...legend.children];
const gateEl=document.getElementById('gate');
let lastStroke=-1;

/* ---------- 主更新：t 的纯函数 ---------- */
function update(t){
  const deg=(t/DUR)*720;
  const a=deg;
  const stroke=strokeOf(a);

  // 曲柄角（0°=上止点）
  crankGroup.rotation.z=-a*TAU/360;
  // 活塞
  const y=pistonY(a);
  piston.position.set(0,y,0);
  // 连杆
  const theta=-a*TAU/360;
  const px=0, py=y-PIST_TOP/2+0.0;            // 小端（活塞销）
  const cx=R*Math.sin(theta), cy=R*Math.cos(theta); // 曲柄销
  rod.position.set((px+cx)/2,(py+cy)/2,0);
  rodMesh.position.y=0;
  const len=Math.hypot(cx-px,cy-py);
  rodMesh.scale.y=len;
  rod.rotation.z=Math.atan2(cx-px,cy-py);
  rodBig.position.set(0,0,0); // 大端在连杆局部原点? 需对齐曲柄销
  // 让连杆局部原点为小端，大端在 +len 处
  rod.position.set(px,py,0);
  rodBig.position.y=len;

  // 气门升程
  const liftIn=0.32*gate(a,90,95);
  const liftEx=0.32*gate(a,630,95);
  valveIn.children[0].position.y=-liftIn;
  valveEx.children[0].position.y=-liftEx;

  // 火花 & 燃烧
  const sparkT=gate(a,360,26);
  const burn=Math.max(0,1-(a-360)/120);
  const flashI=Math.max(sparkT,burn*0.9);
  plugTipMesh.material.emissiveIntensity=sparkT*3+burn*2.2;
  flash.position.set(0,CR-0.15,0);
  flash.scale.setScalar(0.4+flashI*1.1+Math.sin(a*0.5)*0.05);
  mFlash.opacity=flashI*0.9;
  flame.position.set(0,y+0.2,0);
  flame.scale.set(0.6+burn*1.4,burn*2.2,0.6+burn*1.4);
  mFlame.emissiveIntensity=burn*4;
  mFlame.opacity=burn*0.85;
  flashLight.intensity=flashI*8;
  flashLight.color.setHex(sparkT>0.5?0xffd88a:0xff6a1a);
  sparkLight2.intensity=burn*5;

  // 粒子
  const inAct=gate(a,90,85);
  const exAct=gate(a,630,85);
  inP.update(inAct, (a%180)/180 );
  exP.update(exAct, (a-540)/180 );

  // 缸内气体色调（随冲程）
  const tints=[0x2a6fb0,0xc9a24a,0xff7a1a,0x7b8492];
  mFlame.color.setHex(tints[stroke]);

  // 转角表盘：0-720° => 表针转两圈
  dial.userData.pivot.rotation.z=-(a*2)*TAU/360;
  dial.rotation.x=-0.5;

  // 相机环绕
  const ca=t*TAU/DUR;
  camera.position.set(
    TARGET.x+CAMPOS.x*Math.cos(ca),
    CAMPOS.y,
    TARGET.z+CAMPOS.z*Math.sin(ca)
  );
  camera.lookAt(TARGET);

  // HUD
  bdeg.textContent=Math.round(a)+'°';
  if(stroke!==lastStroke){
    lastStroke=stroke;
    bname.textContent=SC[stroke].name;
    bname.style.color=SC[stroke].css;
    legendItems.forEach((el,i)=>el.classList.toggle('active',i===stroke));
    const act=legendItems[stroke];
    act.style.background='linear-gradient(160deg,'+SC[stroke].css+'33,rgba(10,14,24,.9))';
    act.style.borderColor=SC[stroke].css;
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
renderer.render(scene,camera);
gateEl.style.opacity=0;
window.READY=true;
</script>
</body>
</html>
```