改动：为带体留出安全边距，避免遮挡副标题，并用同一截面的方向图明确标出第一圈翻面、第二圈复位。
```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=1080, initial-scale=1">
<title>05 — 莫比乌斯带</title>
<style>
*{box-sizing:border-box}
html,body{width:1080px;height:1440px;margin:0;overflow:hidden}
body{background:#110e1b;color:#f7f1ff;font-family:"PingFang SC","Microsoft YaHei","Noto Sans CJK SC",sans-serif}
main{position:relative;width:1080px;height:1440px;overflow:hidden;background:radial-gradient(ellipse at 50% 47%,#352544 0%,#22182f 45%,#110e1b 81%)}
header{position:absolute;top:64px;left:76px;z-index:2}
.mono,.kicker{font-family:ui-monospace,monospace;letter-spacing:.12em}
.kicker{font-size:23px;color:#c6b0db}
h1{font-size:103px;line-height:1.06;margin:20px 0 15px;font-weight:850;letter-spacing:.025em}
.subtitle{font-size:31px;color:#dfd1ec;margin:0;letter-spacing:.045em}
.subtitle strong{color:#ff777e}
.field{position:absolute;inset:304px 76px 360px;border-block:1px solid #c9ade541;background:linear-gradient(90deg,transparent 49.9%,#d2b3f51b 50%,transparent 50.1%),linear-gradient(transparent 49.9%,#d2b3f51b 50%,transparent 50.1%)}
.field::before{content:"";position:absolute;inset:0;background:radial-gradient(circle,#d4b8f56e 1px,transparent 1.6px) 0 0/24px 24px;mask-image:radial-gradient(ellipse,transparent 25%,#000 90%);opacity:.3}
.rings{position:absolute;top:50%;left:50%;transform:translate(-50%,-50%);width:638px;height:638px;border:1px solid #ccb0ed29;border-radius:50%}
.rings::after{content:"";position:absolute;inset:72px;border:1px dashed #ccb0ed25;border-radius:50%}
.fieldtop,.fieldbottom{position:absolute;left:0;right:0;display:flex;justify-content:space-between;align-items:center;color:#c3add6;font-size:17px}
.fieldtop{top:17px}.fieldbottom{bottom:16px}
.legend{display:flex;align-items:center;gap:12px;color:#e2d0ed}
.legend i{width:29px;height:3px;border-radius:8px;background:#ff9b52;box-shadow:0 0 10px #ff904b99}
.legend .ring{width:14px;height:14px;border:1.5px solid #f9d9b7;background:none;box-shadow:none}
canvas{position:absolute;inset:0;display:block;width:1080px;height:1440px;pointer-events:none}
footer{position:absolute;z-index:2;top:1103px;left:76px;right:76px;padding:19px 25px 21px;border:1px solid #a58ab76e;border-radius:19px;background:#21192e}
.foot-head{display:flex;justify-content:space-between;color:#c7b0d8;font-size:17px}
#readout{color:#ffd0a8;font-variant-numeric:tabular-nums}
.message{height:72px;display:flex;align-items:center;justify-content:space-between;gap:20px}
#status{margin:0;font-size:33px;font-weight:750;letter-spacing:.02em}
#result{border:1px solid #ffb7798f;border-radius:10px;padding:3px 15px 5px;color:#ffbc8a;background:#ff995316;font-size:40px;font-weight:800;line-height:1.15;white-space:nowrap}
.rail{height:5px;border-radius:8px;background:#50405d;overflow:hidden}
#fill{height:100%;background:linear-gradient(90deg,#ec7846,#ffb878);transform-origin:left}
.checkpoints{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin-top:15px}
.station{height:65px;border:1px solid #ad8fba43;border-radius:10px;display:flex;align-items:center;gap:13px;padding:0 13px;color:#bca7cd}
.station[data-state="past"]{color:#e2cdeb}
.station[data-state="now"]{color:#ffe3cc;background:#ffac7219;border-color:#ffc18a9e}
.station svg{width:42px;height:42px;flex:none;color:#d1b8e9}
.station[data-state="now"] svg{color:#ffb47c}
.station b,.station small{display:block}
.station b{font-size:17px;margin-bottom:3px}
.station small{font-size:15px}
.endnote{position:absolute;bottom:32px;left:77px;right:77px;display:flex;justify-content:space-between;gap:20px;color:#b6a1c9;font-size:16px;letter-spacing:.04em}
</style>
<script type="importmap">{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js","three/addons/":"https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/"}}</script>
</head>
<body>
<main id="page">
  <header>
    <div class="kicker">05 — 测试 · 数学概念</div>
    <h1>莫比乌斯带</h1>
    <p class="subtitle">只有一个面，走<strong>两圈</strong>才回到原处</p>
  </header>
  <div class="field">
    <div class="rings"></div>
    <div class="fieldtop mono"><span>MÖBIUS STRIP</span><span>半扭转 / 180°</span></div>
    <div class="fieldbottom"><span class="legend"><i></i>中线轨迹</span><span class="legend"><i class="ring"></i>起点标记</span></div>
  </div>
  <footer>
    <div class="foot-head"><span>起点截面 · 局部朝向</span><span class="mono" id="readout"></span></div>
    <div class="message"><p id="status"></p><div id="result">2 圈</div></div>
    <div class="rail"><div id="fill"></div></div>
    <div class="checkpoints">
      <div class="station" id="s0">
        <svg viewBox="0 0 44 44" aria-hidden="true"><path d="M6 22H38" stroke="#917aa6" stroke-width="3" stroke-linecap="round"/><path d="M22 22V6M16 12L22 6L28 12" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/></svg>
        <div><b>出发</b><small>出发时的一侧</small></div>
      </div>
      <div class="station" id="s1">
        <svg viewBox="0 0 44 44" aria-hidden="true"><path d="M6 22H38" stroke="#917aa6" stroke-width="3" stroke-linecap="round"/><path d="M22 22V38M16 32L22 38L28 32" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/></svg>
        <div><b>第 1 圈</b><small>同一位置，朝向相反</small></div>
      </div>
      <div class="station" id="s2">
        <svg viewBox="0 0 44 44" aria-hidden="true"><path d="M6 22H38" stroke="#917aa6" stroke-width="3" stroke-linecap="round"/><path d="M22 22V6M16 12L22 6L28 12" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/></svg>
        <div><b>第 2 圈</b><small>位置和朝向同时复原</small></div>
      </div>
    </div>
  </footer>
  <div class="endnote"><span>光点沿中线前进，略微离开带面以显示局部朝向</span><span class="mono">1 个面 / 1 条边界</span></div>
</main>
<script type="module">
import * as THREE from 'three';

window.DUR=10;
const W=1080,H=1440,TAU=2*Math.PI,R=2.23,HALF=.68,START=-2.72;
const $=id=>document.getElementById(id);
const renderer=new THREE.WebGLRenderer({alpha:true,antialias:true});
renderer.setPixelRatio(1);
renderer.setSize(W,H);
renderer.setClearColor(0,0);
renderer.outputColorSpace=THREE.SRGBColorSpace;
renderer.toneMapping=THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure=1.12;
$('page').appendChild(renderer.domElement);

const scene=new THREE.Scene(), height=12.05;
const camera=new THREE.OrthographicCamera(-height*W/H/2,height*W/H/2,height/2,-height/2,.1,50);
camera.position.set(0,-.235,16);
camera.lookAt(0,-.235,0);
const turntable=new THREE.Group(),model=new THREE.Group();
scene.add(turntable);
turntable.add(model);
model.rotation.z=-START;
scene.add(new THREE.HemisphereLight(0xf0ddff,0x695179,1.9));
function light(color,power,x,y,z){
  const l=new THREE.DirectionalLight(color,power);
  l.position.set(x,y,z);
  scene.add(l);
}
light(0xf3e5ff,2.4,-3,5,5);
light(0xc0a0ff,2.05,4,-1,-4);
light(0xa88fff,.65,2,-5,3);

// The seam identifies (u+2π,v) with (u,-v). Opposite normals at
// the matching seam vertices are retained for double-sided shading.
function point(u,v){
  const r=R+v*Math.cos(u/2);
  return new THREE.Vector3(r*Math.cos(u),r*Math.sin(u),v*Math.sin(u/2));
}
function normal(u,v){
  const a=Math.cos(u),b=Math.sin(u),c=Math.cos(u/2),s=Math.sin(u/2);
  const r=R+v*c,dr=-v*s/2;
  return new THREE.Vector3(c*a,c*b,s)
    .cross(new THREE.Vector3(dr*a-r*b,dr*b+r*a,v*c/2)).normalize();
}
const pos=[],norm=[],cols=[],indices=[];
const NU=288,NV=28;
const violet=new THREE.Color(0x8869b6),pearl=new THREE.Color(0xd5bdf1);
for(let i=0;i<=NU;i++){
  const u=TAU*i/NU;
  for(let j=0;j<=NV;j++){
    const w=2*j/NV-1;
    const p=point(u,w*HALF),n=normal(u,w*HALF);
    pos.push(p.x,p.y,p.z);
    norm.push(n.x,n.y,n.z);
    const c=violet.clone().lerp(pearl,.28+.23*(1-w*w)+.11*Math.cos(u-.7)+.23*Math.pow(Math.abs(w),9));
    cols.push(c.r,c.g,c.b);
    if(i<NU&&j<NV){
      const a=i*(NV+1)+j,b=a+NV+1;
      indices.push(a,a+1,b,b,a+1,b+1);
    }
  }
}
const band=new THREE.BufferGeometry();
band.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));
band.setAttribute('normal',new THREE.Float32BufferAttribute(norm,3));
band.setAttribute('color',new THREE.Float32BufferAttribute(cols,3));
band.setIndex(indices);
model.add(new THREE.Mesh(band,new THREE.MeshStandardMaterial({
  side:THREE.DoubleSide,vertexColors:true,roughness:.56,metalness:.07
})));

class Curve extends THREE.Curve{
  constructor(fn){super();this.fn=fn}
  getPoint(t,target=new THREE.Vector3()){return target.copy(this.fn(t))}
  getPointAt(t,target){return this.getPoint(t,target)}
}
const rim=new THREE.TubeGeometry(new Curve(s=>point(2*TAU*s,HALF)),576,.012,8,true);
model.add(new THREE.Mesh(rim,new THREE.MeshStandardMaterial({
  color:0xcab0eb,emissive:0x5d4274,emissiveIntensity:.32,roughness:.53
})));

const lift=.071;
const lane=u=>point(u,0).addScaledVector(normal(u,0),lift);
const SEG=960,RAD=8;
const path=new Curve(s=>lane(START+2*TAU*s));
const trail=new THREE.TubeGeometry(path,SEG,.018,RAD,true);
model.add(new THREE.Mesh(trail,new THREE.MeshBasicMaterial({color:0xff984e,toneMapped:false})));
const haze=new THREE.TubeGeometry(path,SEG,.042,RAD,true);
const hazeMesh=new THREE.Mesh(haze,new THREE.MeshBasicMaterial({
  color:0xff692a,toneMapped:false,transparent:true,opacity:.17,
  depthWrite:false,blending:THREE.AdditiveBlending
}));
hazeMesh.renderOrder=2;
model.add(hazeMesh);

const marks=[];
for(let i=0;i<2;i++){
  const u=START+i*TAU,n=normal(u,0);
  const mark=new THREE.Mesh(new THREE.TorusGeometry(.168,.010,12,64),
    new THREE.MeshBasicMaterial({color:i===0?0xffdfb5:0xdfc5fa,toneMapped:false}));
  mark.position.copy(point(u,0)).addScaledVector(n,.032);
  mark.quaternion.setFromUnitVectors(new THREE.Vector3(0,0,1),n);
  marks.push(mark);
  model.add(mark);
}

const dot=new THREE.Mesh(new THREE.SphereGeometry(.056,24,16),
  new THREE.MeshBasicMaterial({color:0xffedc5,toneMapped:false}));
model.add(dot);
const billboard=`varying vec2 v;void main(){v=uv-.5;
  vec4 p=modelViewMatrix*vec4(0.,0.,0.,1.);
  p.xy+=position.xy;gl_Position=projectionMatrix*p;}`;
const halo=new THREE.Mesh(new THREE.PlaneGeometry(.56,.56),new THREE.ShaderMaterial({
  transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,
  uniforms:{gain:{value:1}},vertexShader:billboard,
  fragmentShader:`varying vec2 v;uniform float gain;void main(){
    float r=length(v)*2.;
    float a=exp(-r*r*5.6)*(1.-smoothstep(.26,1.,r))*.68*gain;
    gl_FragColor=vec4(1.,.38,.12,a);}`
}));
halo.renderOrder=3;
model.add(halo);

// A dashed locator appears only at pixels where the opaque band hides the light.
const locator=new THREE.Mesh(new THREE.PlaneGeometry(.33,.33),new THREE.ShaderMaterial({
  transparent:true,depthWrite:false,depthFunc:THREE.GreaterDepth,vertexShader:billboard,
  fragmentShader:`varying vec2 v;void main(){
    float r=length(v);
    float ring=1.-smoothstep(.023,.048,abs(r-.36));
    float dash=smoothstep(-.42,.48,cos(8.*atan(v.y,v.x)));
    float center=1.-smoothstep(.055,.115,r);
    gl_FragColor=vec4(1.,.72,.46,ring*dash*.86+center*.60);}`
}));
locator.renderOrder=4;
model.add(locator);
const lamp=new THREE.PointLight(0xffa06b,.48,1.02,2);
model.add(lamp);

const clamp=x=>Math.max(0,Math.min(1,x));
const smooth=x=>{x=clamp(x);return x*x*(3-2*x)};
function travel(x){
  x=clamp(x);
  const a=.105;
  if(x<a)return x*x/(2*a*(1-a));
  if(x>1-a)return 1-(1-x)*(1-x)/(2*a*(1-a));
  return (x-a/2)/(1-a);
}
const depart=.30,first=4.08,resume=5.93,finish=8.86;
const readout=$('readout'),status=$('status'),result=$('result'),fill=$('fill');
const stations=[$('s0'),$('s1'),$('s2')];
window.seek=async(t)=>{
  t=Math.max(0,Math.min(10,t));
  const q=travel((t-depart)/(first-depart))+travel((t-resume)/(finish-resume));
  const u=START+TAU*q,p=lane(u),n=normal(u,0);
  dot.position.copy(p);
  halo.position.copy(p).addScaledVector(n,.075);
  locator.position.copy(p);
  lamp.position.copy(p).addScaledVector(n,.10);
  const end=smooth((t-finish)/.22);
  const pulse=smooth((t-finish)/.16)*(1-smooth((t-finish-.16)/.63));
  dot.scale.setScalar(1+.16*pulse);
  halo.material.uniforms.gain.value=1+.6*pulse;
  const count=Math.floor(SEG*q/2+1e-8)*RAD*6;
  trail.setDrawRange(0,count);
  haze.setDrawRange(0,count);
  const checkpoint=t<first?0:t<finish?1:2;
  const impact=t>=finish?finish:t>=first?first:-10;
  const ping=smooth((t-impact)/.17)*(1-smooth((t-impact-.17)/.58));
  marks[0].scale.setScalar(1+(checkpoint===2?.33*ping:0));
  marks[1].scale.setScalar(1+(checkpoint===1?.33*ping:0));

  const flip=smooth((t-.25)/3.80)-smooth((t-5.86)/3);
  turntable.rotation.set(.24+.15*Math.sin(Math.PI*t/10),-.54+1.36*flip,-.55+.13*Math.sin(TAU*t/10),'ZXY');

  fill.style.transform=`scaleX(${q/2})`;
  const shown=t>=finish?2:t>=first?Math.min(1.99,Math.floor((q+1e-10)*100)/100):Math.min(.99,Math.floor((q+1e-10)*100)/100);
  readout.textContent=`${shown.toFixed(2)} / 2 圈`;
  status.textContent=t<.67?'从圆环标记处出发':
    t<first?'沿着带子的中线前进':
    t<resume?'第一圈：到达起点的背面':
    t<finish?'继续前进，不跨过边缘':'回到起点，也回到出发的一侧';
  stations.forEach((el,i)=>{el.dataset.state=i===checkpoint?'now':i<checkpoint?'past':'future'});
  result.style.opacity=end;
  result.style.transform=`translateY(${(1-end)*8}px)`;
  renderer.render(scene,camera);
};
await document.fonts.ready;
await window.seek(0);
window.READY=true;
</script>
</body>
</html>
```