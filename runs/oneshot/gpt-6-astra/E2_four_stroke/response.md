```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=1080,initial-scale=1">
<style>
*{box-sizing:border-box}body{margin:0;width:1080px;height:1440px;overflow:hidden;background:#f2f1eb;color:#203130;font-family:"Noto Sans CJK SC","Microsoft YaHei",sans-serif}
#page{position:relative;width:1080px;height:1440px;overflow:hidden;background:radial-gradient(ellipse at 50% 53%,#fffef7 0%,#f2f1eb 64%)}
header{position:absolute;top:50px;left:58px;right:58px;border-top:3px solid #263837;padding-top:17px}.meta{font-size:22px;letter-spacing:3px;font-weight:600}.series{float:right;font:15px monospace;letter-spacing:2px;color:#62716e;margin-top:7px}
h1{font-size:90px;letter-spacing:4px;line-height:1.14;margin:17px 0 9px;font-weight:900}.sub{font-size:31px;letter-spacing:2px}.sub b{color:#c14832}
#plate{position:absolute;top:300px;left:48px;width:984px;height:791px;border-top:1px solid #a1ada5;border-bottom:1px solid #a1ada5;background-image:radial-gradient(#b9c0b976 .9px,transparent 1px);background-size:20px 20px}
.plab{position:absolute;left:10px;top:16px;font:15px monospace;letter-spacing:2px;color:#63716b}.plab.right{right:10px;left:auto}.plab:before{content:"+";margin-right:8px;color:#bd4e34}
#view,#leaders{position:absolute;left:0;top:0;width:984px;height:791px}#leaders{pointer-events:none}svg text{font:500 21px sans-serif;fill:#364744;letter-spacing:2px}svg path{fill:none;stroke:#80938b;stroke-width:1.35}svg circle{fill:#3f5750}
#panel{position:absolute;top:1123px;left:58px;right:58px}.read{display:flex;align-items:flex-end;justify-content:space-between}.ey{font:16px monospace;letter-spacing:2px;color:#687871}.name{font-size:58px;line-height:1.4;font-weight:850;letter-spacing:3px}#idx{font:25px monospace;vertical-align:middle;margin-right:18px;color:#7d8882}.ang{text-align:right}#angle{font:64px/1.25 monospace;letter-spacing:-3px}.timeline{display:flex;gap:7px;margin-top:18px}.seg{position:relative;flex:1;background:#d9ded7;height:8px}.seg i{display:block;height:100%;width:0}.seg span{position:absolute;top:15px;font-size:19px;color:#687670}.seg small{font:15px monospace;margin-right:9px}.foot{border-top:1px solid #b0bab2;margin-top:57px;padding-top:15px;font:15px monospace;letter-spacing:1.5px;color:#61716a;display:flex;justify-content:space-between}
</style>
<script type="importmap">{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js","three/addons/":"https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/"}}</script>
</head>
<body><div id="page">
<header><div class="meta">14 — 测试 · 三维机械 <span class="series">MECHANISM ATLAS / VOL. 014</span></div><h1>四冲程</h1><div class="sub">一个活塞，曲轴转<b>两圈</b></div></header>
<div id="plate"><div id="view"></div><div class="plab">FIG. 14A / 单缸剖视</div><div class="plab right">SECTION A—A</div><svg id="leaders" viewBox="0 0 984 791"></svg></div>
<div id="panel"><div class="read"><div><div class="ey">当前冲程 / STROKE</div><div class="name"><span id="idx"></span><span id="stroke"></span></div></div><div class="ang"><div class="ey">曲轴转角 / CRANK ANGLE</div><div id="angle"></div></div></div><div class="timeline" id="timeline"></div><div class="foot"><span>工作循环 &nbsp; / &nbsp; 4 STROKES</span><span>0° ├────────────┤ 720°</span></div></div>
</div>
<script type="module">
import * as T from 'three';
window.DUR=10;
const pi=Math.PI,sin=Math.sin,cos=Math.cos,scene=new T.Scene(),renderer=new T.WebGLRenderer({antialias:true,alpha:true});
renderer.setSize(984,791);renderer.setClearColor(0,0);renderer.outputColorSpace=T.SRGBColorSpace;view.appendChild(renderer.domElement);
const H=7.85,W=H*984/791,cam=new T.OrthographicCamera(-W/2,W/2,H/2,-H/2,.1,100);
cam.position.set(3.1,3.8,17);cam.lookAt(0,1.45,0);cam.updateMatrixWorld();
scene.add(new T.HemisphereLight(0xfffcf1,0x8a9ca0,2.15));for(const [x,y,z,p] of [[-5,8,6,3.1],[5,3,-4,2.5],[4,1,6,1]]){let l=new T.DirectionalLight(0xfffaf0,p);l.position.set(x,y,z);scene.add(l)}
function mat(color,metalness=.48,roughness=.33){return new T.MeshStandardMaterial({color,metalness,roughness,side:T.DoubleSide})}
const casing=mat(0x48625d),edge=mat(0x91a29a),steel=mat(0xc0c9c5),dark=mat(0x344341),black=mat(0x23302f),bronze=mat(0xc38c4d),white=mat(0xf8f3df,.08),blue=mat(0x527e90),rust=mat(0xa5694d);
function mesh(g,m,x=0,y=0,z=0,parent=scene){let a=new T.Mesh(g,m);a.position.set(x,y,z);parent.add(a);return a}
function group(parent=scene){let g=new T.Group;parent.add(g);return g}
function cyl(r,h,m,x,y,z,p=scene,r2=r,n=64){return mesh(new T.CylinderGeometry(r,r2,h,n),m,x,y,z,p)}
function box(w,h,d,m,x,y,z,p=scene){return mesh(new T.BoxGeometry(w,h,d),m,x,y,z,p)}
function shaft(r,d,m,x,y,z,p){let a=cyl(r,d,m,x,y,z,p);a.rotation.x=pi/2;return a}
function shell(ro,ri,h,y,m){let sh=new T.Shape();sh.absarc(0,0,ro,0,pi,false);sh.lineTo(-ri,0);sh.absarc(0,0,ri,pi,0,true);sh.closePath();let g=new T.ExtrudeGeometry(sh,{depth:h,bevelEnabled:false,curveSegments:48});let a=mesh(g,m,0,y,0);a.rotation.x=-pi/2;return a}
shell(1.1,.923,2.89,.69,casing);shell(.953,.919,2.89,.69,steel);
for(let i=0;i<9;i++)shell(1.18,.997,.087,.78+i*.323,edge);
shell(1.24,.923,.18,3.54,casing);
for(let side of [-1,1]){
box(.19,2.27,.8,casing,side*1.34,-.43,-.56);box(.51,.18,1.39,dark,side*1.29,-1.68,-.25);
cyl(.09,2.95,steel,side*1.07,2.13,-.12);cyl(.145,.15,dark,side*1.07,3.67,-.12,scene,.145,6);
}
box(2.8,.18,.94,casing,0,-1.57,-.55);box(2.62,.21,1.12,casing,0,.62,-.5);
shaft(.48,.94,dark,0,-.62,-.59);
const crank=group();crank.position.y=-.62;
for(let z of [-.365,.36]){
let sh=new T.Shape();sh.moveTo(-.21,1);sh.quadraticCurveTo(0,1.27,.21,1);sh.lineTo(.35,.13);sh.lineTo(.68,-.43);sh.absarc(0,0,.805,-.565,-2.576,true);sh.lineTo(-.35,.13);sh.closePath();
mesh(new T.ExtrudeGeometry(sh,{depth:.17,bevelEnabled:true,bevelThickness:.025,bevelSize:.025,bevelSegments:2}),z<0?dark:casing,0,0,z,crank)
}
shaft(.17,.9,bronze,0,.94,.03,crank);shaft(.26,.41,steel,0,0,.63,crank);shaft(.16,.08,dark,0,0,.87,crank);box(.065,.12,.09,bronze,0,.137,.88,crank);
const piston=group();cyl(.891,.62,steel,0,.12,0,piston);cyl(.898,.065,edge,0,.453,0,piston);for(let y of [.23,.32,.398])cyl(.896,.034,black,0,y,0,piston);
shaft(.125,.075,dark,0,-.015,.871,piston);shaft(.084,.08,steel,0,-.015,.878,piston);
const rod=group();let outline=new T.Shape();outline.moveTo(-.21,0);outline.lineTo(-.1,.4);outline.lineTo(-.075,2.26);outline.lineTo(-.148,2.55);outline.lineTo(.148,2.55);outline.lineTo(.075,2.26);outline.lineTo(.1,.4);outline.lineTo(.21,0);outline.closePath();
mesh(new T.ExtrudeGeometry(outline,{depth:.18,bevelEnabled:true,bevelSize:.032,bevelThickness:.03}),bronze,0,0,-.08,rod);
box(.058,1.88,.055,steel,0,1.35,.114,rod);shaft(.255,.29,bronze,0,0,0,rod);shaft(.157,.324,steel,0,0,0,rod);
const valves=[],springs=[],paths=[];
function tube(curve,r,m,p=scene){return mesh(new T.TubeGeometry(curve,64,r,12,false),m,0,0,0,p)}
function spring(){let pts=[];for(let i=0;i<=200;i++){let a=i/200*pi*10;pts.push(new T.Vector3(.116*cos(a),i/200*.44,.116*sin(a)))}return tube(new T.CatmullRomCurve3(pts),.025,steel)}
for(let s of [-1,1]){
let curve=new T.CatmullRomCurve3([[2.16,4.02],[1.5,4.02],[.87,3.97],[.54,3.77],[.49,3.53]].map(([x,y])=>new T.Vector3(s*x,y,-.03)));paths.push(curve);
let pm=(s<0?blue:rust).clone();pm.transparent=true;pm.opacity=.36;pm.depthWrite=false;tube(curve,.208,pm);
for(let x of [1.9,2.13]){let ring=mesh(new T.TorusGeometry(.206,.036,12,40),s<0?blue:rust,s*x,4.02,-.03);ring.rotation.y=pi/2}
let x=s*.49,v=group();v.position.x=x;valves.push(v);cyl(.216,.074,dark,0,3.54,0,v,.263);cyl(.053,.99,steel,0,4.04,0,v);cyl(.159,.06,bronze,0,4.51,0,v);cyl(.145,.18,casing,x,4.0,0);let sp=spring();sp.position.set(x,4.055,0);springs.push(sp);
}
cyl(.105,.38,steel,0,3.79,.04);cyl(.163,.16,dark,0,4.0,.04,scene,.163,6);cyl(.092,.4,white,0,4.26,.04);for(let i=0;i<5;i++)cyl(.126,.046,white,0,4.13+i*.062,.04);cyl(.081,.128,bronze,0,4.52,.04);box(.037,.115,.04,dark,.062,3.555,.04);
const gasMat=new T.MeshBasicMaterial({color:0x4aaee0,transparent:true,opacity:.24,depthWrite:false}),gas=cyl(.902,1,gasMat,0,0,0);
const points=[];for(let i=0;i<60;i++)points.push(mesh(new T.SphereGeometry(1,10,8),new T.MeshBasicMaterial({transparent:true,depthWrite:false})));
const flare=group();flare.position.set(0,3.51,.22);for(let i=0;i<10;i++){let ray=box(.019,.19+(i%3)*.04,.024,new T.MeshBasicMaterial({color:i%2?0xfff9ac:0xff9f25}),0,0,0,flare);let a=i*pi/5;ray.rotation.z=a;ray.position.set(-.135*sin(a),.135*cos(a),0)}
const names=['进气','压缩','做功','排气'],cols=['#287da4','#62786f','#c4552f','#707b80'];
timeline.innerHTML=names.map((n,i)=>`<div class="seg"><i style="background:${cols[i]}"></i><span><small>0${i+1}</small>${n}</span></div>`).join('');
const defs=[['进气门',-1,176,177],['排气门',1,805,194],['火花塞',1,721,96],['活塞',-1,177,390],['连杆',1,805,483],['曲轴',-1,175,650]];
leaders.innerHTML=defs.map(([n,s,x,y])=>`<g><path/><circle r="3"/><text x="${x}" y="${y-9}" text-anchor="${s<0?'end':'start'}">${n}</text></g>`).join('');
function label(i,px,py,pz){let q=new T.Vector3(px,py,pz).project(cam),X=(q.x+1)*492,Y=(1-q.y)*395.5,[,s,x,y]=defs[i],g=leaders.children[i];g.children[0].setAttribute('d',`M${x+s*65} ${y} H${x-s*15} L${X} ${Y}`);g.children[1].setAttribute('cx',X);g.children[1].setAttribute('cy',Y)}
window.seek=async(t)=>{
let deg=Math.max(0,Math.min(720,t*72)),a=deg*pi/180,k=Math.min(3,Math.floor(deg/180)),u=deg/180-k;
let x=.94*sin(a),y=-.62+.94*cos(a),py=y+Math.sqrt(2.55**2-x*x),top=py+.486,h=3.53-top;
crank.rotation.z=-a;piston.position.y=py;rod.position.set(x,y,0);rod.rotation.z=Math.asin(x/2.55);
for(let i=0;i<2;i++){let lift=(k===(i?3:0))?.237*sin(pi*u):0;valves[i].position.y=-lift;springs[i].scale.y=1-lift/.44}
gas.position.y=top+h/2;gas.scale.y=h;gasMat.color.setHex([0x47b6e9,0x408fbe,0xff862a,0x809094][k]);gasMat.opacity=[.23,.24+.18*u,.47-.19*u,.27][k];
flare.visible=k===2&&u<.19;flare.scale.setScalar(.6+1.4*Math.abs(cos(u*41))*(1-Math.min(1,u/.19)));
points.forEach((p,i)=>{let f=(i*.618034+t*.94)%1,ang=i*2.4,rad=.82*Math.sqrt((i*.754877+.13)%1);p.visible=true;
if(i<22&&(k===0||k===3)){let v=paths[k===0?0:1].getPoint(k===0?f:1-f);p.position.set(v.x+.07*sin(ang),v.y+.09*cos(ang),v.z+.08*sin(ang*2));p.scale.set(.052,.03,.034);p.material.opacity=.84*sin(pi*u)}
else{p.position.set(rad*cos(ang),top+.04+Math.max(0,h-.08)*f,rad*sin(ang));let r=k===2?.048+.062*sin(pi*f):.021;p.scale.set(r,r*(k===2?1.7:1),r);p.material.opacity=k===2?.73*(1-u*.8):.45;}
p.material.color.setHex([0x379bc9,0x3988b0,i%3?0xffbd48:0xff762d,0x717e80][k])});
label(0,-.55,3.57+valves[0].position.y,.13);label(1,.57,3.57+valves[1].position.y,.13);label(2,0,4.35,.15);label(3,-.65,py+.16,.59);label(4,x*.54,(py+y)/2,.13);label(5,0,-.62,.91);
idx.textContent='0'+(k+1)+'/04';stroke.textContent=names[k];stroke.style.color=cols[k];angle.textContent=Math.floor(deg+.000001)+'°';
document.querySelectorAll('.seg i').forEach((b,i)=>b.style.width=100*Math.min(1,Math.max(0,deg/180-i))+'%');
renderer.render(scene,cam)
};
await document.fonts.ready;await window.seek(0);window.READY=true;
</script></body></html>
```