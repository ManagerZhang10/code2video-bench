```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
  *{margin:0;padding:0;box-sizing:border-box}
  html,body{width:100%;height:100%;background:#000;overflow:hidden}
  #wrap{position:relative;width:100%;height:100%;font-family:-apple-system,"PingFang SC","Microsoft YaHei",sans-serif}
  canvas{position:absolute;top:0;left:0}
  #c3d{width:100%;height:100%;z-index:0}
  #c2d{width:100%;height:100%;z-index:1}
  .hd{position:absolute;z-index:3;left:48px;top:44px;pointer-events:none;color:#fff}
  .hd .row1{font-size:22px;letter-spacing:3px;color:#9fb2c8;font-weight:600}
  .hd h1{font-size:96px;font-weight:800;margin-top:12px;letter-spacing:6px;line-height:1}
  .hd .sub{font-size:30px;margin-top:20px;color:#cdd7e6;letter-spacing:1px}
  .hd .sub .hl{color:#ff4d4d;font-weight:800}
  .tag{position:absolute;z-index:3;color:#cfe0f2;font-size:24px;font-weight:700;letter-spacing:2px}
  .tag span{display:inline-block;font-size:15px;letter-spacing:3px;padding:3px 12px;border-radius:20px;background:rgba(120,170,255,.18);color:#9fd0ff;margin-right:12px;vertical-align:middle}
  #tL{left:56px;top:556px}
  #tR{right:56px;top:556px}
  .cap{position:absolute;z-index:3;left:50%;transform:translateX(-50%);bottom:34px;
       color:#aebdd2;font-size:24px;letter-spacing:1px;white-space:nowrap}
</style>
<script>
window.READY=false; window.DUR=10;
</script>
<script type="importmap">{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js","three/addons/":"https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/"}}</script>
</head>
<body>
<div id="wrap">
  <canvas id="c3d"></canvas>
  <canvas id="c2d"></canvas>
  <div class="hd">
    <div class="row1">12 — 测试 · 光学渲染</div>
    <h1>月相</h1>
    <div class="sub">月亮不变，变的是我们看它的<span class="hl">角度</span></div>
  </div>
  <div class="tag" id="tL"><span>俯视</span>光照与轨道</div>
  <div class="tag" id="tR"><span>视角</span>从地球看月亮</div>
  <div class="cap">太阳在左侧固定，月球公转一周（0.5 Hz），两侧画面实时同步</div>
</div>

<script type="module">
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

const W=1080,H=1440;
const c3=document.getElementById('c3d'), c2=document.getElementById('c2d');
const ctx=c2.getContext('2d');

/* ---------- THREE scene ---------- */
const renderer=new THREE.WebGLRenderer({canvas:c3,antialias:true});
renderer.setPixelRatio(Math.min(2,window.devicePixelRatio||1));
renderer.setSize(W,H,false);
renderer.outputColorSpace=THREE.SRGBColorSpace;
renderer.toneMapping=THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure=1.1;

const scene=new THREE.Scene();
scene.background=new THREE.Color(0x05070f);

const camera=new THREE.PerspectiveCamera(34,W/H,0.1,100);
camera.position.set(0,9.2,7.2);
const controls=new OrbitControls(camera,c3);
controls.target.set(0,0,0);
controls.enableDamping=true; controls.dampingFactor=0.08;
controls.enablePan=false; controls.enableZoom=true;
controls.minDistance=5; controls.maxDistance=22; controls.update();

/* starfield (fixed seed) */
(function stars(){
  let s=12345; const rnd=()=> (s=(s*1103515245+12345)&0x7fffffff)/0x7fffffff;
  const N=1600, pos=new Float32Array(N*3), col=new Float32Array(N*3);
  for(let i=0;i<N;i++){
    const u=rnd()*2-1, th=rnd()*Math.PI*2, r=30+rnd()*25;
    const sp=Math.sqrt(1-u*u);
    pos[i*3]=r*sp*Math.cos(th); pos[i*3+1]=r*u; pos[i*3+2]=r*sp*Math.sin(th);
    const b=0.5+rnd()*0.5, w=0.7+0.3*rnd();
    col[i*3]=b*(0.8+w*0.2); col[i*3+1]=b*(0.85+w*0.15); col[i*3+2]=b;
  }
  const g=new THREE.BufferGeometry();
  g.setAttribute('position',new THREE.BufferAttribute(pos,3));
  g.setAttribute('color',new THREE.BufferAttribute(col,3));
  scene.add(new THREE.Points(g,new THREE.PointsMaterial({size:0.14,vertexColors:true,transparent:true,opacity:0.95,depthWrite:false})));
})();

/* earth */
const R_e=1.05, orbit=4.0;
const earth=new THREE.Mesh(
  new THREE.SphereGeometry(R_e,64,64),
  new THREE.MeshStandardMaterial({color:0x3a6fb0,roughness:0.55,metalness:0.0,emissive:0x0a1a33,emissiveIntensity:0.45})
);
scene.add(earth);
const eLight=new THREE.PointLight(0x66aaff,6,20,2); eLight.position.set(0,0.05,0); scene.add(eLight);
const earthAtm=new THREE.Mesh(new THREE.SphereGeometry(R_e*1.09,48,48),
  new THREE.MeshBasicMaterial({color:0x4a90e2,transparent:true,opacity:0.12,side:THREE.BackSide}));
scene.add(earthAtm);

/* moon + its light (point light placed just outside the surface, along the light direction) */
const R_m=0.42;
const moon=new THREE.Mesh(
  new THREE.SphereGeometry(R_m,64,64),
  new THREE.MeshStandardMaterial({color:0x9b9b9b,roughness:0.9,metalness:0.0})
);
scene.add(moon);
const moonLight=new THREE.PointLight(0xfff4e0,7,16,2);
scene.add(moonLight);
const moonAtm=new THREE.Mesh(new THREE.SphereGeometry(R_m*1.08,48,48),
  new THREE.MeshBasicMaterial({color:0xffffff,transparent:true,opacity:0.08,side:THREE.BackSide}));
scene.add(moonAtm);

/* sun */
const SUN_X=-14, SUN_Z=0, SUN_Y=0.6, SUN_R=2.3;
const sun=new THREE.Mesh(new THREE.SphereGeometry(SUN_R,48,48),
  new THREE.MeshBasicMaterial({color:0xffd27a}));
sun.position.set(SUN_X,SUN_Y,SUN_Z); scene.add(sun);
const sunGlow=new THREE.Sprite(new THREE.SpriteMaterial({map:radialTex('rgba(255,210,120,0.9)','rgba(255,150,40,0)'),color:0xffffff,transparent:true,blending:THREE.AdditiveBlending,depthWrite:false}));
sunGlow.scale.set(SUN_R*7,SUN_R*7,1); sunGlow.position.copy(sun.position); scene.add(sunGlow);
const dirLight=new THREE.DirectionalLight(0xfff2dd,2.6);
dirLight.position.set(SUN_X,SUN_Y,SUN_Z); scene.add(dirLight);
scene.add(new THREE.AmbientLight(0x11151f,1.0));
const fill=new THREE.DirectionalLight(0x445577,0.4); fill.position.set(3,5,-4); scene.add(fill);

function radialTex(a,b){
  const s=128,cv=document.createElement('canvas'); cv.width=cv.height=s;
  const g=cv.getContext('2d'), grd=g.createRadialGradient(s/2,s/2,0,s/2,s/2,s/2);
  grd.addColorStop(0,a); grd.addColorStop(1,b); g.fillStyle=grd; g.fillRect(0,0,s,s);
  const t=new THREE.CanvasTexture(cv); return t;
}

/* orbit ring */
(function(){
  const N=256, pts=[]; for(let i=0;i<N;i++){const a=i/N*Math.PI*2; pts.push(new THREE.Vector3(Math.sin(a)*orbit,0,Math.cos(a)*orbit));}
  scene.add(new THREE.LineLoop(new THREE.BufferGeometry().setFromPoints(pts),new THREE.LineBasicMaterial({color:0x33507a,transparent:true,opacity:0.45})));
})();

/* phase markers on the orbit (new/full/first/third) */
function marker(ang,label,color){
  const x=Math.sin(ang)*orbit, z=Math.cos(ang)*orbit;
  const grp=new THREE.Group(); grp.position.set(x,0,z);
  const g=new THREE.Mesh(new THREE.SphereGeometry(0.16,24,24),new THREE.MeshBasicMaterial({color}));
  grp.add(g);
  const m=new THREE.Mesh(new THREE.SphereGeometry(0.3,24,24),new THREE.MeshBasicMaterial({color,transparent:true,opacity:0.22,side:THREE.BackSide}));
  grp.add(m);
  grp.userData.label=label; scene.add(grp); return grp;
}
const markerNew  = marker(0,'新月',0xfff2a0);
const markerFirst= marker(Math.PI/2,'上弦',0xffffff);
const markerFull = marker(Math.PI,'满月',0xbfe0ff);
const markerThird= marker(3*Math.PI/2,'下弦',0xffffff);

/* sun label sprite */
function labelSprite(text,color){
  const cv=document.createElement('canvas'); cv.width=512; cv.height=160;
  const g=cv.getContext('2d'); g.font='800 96px "PingFang SC","Microsoft YaHei",sans-serif';
  g.textAlign='center'; g.textBaseline='middle'; g.shadowColor='rgba(0,0,0,.6)'; g.shadowBlur=10;
  g.fillStyle=color; g.fillText(text,256,84);
  const t=new THREE.CanvasTexture(cv); t.colorSpace=THREE.SRGBColorSpace;
  const sp=new THREE.Sprite(new THREE.SpriteMaterial({map:t,transparent:true,depthWrite:false}));
  return sp;
}
const sunLbl=labelSprite('太阳','#ffe0a0'); sunLbl.scale.set(3.4,1.05,1); sunLbl.position.set(SUN_X,SUN_Y+SUN_R+1.6,SUN_Z); scene.add(sunLbl);
const earthLbl=labelSprite('地球','#bcd7ff'); earthLbl.scale.set(2.6,0.8,1); earthLbl.position.set(0,R_e+1.3,0); scene.add(earthLbl);
const moonLbl=labelSprite('月球','#ffffff'); moonLbl.scale.set(1.6,0.5,1); scene.add(moonLbl);

/* ---------- 2D overlay ---------- */
const names=['新月','娥眉月','上弦月','盈凸月','满月','亏凸月','下弦月','残月'];
const phases=['NEW','WAXING_CRESCENT','FIRST','WAXING_GIBBOUS','FULL','WANING_GIBBOUS','LAST','WANING_CRESCENT'];
const phaseColors=['#ffd27a','#ffe0a0','#ffffff','#cfe4ff','#bfe0ff','#cfe4ff','#ffffff','#ffe0a0'];
const RmPx=180;
const pc={c1:'rgba(125,125,135,1)', c2:'rgba(238,238,245,1)'};

function drawMoonPhase(g,phase,lx,ly,r){
  const f=0.5+0.5*Math.cos(phase);
  const rx=r*f;
  const k=Math.min(1.05,Math.max(0,f-0.5)*2); // 0 new .. 1 full
  const waxing=(f>=0.5);
  const termColor = waxing? pc.c2 : pc.c1;
  const darkColor = waxing? pc.c1 : pc.c2;
  g.clearRect(lx-r-2,ly-r-2,2*r+4,2*r+4);
  g.save();
  g.beginPath(); g.arc(lx,ly,r,0,Math.PI*2); g.clip();
  g.fillStyle=darkColor; g.fillRect(lx-r,ly-r,2*r,2*r);
  g.beginPath();
  if(k<0.003){ g.arc(lx,ly,r,0,Math.PI*2); }
  else{
    g.arc(lx,ly,r,-Math.PI/2,Math.PI/2,waxing?false:true);
    g.ellipse(lx,ly,rx,r,0,Math.PI/2,3*Math.PI/2,waxing?true:false);
  }
  g.closePath(); g.fillStyle=termColor; g.fill();
  g.restore();
  g.lineWidth=2; g.strokeStyle='rgba(255,255,255,0.28)';
  g.beginPath(); g.arc(lx,ly,r,0,Math.PI*2); g.stroke();
}

function overlay(t){
  ctx.clearRect(0,0,W,H);
  /* left (top-down) panel */
  ctx.fillStyle='rgba(8,12,24,0.66)';
  rr(ctx,28,536,494,868,28); ctx.fill();
  ctx.strokeStyle='rgba(120,150,200,0.25)'; ctx.lineWidth=2;
  rr(ctx,28,536,494,868,28); ctx.stroke();

  /* right (view) panel */
  ctx.fillStyle='rgba(10,14,26,0.72)';
  rr(ctx,558,536,494,868,28); ctx.fill();
  ctx.strokeStyle='rgba(120,150,200,0.25)';
  rr(ctx,558,536,494,868,28); ctx.stroke();

  /* right: glow */
  const cx=805, cy=975;
  const glow=ctx.createRadialGradient(cx,cy,10,cx,cy,RmPx*1.7);
  glow.addColorStop(0,'rgba(200,215,255,0.22)'); glow.addColorStop(1,'rgba(200,215,255,0)');
  ctx.fillStyle=glow; ctx.beginPath(); ctx.arc(cx,cy,RmPx*1.7,0,7); ctx.fill();

  const idx=Math.round((t/DUR)*8)%8;
  const phase=(idx/8)*Math.PI*2;
  const name=names[idx], pcName=phaseColors[idx];

  /* phase disc */
  drawMoonPhase(ctx,phase,cx,cy,RmPx);

  /* name + index */
  ctx.textAlign='center';
  ctx.font='800 62px "PingFang SC","Microsoft YaHei",sans-serif';
  ctx.shadowColor='rgba(0,0,0,.5)'; ctx.shadowBlur=8;
  ctx.fillStyle=pcName; ctx.fillText(name,805,706);
  ctx.shadowBlur=0;
  ctx.font='600 26px "PingFang SC",sans-serif'; ctx.fillStyle='#8fa0b8';
  ctx.fillText('月相 '+(idx+1)+' / 8',805,748);

  /* progress */
  const bw=360,bx=805-bw/2,by=1300,bh=10;
  ctx.fillStyle='rgba(255,255,255,0.12)'; rr(ctx,bx,by,bw,bh,5); ctx.fill();
  ctx.fillStyle='rgba(120,180,255,0.85)'; rr(ctx,bx,by,bw*(t/DUR),bh,5); ctx.fill();
  ctx.font='500 22px sans-serif'; ctx.fillStyle='#7f8ea5';
  ctx.fillText('0  新月',bx-2,by+40); ctx.fillText('8  新月',bx+bw+2,by+40);

  /* left: sun arrow */
  ctx.strokeStyle='#ffd27a'; ctx.lineWidth=5; ctx.lineCap='round';
  arrow(ctx,70,975,150,975);
  ctx.font='600 22px sans-serif'; ctx.fillStyle='#ffe0a0'; ctx.textAlign='left';
  ctx.fillText('太阳光',56,905);

  /* left: orbit + markers + labels + earth */
  const ocx=275, ocy=975, orad=250;
  ctx.strokeStyle='rgba(90,120,170,0.5)'; ctx.lineWidth=2;
  ctx.beginPath(); ctx.arc(ocx,ocy,orad,0,7); ctx.stroke();

  const drawMark=(ang,lab,col,big)=>{
    const x=ocx+Math.sin(ang)*orad, y=ocy-Math.cos(ang)*orad;
    ctx.beginPath(); ctx.arc(x,y,big?14:9,0,7); ctx.fillStyle=col; ctx.fill();
    if(big){ctx.beginPath();ctx.arc(x,y,22,0,7);ctx.strokeStyle=col;ctx.globalAlpha=.5;ctx.lineWidth=2;ctx.stroke();ctx.globalAlpha=1;}
    ctx.font=(big?'700 26px':'600 22px')+' "PingFang SC",sans-serif';
    ctx.fillStyle=col; ctx.textAlign = ang===0?'right':(ang===Math.PI?'left':(ang===Math.PI/2?'left':'right'));
    const off=big?34:30;
    const lx2=x+(ang===0?-off:(ang===Math.PI?off:(ang===Math.PI/2?off:-off)));
    ctx.fillText(lab,lx2,y+8);
  };
  drawMark(0,'新月','#ffd27a',true);
  drawMark(Math.PI/2,'上弦','#ffffff',false);
  drawMark(Math.PI,'满月','#bfe0ff',true);
  drawMark(3*Math.PI/2,'下弦','#ffffff',false);

  /* earth */
  const eg=ctx.createRadialGradient(ocx-15,ocy-15,5,ocx,ocy,46);
  eg.addColorStop(0,'#6fb0ff'); eg.addColorStop(1,'#234a86');
  ctx.fillStyle=eg; ctx.beginPath(); ctx.arc(ocx,ocy,46,0,7); ctx.fill();
  ctx.fillStyle='#bcd7ff'; ctx.font='700 26px "PingFang SC",sans-serif'; ctx.textAlign='center';
  ctx.fillText('地球',ocx,ocy+70);

  /* moon */
  const ang=(t/DUR)*Math.PI*2;
  const mx=ocx+Math.sin(ang)*orad, my=ocy-Math.cos(ang)*orad;
  const mr=26;
  ctx.save(); ctx.translate(mx,my);
  ctx.fillStyle='rgba(80,80,90,1)'; ctx.beginPath(); ctx.arc(0,0,mr,0,7); ctx.fill(); // dark
  const d=Math.hypot(mx-SUN_X,my-SUN_Y); const ux=(SUN_X-mx)/d, uy=(SUN_Y-my)/d;
  ctx.beginPath();
  ctx.arc(0,0,mr,Math.atan2(uy,ux)-Math.PI/2,Math.atan2(uy,ux)+Math.PI/2,false);
  ctx.fillStyle='rgba(240,240,248,1)'; ctx.fill(); // bright half
  ctx.strokeStyle='rgba(255,255,255,0.5)'; ctx.lineWidth=2;
  ctx.beginPath(); ctx.arc(0,0,mr,0,7); ctx.stroke();
  ctx.restore();
  ctx.font='700 22px "PingFang SC",sans-serif'; ctx.fillStyle='#fff';
  ctx.fillText('月球',mx,my-mr-12);

  /* sync line left-right */
  ctx.strokeStyle='rgba(140,180,255,0.5)'; ctx.lineWidth=2; ctx.setLineDash([8,8]);
  ctx.beginPath(); ctx.moveTo(mx,my); ctx.lineTo(cx,cy); ctx.stroke(); ctx.setLineDash([]);
}
function rr(g,x,y,w,h,r){g.beginPath();g.moveTo(x+r,y);g.arcTo(x+w,y,x+w,y+h,r);g.arcTo(x+w,y+h,x,y+h,r);g.arcTo(x,y+h,x,y,r);g.arcTo(x,y,x+w,y,r);g.closePath();}
function arrow(g,x1,y1,x2,y2){g.beginPath();g.moveTo(x1,y1);g.lineTo(x2,y2);g.stroke();
  const a=Math.atan2(y2-y1,x2-x1);g.beginPath();g.moveTo(x2,y2);g.lineTo(x2-16*Math.cos(a-0.5),y2-16*Math.sin(a-0.5));g.lineTo(x2-16*Math.cos(a+0.5),y2-16*Math.sin(a+0.5));g.closePath();g.fillStyle='#ffd27a';g.fill();}

function applyFrame(t){
  t=Math.max(0,Math.min(window.DUR,t));
  const ang=(t/DUR)*Math.PI*2;
  const mx=Math.sin(ang)*orbit, mz=Math.cos(ang)*orbit;
  moon.position.set(mx,0,mz);
  moonAtm.position.copy(moon.position);
  const d=Math.hypot(mx-SUN_X,mz-SUN_Z);
  const ux=(SUN_X-mx)/d, uz=(SUN_Z-mz)/d;
  moonLight.position.set(mx+ux*R_m*1.12,0,mz+uz*R_m*1.12);
  moonLight.intensity=7;
  moonLbl.position.set(mx,R_m+0.9,mz);
  controls.update();
  renderer.render(scene,camera);
  overlay(t);
}
window.seek=async(t)=>{ applyFrame(t); };

/* boot */
Promise.all([document.fonts?document.fonts.ready:Promise.resolve()]).then(()=>{
  window.READY=true;
  applyFrame(0);
});
</script>
</body>
</html>
```