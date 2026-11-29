```html
<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=1080,initial-scale=1">
<style>
*{box-sizing:border-box}
body{margin:0;width:1080px;height:1440px;overflow:hidden;background:#f3f2eb;color:#213532;font-family:"Noto Sans CJK SC","Microsoft YaHei",sans-serif}
main{position:relative;width:1080px;height:1440px;background:radial-gradient(ellipse at 50% 49%,#fffef7,#f3f2eb 67%)}
header{position:absolute;top:48px;left:56px;right:56px;border-top:4px solid #2b413c;padding-top:17px}
.meta{font-size:22px;letter-spacing:3px;font-weight:600}.series{float:right;font:16px monospace;letter-spacing:2px;color:#64736a;margin-top:6px}
h1{font-size:90px;letter-spacing:4px;line-height:1.14;margin:13px 0 8px;font-weight:900}.sub{font-size:31px;letter-spacing:2px}.sub b{color:#c34d33}
#plate{position:absolute;top:292px;left:48px;width:984px;height:804px;border-block:1px solid #9baaa1;background-image:radial-gradient(#b4bfb75c 1px,transparent 1px);background-size:21px 21px}
.plab{position:absolute;left:9px;top:16px;font:16px monospace;letter-spacing:1.6px;color:#687970}.right{right:9px;left:auto}.plab:before{content:"+";margin-right:8px;color:#b44832}
#view,#leaders{position:absolute;inset:0;width:984px;height:802px}svg path{fill:none;stroke:#84978c;stroke-width:1.5}svg circle{fill:#455f52}svg text{font:600 22px sans-serif;letter-spacing:2px;fill:#32483e}
#panel{position:absolute;top:1120px;left:56px;right:56px}.read,.foot{display:flex;align-items:flex-end;justify-content:space-between}.ey{font:17px monospace;letter-spacing:1.6px;color:#697b70}.name{font-size:59px;line-height:1.4;font-weight:850;letter-spacing:3px}#idx{font:25px monospace;margin-right:18px;color:#7e8981;vertical-align:middle}.ang{text-align:right}#angle{font:65px/1.27 monospace;letter-spacing:-3px}
#timeline{display:flex;gap:8px;margin-top:14px}.seg{position:relative;flex:1;height:9px;background:#d6dcd4}.seg i{display:block;height:100%}.seg span{position:absolute;top:17px;font-size:20px}.seg small{font:16px monospace;margin-right:9px}.foot{border-top:1px solid #b0bcb2;margin-top:60px;padding-top:15px;font:16px monospace;letter-spacing:1.5px;color:#62766a}
</style>
<script type="importmap">{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js","three/addons/":"https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/"}}</script>
</head>
<body><main>
<header><div class="meta">14 — 测试 · 三维机械<span class="series">MECHANISM ATLAS / VOL. 014</span></div><h1>四冲程</h1><div class="sub">一个活塞，曲轴转<b>两圈</b></div></header>
<div id="plate"><div id="view"></div><div class="plab">FIG. 14A / 单缸剖视</div><div class="plab right">SECTION A—A</div><svg id="leaders" viewBox="0 0 984 802"></svg></div>
<div id="panel"><div class="read"><div><div class="ey">当前冲程 / STROKE</div><div class="name"><span id="idx"></span><span id="stroke"></span></div></div><div class="ang"><div class="ey">曲轴转角 / CRANK ANGLE</div><div id="angle"></div></div></div><div id="timeline"></div><div class="foot"><span id="detail"></span><span>工作循环 &nbsp; / &nbsp; 0—720°</span></div></div>
</main>
<script type="module">
import * as T from 'three';
window.DUR=10;
const $=id=>document.getElementById(id),pi=Math.PI,sin=Math.sin,cos=Math.cos,S=new T.Scene(),R=new T.WebGLRenderer({antialias:true,alpha:true});
R.setSize(984,802);R.setClearColor(0,0);$('view').append(R.domElement);
const H=7.52,W=H*984/802,C=new T.OrthographicCamera(-W/2,W/2,H/2,-H/2,.1,100);
C.position.set(3.3,4.25,18);C.lookAt(0,1.45,0);C.updateMatrixWorld();
S.add(new T.HemisphereLight(0xfffbee,0x809598,1.95));
for(const [x,y,z,p] of [[-5,9,6,3.2],[5,3,-5,2.6],[4,1,5,.85]]){let l=new T.DirectionalLight(0xfffbef,p);l.position.set(x,y,z);S.add(l)}
function mat(color,metalness=.45,roughness=.32){return new T.MeshStandardMaterial({color,metalness,roughness,side:T.DoubleSide})}
const casing=mat(0x49665e),edge=mat(0x95a79c),steel=mat(0xc6cfcc),dark=mat(0x32453f),black=mat(0x22312e),gold=mat(0xbe894b),white=mat(0xfff5d9,.08),blue=mat(0x467e94),rust=mat(0xa96e53);
function mesh(g,m,x=0,y=0,z=0,p=S){let a=new T.Mesh(g,m);a.position.set(x,y,z);p.add(a);return a}
function group(p=S){let g=new T.Group;p.add(g);return g}
function cyl(r,h,m,x,y,z,p=S,r2=r,n=64){return mesh(new T.CylinderGeometry(r,r2,h,n),m,x,y,z,p)}
function box(w,h,d,m,x,y,z,p=S){return mesh(new T.BoxGeometry(w,h,d),m,x,y,z,p)}
function shaft(r,d,m,x,y,z,p){let a=cyl(r,d,m,x,y,z,p);a.rotation.x=pi/2;return a}
function ext(sh,h,m,x,y,z,bevel=false,p=S){return mesh(new T.ExtrudeGeometry(sh,{depth:h,curveSegments:48,bevelEnabled:bevel,bevelSize:.024,bevelThickness:.022,bevelSegments:2}),m,x,y,z,p)}
function shell(ro,ri,h,y,m){let sh=new T.Shape();sh.absarc(0,0,ro,0,pi,false);sh.lineTo(-ri,0);sh.absarc(0,0,ri,pi,0,true);sh.closePath();ext(sh,h,m,0,y,0).rotation.x=-pi/2}
shell(1.1,.921,2.89,.69,casing);shell(.953,.919,2.89,.69,steel);
for(let i=0;i<9;i++)shell(1.18,.998,.087,.78+i*.322,edge);
shell(1.23,.92,.155,3.55,casing);
let head=new T.Shape();head.absarc(0,0,.945,0,pi*2,false);
for(let x of [-.49,0,.49]){let hole=new T.Path;hole.absarc(x,0,x===0?.108:.217,0,pi*2,true);head.holes.push(hole)}
ext(head,.1,edge,0,3.57,0).rotation.x=-pi/2;
for(let s of [-1,1]){
box(.2,2.28,.82,casing,s*1.34,-.43,-.56);box(.51,.18,1.39,dark,s*1.29,-1.68,-.25);
cyl(.085,2.95,steel,s*1.067,2.13,-.09);cyl(.14,.15,dark,s*1.067,3.68,-.09,S,.14,6);
shaft(.085,.05,steel,s*1.34,-1.48,-.125)
}
box(2.8,.18,.94,casing,0,-1.57,-.55);box(2.62,.19,.6,casing,0,.62,-.74);shaft(.48,.94,dark,0,-.62,-.59);
const crank=group();crank.position.y=-.62;
for(let z of [-.365,.36]){
let sh=new T.Shape();sh.moveTo(-.21,1);sh.quadraticCurveTo(0,1.27,.21,1);sh.lineTo(.35,.13);sh.lineTo(.68,-.43);sh.absarc(0,0,.805,-.565,-2.576,true);sh.lineTo(-.35,.13);sh.closePath();ext(sh,.17,z<0?dark:casing,0,0,z,true,crank)
}
shaft(.17,.88,gold,0,.94,.02,crank);shaft(.26,.4,steel,0,0,.64,crank);shaft(.16,.08,dark,0,0,.87,crank);box(.065,.12,.09,gold,0,.135,.88,crank);
const piston=group();cyl(.891,.62,steel,0,.12,0,piston);cyl(.898,.065,edge,0,.453,0,piston);
for(let y of [.23,.32,.398])cyl(.896,.034,black,0,y,0,piston);
shaft(.125,.075,dark,0,-.015,.871,piston);shaft(.084,.08,steel,0,-.015,.878,piston);
const rod=group();let outline=new T.Shape();outline.moveTo(-.21,0);for(let [x,y] of [[-.1,.4],[-.075,2.26],[-.148,2.55],[.148,2.55],[.075,2.26],[.1,.4],[.21,0]])outline.lineTo(x,y);outline.closePath();
ext(outline,.18,gold,0,0,-.08,true,rod);box(.063,1.88,.055,steel,0,1.35,.114,rod);shaft(.25,.29,gold,0,0,0,rod);shaft(.153,.32,steel,0,0,0,rod);
const valves=[],springs=[],paths=[];
function tube(curve,r,m){return mesh(new T.TubeGeometry(curve,96,r,16,false),m)}
for(let s of [-1,1]){
let curve=new T.CatmullRomCurve3([[2.23,4.02],[1.56,4.02],[.94,3.99],[.60,3.86],[.49,3.67]].map(([x,y])=>new T.Vector3(s*x,y,0)));paths.push(curve);
let pm=(s<0?blue:rust).clone();pm.transparent=true;pm.opacity=.29;pm.depthWrite=false;tube(curve,.208,pm);
for(let x of [1.97,2.2]){let ring=mesh(new T.TorusGeometry(.206,.034,12,48),s<0?blue:rust,s*x,4.02,0);ring.rotation.y=pi/2}
let x=s*.49,v=group();v.position.x=x;valves.push(v);cyl(.211,.074,dark,0,3.545,0,v,.256);cyl(.05,.99,steel,0,4.04,0,v);cyl(.157,.06,gold,0,4.51,0,v);cyl(.139,.18,casing,x,3.982,0);
let pts=[];for(let i=0;i<=200;i++){let a=i*pi/20;pts.push(new T.Vector3(.119*cos(a),i*.44/200,.119*sin(a)))}let sp=tube(new T.CatmullRomCurve3(pts),.024,steel);sp.position.set(x,4.045,0);springs.push(sp)
}
cyl(.104,.45,steel,0,3.77,0);cyl(.16,.16,dark,0,4,0,S,.16,6);cyl(.092,.4,white,0,4.26,0);for(let i=0;i<5;i++)cyl(.124,.046,white,0,4.13+i*.062,0);cyl(.081,.128,gold,0,4.52,0);box(.032,.12,.04,dark,.058,3.52,.03);
const gasMat=new T.MeshBasicMaterial({transparent:true,depthWrite:false}),gas=cyl(.903,1,gasMat,0,0,0);
const dots=[];for(let i=0;i<76;i++)dots.push(mesh(new T.SphereGeometry(1,12,9),new T.MeshBasicMaterial({transparent:true,depthWrite:false})));
const arrows=[];
for(let j=0;j<3;j++){let a=group(),m=new T.MeshBasicMaterial();cyl(.036,.16,m,0,-.058,0,a);cyl(0,.14,m,0,.087,0,a,.086,20);arrows.push(a)}
const flare=group();flare.position.set(0,3.475,.12);
for(let i=0;i<12;i++){let ray=box(i%2?.017:.028,i%2?.17:.26,.025,new T.MeshBasicMaterial({color:i%2?0xffba35:0xffffd6}),0,0,0,flare);let a=i*pi/6;ray.rotation.z=a;ray.position.set(-.135*sin(a),.135*cos(a),0)}
const names=['进气','压缩','做功','排气'],cols=['#267d9e','#567467','#c4582e','#687980'],msg=['混合气吸入 · 活塞下行','混合气压缩 · 活塞上行','燃气膨胀 · 活塞下行','废气排出 · 活塞上行'];
$('timeline').innerHTML=names.map((n,i)=>`<div class="seg"><i style="background:${cols[i]}"></i><span><small>0${i+1}</small>${n}</span></div>`).join('');
const defs=[['进气门',-1,174,175],['排气门',1,812,189],['火花塞',1,735,87],['活塞',-1,176,394],['连杆',1,804,502],['曲轴',-1,174,659]];
$('leaders').innerHTML=defs.map(([n,s,x,y],i)=>`<g><path/><circle r="3"/><text x="${x}" y="${y-10}" text-anchor="${s<0?'end':'start'}">${n}</text>${i<2?`<text x="${x}" y="${y+23}" text-anchor="${s<0?'end':'start'}" style="font:15px monospace"></text>`:''}</g>`).join('');
function label(i,px,py,pz){let q=new T.Vector3(px,py,pz).project(C),X=(q.x+1)*492,Y=(1-q.y)*401,[,s,x,y]=defs[i],g=$('leaders').children[i];g.children[0].setAttribute('d',`M${x+s*75} ${y} H${x-s*13} L${X} ${Y}`);g.children[1].setAttribute('cx',X);g.children[1].setAttribute('cy',Y)}
window.seek=async t=>{
t=Math.max(0,Math.min(10,t));let deg=Math.min(720,t*720/9.8),a=deg*pi/180,k=Math.min(3,Math.floor(deg/180)),u=deg/180-k;
let x=.94*sin(a),y=-.62+.94*cos(a),py=y+Math.sqrt(2.55**2-x*x),top=py+.486,h=3.57-top;
crank.rotation.z=-a;piston.position.y=py;rod.position.set(x,y,0);rod.rotation.z=Math.asin(x/2.55);
for(let i=0;i<2;i++){let lift=k===(i?3:0)?.249*sin(pi*u):0;valves[i].position.y=-lift;springs[i].scale.y=1-lift/.44;let tx=$('leaders').children[i].lastElementChild;tx.textContent=lift>.0001?'开启 / OPEN':'关闭 / SHUT';tx.style.fill=lift>.0001?(i?'#9f654b':'#237da2'):'#78867d'}
gas.position.y=top+h/2;gas.scale.y=h;gasMat.color.setHex([0x42aee2,0x3c95c4,0xff8b22,0x889397][k]);gasMat.opacity=[.27,.25+.18*u,.54-.21*u,.36][k];
flare.visible=k===2&&u<.24;flare.scale.setScalar((.72+1.05*Math.abs(cos(u*46)))*(1-.6*Math.min(1,u/.24)));
dots.forEach((p,i)=>{let f=(i*.618034+t*.94)%1,ang=i*2.4,rad=.82*Math.sqrt((i*.754877+.13)%1);
if(i<24&&(k===0||k===3)){let j=k===0?0:1,v=paths[j].getPoint(j?1-f:f);p.position.set(v.x+.06*sin(ang),v.y+.1*cos(ang),v.z+.085*sin(ang*2));p.scale.set(.046,.03,.03);p.material.opacity=.82*sin(pi*u)}
else{p.position.set(rad*cos(ang),top+.035+(h-.07)*f,rad*sin(ang));let r=k===2?.027+.045*sin(pi*f):.023;p.scale.set(r,r*(k===2?1.7:1),r);p.material.opacity=k===2?.76*(1-u*.72):.53}p.material.color.setHex([0x198ec7,0x368ab3,i%3?0xffcd56:0xff7924,0x647277][k])});
arrows.forEach((p,i)=>{p.visible=(k===0||k===3)&&sin(pi*u)>.025;if(!p.visible)return;let j=k===3?1:0,f=(i/3+t*.69)%1,curve=paths[j],d=j?1-f:f;p.position.copy(curve.getPoint(d));p.quaternion.setFromUnitVectors(new T.Vector3(0,1,0),curve.getTangent(d).multiplyScalar(j?-1:1));p.scale.setScalar(Math.min(1,f*10,(1-f)*10));p.children[0].material.color.setHex(j?0x515f64:0x097aa7)});
label(0,-.55,3.54+valves[0].position.y,.17);label(1,.57,3.54+valves[1].position.y,.17);label(2,0,4.36,.12);label(3,-.65,py+.16,.59);label(4,x*.53,(py+y)/2,.13);label(5,0,-.62,.91);
$('idx').textContent='0'+(k+1)+'/04';$('stroke').textContent=names[k];$('stroke').style.color=cols[k];$('angle').textContent=Math.floor(deg+1e-7)+'°';$('detail').textContent=deg===720?'循环完成 · 返回上止点':msg[k];
document.querySelectorAll('.seg i').forEach((b,i)=>b.style.width=100*Math.min(1,Math.max(0,deg/180-i))+'%');R.render(S,C)
};
await document.fonts.ready;await window.seek(0);window.READY=true;
</script></body></html>
```