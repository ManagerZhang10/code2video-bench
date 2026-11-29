改动：让第一圈的背面停留和第二圈的回归都落在检查帧内，并用同一标记处的局部法向翻转区分两次到达。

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
body{color:#f7f1ff;background:#100e1b;font-family:"PingFang SC","Microsoft YaHei","Noto Sans CJK SC",sans-serif}
main{position:relative;width:1080px;height:1440px;overflow:hidden;background:radial-gradient(ellipse at 49% 47%,#332544 0%,#20182f 43%,#110f1c 78%)}
header{position:absolute;top:65px;left:76px;z-index:2}
.mono,.kicker{font-family:ui-monospace,monospace;letter-spacing:.13em}
.kicker{font-size:23px;color:#c6b0db}
h1{font-size:103px;line-height:1.06;margin:20px 0 15px;font-weight:850;letter-spacing:.025em}
.subtitle{font-size:30px;color:#dfd1ec;margin:0;letter-spacing:.045em}
.subtitle strong{color:#ff777e}
.field{position:absolute;inset:306px 76px 369px;border-block:1px solid #c9ade532;background:linear-gradient(90deg,transparent 49.9%,#d2b3f51b 50%,transparent 50.1%),linear-gradient(transparent 49.9%,#d2b3f51b 50%,transparent 50.1%)}
.field::before{content:"";position:absolute;inset:0;background:radial-gradient(circle,#d4b8f56e 1px,transparent 1.5px) 0 0/24px 24px;mask-image:radial-gradient(ellipse,transparent 25%,#000 90%);opacity:.30}
.rings{position:absolute;top:50%;left:50%;transform:translate(-50%,-50%);width:645px;height:645px;border:1px solid #ccb0ed29;border-radius:50%}
.rings::after{content:"";position:absolute;inset:78px;border:1px dashed #ccb0ed25;border-radius:50%}
.fieldtop,.fieldbottom{position:absolute;left:0;right:0;display:flex;justify-content:space-between;align-items:center;color:#b7a0ce;font-size:16px}
.fieldtop{top:17px}.fieldbottom{bottom:17px}
.legend{display:flex;align-items:center;gap:12px;font-size:18px;color:#e2d0ed}
.legend i{width:29px;height:3px;border-radius:8px;background:#ff9b52;box-shadow:0 0 10px #ff904b99}
canvas{position:absolute;inset:0;display:block;width:1080px;height:1440px;pointer-events:none}
footer{position:absolute;z-index:2;top:1100px;left:76px;right:76px;padding:22px 27px 24px;border:1px solid #a58ab75c;border-radius:19px;background:#21192ee0}
.foot-head{display:flex;justify-content:space-between;color:#c7b0d8;font-size:17px}
#readout{color:#ffd0a8;font-variant-numeric:tabular-nums}
.message{height:86px;display:flex;align-items:center;justify-content:space-between;gap:20px}
#status{margin:0;font-size:33px;font-weight:750;letter-spacing:.02em}
#result{border:1px solid #ffb7798f;border-radius:10px;padding:3px 15px 5px;color:#ffba84;background:#ff995316;font-size:41px;font-weight:800;line-height:1.15;white-space:nowrap}
.tracks{display:flex;gap:20px}
.lap{flex:1;min-width:0}
.rail{height:5px;border-radius:8px;background:#51405f;overflow:hidden}
.fill{height:100%;border-radius:8px;background:linear-gradient(90deg,#ed7944,#ffb878);transform-origin:left}
.label{display:flex;justify-content:space-between;align-items:center;margin-top:13px;font-size:17px;color:#cab4d9}
.label b{color:#f4e7fa;font-weight:650}
.endnote{position:absolute;bottom:39px;left:77px;right:77px;display:flex;justify-content:space-between;gap:20px;color:#b6a1c9;font-size:16px;letter-spacing:.06em}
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
    <div class="fieldbottom"><span class="legend"><i></i>中线轨迹</span><span>圆环标出发位置</span></div>
  </div>
  <footer>
    <div class="foot-head"><span class="mono">路径进度</span><span class="mono" id="readout"></span></div>
    <div class="message"><p id="status"></p><div id="result">2 圈</div></div>
    <div class="tracks">
      <div class="lap"><div class="rail"><div class="fill" id="lap1"></div></div><div class="label"><b>第 1 圈</b><span>局部法向翻转</span></div></div>
      <div class="lap"><div class="rail"><div class="fill" id="lap2"></div></div><div class="label"><b>第 2 圈</b><span>恢复出发时的法向</span></div></div>
    </div>
  </footer>
  <div class="endnote"><span>光点略高于带面，以显示所在的一侧</span><span class="mono">01 个面 / 01 条边界</span></div>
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
renderer.toneMappingExposure=1.15;
$('page').appendChild(renderer.domElement);

const scene=new THREE.Scene(), height=9.85;
const camera=new THREE.OrthographicCamera(-height*W/H/2,height*W/H/2,height/2,-height/2,.1,50);
camera.position.set(0,-.29,16);
camera.lookAt(0,-.29,0);
const turntable=new THREE.Group(), model=new THREE.Group();
scene.add(turntable);
turntable.add(model);
model.rotation.z=-START;
scene.add(new THREE.HemisphereLight(0xf0ddff,0x695179,1.9));
function light(color,power,x,y,z){
  const l=new THREE.DirectionalLight(color,power);
  l.position.set(x,y,z);scene.add(l);
}
light(0xf3e5ff,2.4,-3,5,5);
light(0xc0a0ff,2.05,4,-1,-4);
light(0xa88fff,.65,2,-5,3);

// The identification is (u + 2π, v) ~ (u, -v).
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
const violet=new THREE.Color(0x8b6dbb), pearl=new THREE.Color(0xd1b7f2);
for(let i=0;i<=NU;i++){
  const u=TAU*i/NU;
  for(let j=0;j<=NV;j++){
    const w=2*j/NV-1;
    const p=point(u,w*HALF),n=normal(u,w*HALF);
    pos.push(p.x,p.y,p.z);norm.push(n.x,n.y,n.z);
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
  side:THREE.DoubleSide,vertexColors:true,roughness:.58,metalness:.07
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

const lift=.052;
const lane=u=>point(u,0).addScaledVector(normal(u,0),lift);
const SEG=960,RAD=8;
const path=new Curve(s=>lane(START+2*TAU*s));
const trail=new THREE.TubeGeometry(path,SEG,.019,RAD,true);
model.add(new THREE.Mesh(trail,new THREE.MeshBasicMaterial({color:0xff914b,toneMapped:false})));
const haze=new THREE.TubeGeometry(path,SEG,.040,RAD,true);
const hazeMesh=new THREE.Mesh(haze,new THREE.MeshBasicMaterial({
  color:0xff692a,toneMapped:false,transparent:true,opacity:.19,
  depthWrite:false,blending:THREE.AdditiveBlending
}));
hazeMesh.renderOrder=2;
model.add(hazeMesh);

for(const side of [1,-1]){
  const u=START+(side===1?0:TAU);
  const n=normal(u,0);
  const mark=new THREE.Mesh(new THREE.TorusGeometry(.168,.011,12,64),
    new THREE.MeshBasicMaterial({color:side===1?0xffe3bd:0xe8ceff,toneMapped:false}));
  mark.position.copy(point(u,0)).addScaledVector(n,.026);
  mark.quaternion.setFromUnitVectors(new THREE.Vector3(0,0,1),n);
  model.add(mark);
}

const dot=new THREE.Mesh(new THREE.SphereGeometry(.064,24,16),
  new THREE.MeshBasicMaterial({color:0xffebbd,toneMapped:false}));
model.add(dot);
const halo=new THREE.Mesh(new THREE.PlaneGeometry(.59,.59),new THREE.ShaderMaterial({
  transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,
  uniforms:{gain:{value:1}},
  vertexShader:`varying vec2 v;void main(){v=uv;
    vec4 p=modelViewMatrix*vec4(0.,0.,0.,1.);
    p.xy+=position.xy;gl_Position=projectionMatrix*p;}`,
  fragmentShader:`varying vec2 v;uniform float gain;void main(){
    float r=length(v-.5)*2.;
    float a=exp(-r*r*5.6)*(1.-smoothstep(.26,1.,r))*.64*gain;
    gl_FragColor=vec4(1.,.36,.10,a);}`
}));
halo.renderOrder=3;
model.add(halo);

// When the solid band occludes the light, a faint dotted locator
// distinguishes an occluded position from a rendered point on the front.
const locator=new THREE.Mesh(new THREE.PlaneGeometry(.27,.27),new THREE.ShaderMaterial({
  transparent:true,depthWrite:false,depthFunc:THREE.GreaterDepth,
  vertexShader:`varying vec2 v;void main(){v=uv-.5;
    vec4 p=modelViewMatrix*vec4(0.,0.,0.,1.);
    p.xy+=position.xy;gl_Position=projectionMatrix*p;}`,
  fragmentShader:`varying vec2 v;void main(){
    float r=length(v);
    float ring=1.-smoothstep(.014,.036,abs(r-.37));
    float d=smoothstep(-.15,.52,cos(8.*atan(v.y,v.x)));
    gl_FragColor=vec4(1.,.68,.43,ring*d*.54);}`
}));
locator.renderOrder=4;
model.add(locator);
const lamp=new THREE.PointLight(0xffa06b,.47,1.02,2);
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
const first=4.08,resume=5.93,finish=8.86;
const depart=.30;
const readout=$('readout'),status=$('status'),result=$('result'),lap1=$('lap1'),lap2=$('lap2');
window.seek=async(t)=>{
  t=Math.max(0,Math.min(10,t));
  const q=travel((t-depart)/(first-depart))+travel((t-resume)/(finish-resume));
  const u=START+TAU*q,p=lane(u),n=normal(u,0);
  dot.position.copy(p);
  halo.position.copy(p).addScaledVector(n,.070);
  locator.position.copy(p).addScaledVector(n,.092);
  lamp.position.copy(p).addScaledVector(n,.10);
  const pulse=smooth((t-finish)/.16)*(1-smooth((t-finish-.16)/.63));
  dot.scale.setScalar(1+.16*pulse);
  halo.material.uniforms.gain.value=1+.62*pulse;
  const count=Math.floor(SEG*q/2+1e-8)*RAD*6;
  trail.setDrawRange(0,count);
  haze.setDrawRange(0,count);

  const flip=smooth((t-.25)/3.80)-smooth((t-5.86)/3);
  turntable.rotation.set(.24+.15*Math.sin(Math.PI*t/10),-.54+1.36*flip,-.55+.13*Math.sin(TAU*t/10),'ZXY');

  lap1.style.transform=`scaleX(${clamp(q)})`;
  lap2.style.transform=`scaleX(${clamp(q-1)})`;
  const shown=Math.floor((q+1e-10)*100)/100;
  readout.textContent=`${shown.toFixed(2)} / 2 圈`;
  status.textContent=t<.67?'从圆环标记处出发':
    t<first?'沿着带子的中线前进':
    t<resume?'到了起点的背面':
    t<finish?'沿中线继续，不跨过边缘':'回到起点，也回到出发的一侧';
  const a=smooth((t-finish)/.22);
  result.style.opacity=a;
  result.style.transform=`translateY(${(1-a)*8}px)`;
  renderer.render(scene,camera);
};
await document.fonts.ready;
await window.seek(0);
window.READY=true;
</script>
</body>
</html>
```