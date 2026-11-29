```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=1080, initial-scale=1">
<title>05 — 莫比乌斯带</title>
<style>
:root{color-scheme:dark}
*{box-sizing:border-box}
html,body{margin:0;width:1080px;height:1440px;overflow:hidden}
body{background:#100e1b;color:#f7f2ff;font-family:"PingFang SC","Microsoft YaHei","Noto Sans CJK SC",sans-serif}
#page{position:relative;width:1080px;height:1440px;overflow:hidden;background:radial-gradient(ellipse at 51% 48%,#30223e 0%,#1c162b 40%,#100e1b 77%)}
header{position:absolute;z-index:2;left:78px;top:65px}
.kicker,.mono{font-family:ui-monospace,"Noto Sans Mono",monospace;letter-spacing:.14em}
.kicker{font-size:23px;color:#c1abd8}
h1{font-size:107px;line-height:1.05;margin:22px 0 17px;font-weight:850;letter-spacing:.015em}
.subtitle{font-size:30px;color:#d5c8e5;margin:0;letter-spacing:.045em}
.subtitle strong{color:#ff7379;font-weight:750}
.field{position:absolute;top:313px;bottom:365px;left:76px;right:76px;border-block:1px solid #baa1d22b;background:linear-gradient(90deg,transparent 49.9%,#b9a0dc19 50%,transparent 50.1%),linear-gradient(transparent 49.9%,#b9a0dc19 50%,transparent 50.1%)}
.field::before{content:"";position:absolute;inset:0;background:radial-gradient(circle,#c0a5dc70 1px,transparent 1.4px) 0 0/22px 22px;opacity:.24;mask-image:radial-gradient(ellipse,transparent 27%,black 85%)}
.rings{position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);width:670px;height:670px;border:1px solid #b9a0dc22;border-radius:50%}
.rings::after{content:"";position:absolute;inset:82px;border:1px dashed #b9a0dc24;border-radius:50%}
.corner{position:absolute;z-index:2;color:#a893c1;font-size:17px}
.corner.top{top:22px;left:0}
.corner.bottom{bottom:20px;right:0}
canvas{position:absolute;inset:0;width:1080px;height:1440px;display:block;pointer-events:none}
.legend{position:absolute;z-index:3;left:78px;top:1024px;display:flex;align-items:center;gap:13px;color:#d7c3e1;font-size:18px;letter-spacing:.1em}
.legend i{width:28px;height:3px;background:#ff9753;box-shadow:0 0 12px #ff7c42;border-radius:2px}
#result{position:absolute;z-index:4;right:96px;top:919px;display:flex;align-items:baseline;gap:18px;background:#21192e;border:1px solid #ffb07895;border-radius:14px;padding:10px 23px 12px;box-shadow:0 10px 25px #100b1c99}
#result b{color:#ffb176;font-size:49px;line-height:1}
#result span{font-size:18px;color:#f6e4f8}
footer{position:absolute;z-index:3;left:76px;right:76px;top:1109px;padding:23px 28px 24px;border:1px solid #917aa44a;border-radius:18px;background:#21192dc9}
.foot-head{display:flex;align-items:center;justify-content:space-between;color:#bca6d1;font-size:17px}
#readout{color:#ffbb88;font-variant-numeric:tabular-nums}
#status{font-size:34px;line-height:1.25;margin:13px 0 21px;font-weight:750;letter-spacing:.035em}
.tracks{display:flex;gap:14px}
.lap{flex:1}
.rail{height:5px;border-radius:8px;background:#4a3b59;overflow:hidden}
.fill{width:100%;height:100%;background:#ffa261;border-radius:8px;transform-origin:left;transform:scaleX(0)}
.label{display:flex;align-items:center;justify-content:space-between;margin-top:12px;color:#bca6d1;font-size:17px}
.label b{color:#ebdff5;font-weight:600}
.endnote{position:absolute;left:78px;right:78px;bottom:41px;display:flex;justify-content:space-between;color:#a18bb9;font-size:15px;letter-spacing:.13em}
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
    <div class="corner top mono">MÖBIUS STRIP</div>
    <div class="corner bottom mono">半扭转 / 180°</div>
  </div>
  <div class="legend"><i></i>沿中线行进</div>
  <div id="result" style="opacity:0"><b>2 圈</b><span>回到起点</span></div>
  <footer>
    <div class="foot-head"><span class="mono">路径进度</span><span class="mono" id="readout">0.00 / 2 圈</span></div>
    <div id="status">从标记的一侧出发</div>
    <div class="tracks">
      <div class="lap"><div class="rail"><div class="fill" id="lap1"></div></div><div class="label"><b>第 1 圈</b><span>到达起点的背面</span></div></div>
      <div class="lap"><div class="rail"><div class="fill" id="lap2"></div></div><div class="label"><b>第 2 圈</b><span>回到出发的一侧</span></div></div>
    </div>
  </footer>
  <div class="endnote"><span>拓扑图解</span><span class="mono">01 个面　/　01 条边界</span></div>
</main>
<script type="module">
import * as THREE from 'three';

window.DUR = 10;
const W=1080,H=1440, TAU=2*Math.PI, R=2.17, half=.66, start=-.62;
const renderer=new THREE.WebGLRenderer({alpha:true,antialias:true});
renderer.setSize(W,H);
renderer.setClearColor(0x000000,0);
renderer.setPixelRatio(1);
renderer.outputColorSpace=THREE.SRGBColorSpace;
renderer.toneMapping=THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure=1.12;
document.getElementById('page').appendChild(renderer.domElement);

const scene=new THREE.Scene();
const view=10.0;
const camera=new THREE.OrthographicCamera(-view*W/H/2,view*W/H/2,view/2,-view/2,.1,60);
camera.position.set(0,-.145,16);
camera.lookAt(0,-.145,0);
const model=new THREE.Group();
scene.add(model);

scene.add(new THREE.HemisphereLight(0xe1ceff,0x4b305f,1.7));
function softLight(c,power,x,y,z){
  const l=new THREE.DirectionalLight(c,power);
  l.position.set(x,y,z);scene.add(l);
}
softLight(0xe5d6ff,2.65,-3,5,5);
softLight(0xc4a0ff,2.0,4,-1,-4);
softLight(0xa68ed9,.65,2,-5,3);

// F(u+2π,v)=F(u,-v). The transverse derivative reverses,
// so the local normal returns only after 4π.
function point(u,v){
  const r=R+v*Math.cos(u/2);
  return new THREE.Vector3(r*Math.cos(u),r*Math.sin(u),v*Math.sin(u/2));
}
function normal(u,v){
  const a=Math.cos(u),b=Math.sin(u),c=Math.cos(u/2),s=Math.sin(u/2);
  const r=R+v*c, dr=-v*s/2;
  const du=new THREE.Vector3(dr*a-r*b,dr*b+r*a,v*c/2);
  return new THREE.Vector3(c*a,c*b,s).cross(du).normalize();
}
const pos=[],norm=[],colors=[],ix=[];
const NU=256,NV=24;
const c0=new THREE.Color(0x926fc2),c1=new THREE.Color(0xc1a4e7);
for(let i=0;i<=NU;i++){
  const u=TAU*i/NU;
  for(let j=0;j<=NV;j++){
    const w=2*j/NV-1,v=w*half;
    const p=point(u,v),n=normal(u,v);
    pos.push(p.x,p.y,p.z);norm.push(n.x,n.y,n.z);
    const k=.30+.29*(1-w*w)+.13*Math.cos(u-.7)+.12*Math.pow(Math.abs(w),8);
    const c=c0.clone().lerp(c1,k);colors.push(c.r,c.g,c.b);
    if(i<NU&&j<NV){
      const a=i*(NV+1)+j,b=a+NV+1;
      ix.push(a,a+1,b,b,a+1,b+1);
    }
  }
}
const band=new THREE.BufferGeometry();
band.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));
band.setAttribute('normal',new THREE.Float32BufferAttribute(norm,3));
band.setAttribute('color',new THREE.Float32BufferAttribute(colors,3));
band.setIndex(ix);
model.add(new THREE.Mesh(band,new THREE.MeshStandardMaterial({
  side:THREE.DoubleSide,vertexColors:true,roughness:.53,metalness:.12
})));

class ParamCurve extends THREE.Curve {
  constructor(fn){super();this.fn=fn}
  getPoint(t,target=new THREE.Vector3()){return target.copy(this.fn(t))}
  getPointAt(t,target){return this.getPoint(t,target)}
}
const rim=new THREE.TubeGeometry(new ParamCurve(s=>point(2*TAU*s,half)),512,.014,8,true);
model.add(new THREE.Mesh(rim,new THREE.MeshStandardMaterial({
  color:0xc5a2ea,emissive:0x4e345d,emissiveIntensity:.3,roughness:.55
})));

const lift=.047;
const lane=u=>point(u,0).addScaledVector(normal(u,0),lift);
const path=new ParamCurve(s=>lane(start+2*TAU*s));
const SEG=640, RAD=8;
const trail=new THREE.TubeGeometry(path,SEG,.020,RAD,true);
model.add(new THREE.Mesh(trail,new THREE.MeshBasicMaterial({color:0xff8539,toneMapped:false})));
const haze=new THREE.TubeGeometry(path,SEG,.043,RAD,true);
const hazeMesh=new THREE.Mesh(haze,new THREE.MeshBasicMaterial({
  color:0xff651e,toneMapped:false,transparent:true,opacity:.18,
  blending:THREE.AdditiveBlending,depthWrite:false
}));
hazeMesh.renderOrder=2;
model.add(hazeMesh);

const n0=normal(start,0),p0=point(start,0);
function marker(side,color){
  const m=new THREE.Mesh(new THREE.TorusGeometry(.123,.012,10,48),
    new THREE.MeshBasicMaterial({color,toneMapped:false}));
  const n=n0.clone().multiplyScalar(side);
  m.position.copy(p0).addScaledVector(n,.023);
  m.quaternion.setFromUnitVectors(new THREE.Vector3(0,0,1),n);
  model.add(m);
}
marker(1,0xffdbb7);
marker(-1,0xd7baf9);

const dot=new THREE.Mesh(new THREE.SphereGeometry(.065,28,20),
  new THREE.MeshBasicMaterial({color:0xffe2ab,toneMapped:false}));
model.add(dot);
const halo=new THREE.Mesh(new THREE.PlaneGeometry(.56,.56),new THREE.ShaderMaterial({
  transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,
  uniforms:{gain:{value:1}},
  vertexShader:`varying vec2 v;void main(){v=uv;
    vec4 p=modelViewMatrix*vec4(0.,0.,0.,1.);
    p.xy+=position.xy;gl_Position=projectionMatrix*p;}`,
  fragmentShader:`varying vec2 v;uniform float gain;void main(){
    float r=length(v-.5)*2.;
    float a=exp(-r*r*5.4)*smoothstep(1.,.3,r)*.63*gain;
    gl_FragColor=vec4(1.,.29,.07,a);}`
}));
halo.renderOrder=3;
model.add(halo);
const lamp=new THREE.PointLight(0xff9b5f,.65,1.25,2);
model.add(lamp);

const clamp=x=>Math.max(0,Math.min(1,x));
const smooth=x=>{x=clamp(x);return x*x*(3-2*x)};
function travel(t){
  t=clamp(t);
  const edge=.12, scale=1/(1-edge);
  if(t<edge)return scale*t*t/(2*edge);
  if(t>1-edge)return 1-scale*(1-t)*(1-t)/(2*edge);
  return scale*(t-edge/2);
}
const status=document.getElementById('status');
const result=document.getElementById('result');
const readout=document.getElementById('readout');
const lap1=document.getElementById('lap1');
const lap2=document.getElementById('lap2');

window.seek=async(t)=>{
  t=Math.max(0,Math.min(window.DUR,t));
  const q=travel((t-.46)/4.16)+travel((t-5.37)/3.81);
  const u=start+TAU*q;
  const p=lane(u),n=normal(u,0);
  dot.position.copy(p);
  halo.position.copy(p).addScaledVector(n,.042);
  lamp.position.copy(p).addScaledVector(n,.12);
  const pulse=smooth((t-9.18)/.18)*(1-smooth((t-9.36)/.62));
  dot.scale.setScalar(1+.19*pulse);
  halo.material.uniforms.gain.value=1+.7*pulse;

  const count=Math.floor(SEG*q/2+1e-8)*RAD*6;
  trail.setDrawRange(0,count);
  haze.setDrawRange(0,count);

  // Lean the strip until the reverse of the departure mark faces the camera,
  // then turn it back as the second traversal closes.
  const turn=smooth((t-.6)/4.02)-smooth((t-5.12)/4.06);
  model.rotation.set(.50+1.39*turn,-.24+.23*turn,-.16+.29*t/10);
  model.position.set(0,.13,0);

  lap1.style.transform=`scaleX(${clamp(q)})`;
  lap2.style.transform=`scaleX(${clamp(q-1)})`;
  const shown=q<1?Math.min(.99,Math.floor(q*100)/100):
    q<2?Math.min(1.99,Math.floor(q*100)/100):2;
  readout.textContent=`${shown.toFixed(2)} / 2 圈`;
  status.textContent=t<.75?'从标记的一侧出发':
    t<4.62?'沿着带子的中线前进':
    t<5.71?'同一位置，到了起点的背面':
    t<9.18?'继续走，不用跨过边缘':'位置和朝向都回到了起点';
  const a=smooth((t-9.18)/.28);
  result.style.opacity=a;
  result.style.transform=`translateY(${(1-a)*12}px)`;
  renderer.render(scene,camera);
};

await document.fonts.ready;
await window.seek(0);
window.READY=true;
</script>
</body>
</html>
```