```html
<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=1080,initial-scale=1">
<title>09 — 高尔顿板</title>
<style>
*{box-sizing:border-box}html,body{width:1080px;height:1440px;margin:0;overflow:hidden;background:#f3f0e7}canvas{display:block;width:1080px;height:1440px}
</style>
</head>
<body><canvas id="plate" width="1080" height="1440"></canvas>
<script>
(()=>{
const c=document.getElementById('plate').getContext('2d');
window.DUR=10;
const paper='#f3f0e7',ink='#192e32',red='#cd4737',mint='#98ddd2',mono='"DejaVu Sans Mono",monospace',sans='"Noto Sans CJK SC","Microsoft YaHei",sans-serif';
function text(s,x,y,size,color,weight=400,font=sans,align='left'){
 c.font=`${weight} ${size}px ${font}`;c.textAlign=align;c.fillStyle=color;c.fillText(s,x,y);
}
function line(x,y,X,Y,color,w=1){c.beginPath();c.moveTo(x,y);c.lineTo(X,Y);c.strokeStyle=color;c.lineWidth=w;c.stroke()}
function circle(x,y,r,color){c.fillStyle=color;c.beginPath();c.arc(x,y,r,0,Math.PI*2);c.fill()}
function rect(x,y,w,h,color){c.fillStyle=color;c.fillRect(x,y,w,h)}
function rounded(x,y,w,h,r,color){c.beginPath();c.roundRect(x,y,w,h,r);c.fillStyle=color;c.fill()}
let seed=90412;
function rand(){seed=(Math.imul(1664525,seed)+1013904223)>>>0;return seed/4294967296}
const P=62,H=35,Y=415,F=1174,step=10.2,total=392;
const binX=k=>540+(k-6)*P;
const balls=[];
for(let i=0;i<total;i++){
 const start=(i+.35*rand())*7.12/total;
 let x=540+(rand()-.5)*5,ts=start+.22;
 let nodes=[{x,y:Y-9,t:ts}],k=0;
 for(let j=0;j<12;j++){
  const bit=rand()<.5?0:1;k+=bit;ts+=.163+rand()*.019;
  nodes.push({x:540+(k-(j+1)/2)*P+(rand()-.5)*4.6,y:Y+(j+1)*H-9,t:ts});
 }
 balls.push({start,nodes,k,exit:ts,color:['#9fe2d2','#81cebf','#b4ead8','#8ad9cb'][i%4],jitter:rand(),i});
}
const counts=Array(13).fill(0),slots=Array(13),last=Array(13).fill(0);
for(const b of [...balls].sort((a,b)=>a.exit-b.exit)){
 let n=counts[b.k]++,row=Math.floor(n/5);
 if(n%5===0){
  slots[b.k]=[0,1,2,3,4];
  for(let q=4;q>0;q--){let j=Math.floor(rand()*(q+1));[slots[b.k][q],slots[b.k][j]]=[slots[b.k][j],slots[b.k][q]]}
 }
 b.x=binX(b.k)+(slots[b.k][n%5]-2)*11.65+(row%2?2.75:-2.75);
 b.y=F-5.8-row*step;
 b.end=Math.max(last[b.k]+.002,b.exit+Math.sqrt((b.y-b.nodes[12].y)/1550));
 last[b.k]=b.end;
}
function bead(x,y,b){
 circle(x,y,5.55,'#193c40');circle(x,y-.3,5.05,b.color);circle(x-1.5,y-2,1.35,'#d4f7e6');
}
function draw(t){
 rect(0,0,1080,1440,paper);
 rect(54,43,9,22,red);text('09 — 测试 · 物理仿真',78,63,23,ink,600);
 text('PROBABILITY LAB   /   PLATE 09',1026,61,17,'#546463',500,mono,'right');
 line(54,86,1026,86,ink,1.6);
 text('高尔顿板',50,190,89,ink,800);
 text('GALTON',1026,149,32,ink,600,mono,'right');
 text('BOARD   /   XII',1026,181,20,'#63716d',400,mono,'right');
 text('一颗颗随机，一堆就是',56,245,34,ink,500);
 c.font=`500 34px ${sans}`;let width=c.measureText('一颗颗随机，一堆就是').width;
 text('正态',56+width,245,34,red,750);
 rounded(42,281,996,969,16,ink);
 // Restrained etching on the instrument backplate
 c.save();c.beginPath();c.roundRect(43,282,994,967,16);c.clip();
 for(let x=75;x<1038;x+=31)line(x,350,x,1175,'#21383b',1);
 for(let y=370;y<1174;y+=35)line(60,y,1020,y,'#21383b',1);
 c.restore();
 text('FIG. 09',76,324,18,'#d8e1d8',600,mono);
 text('双项分布实验'.replace('双项','二项'),181,324,19,'#becdc7',500);
 line(76,342,1004,342,'#496063');
 circle(818,318,5.2,mint);text('落球',832,325,18,'#e0e8df');
 line(901,318,927,318,'#ff866d',3);text('正态',941,325,18,'#e0e8df');
 // Entry hopper with a short, open neck
 c.beginPath();c.moveTo(505,353);c.lineTo(529,375);c.lineTo(529,385);c.lineTo(551,385);c.lineTo(551,375);c.lineTo(575,353);c.fillStyle='#344d50';c.fill();
 for(let s of [-1,1]){
 line(540+s*35,353,540+s*11,375,'#a2afaa',2);line(540+s*11,375,540+s*11,385,'#a2afaa',2);
 }
 for(let j=0;j<12;j++){
  let y=Y+j*H;
  if(j%3===0||j===11){text(String(j+1).padStart(2,'0'),74,y+5,15,'#95aaa5',500,mono);line(104,y,121,y,'#738883')}
  for(let k=0;k<=j;k++){
   let x=540+(k-j/2)*P;
   circle(x+1.5,y+2,5.2,'#112429');circle(x,y,4.7,'#aab9b6');circle(x-1,y-1.2,2,'#eef1df');
  }
 }
 // Transparent collecting channels and engraved slot labels
 const left=binX(0)-31;
 for(let k=0;k<13;k++){
  rect(left+k*P+1,842,P-2,F-842,k%2?'#203b3e':'#233f41');
  text(String(k).padStart(2,'0'),binX(k),1205,16,'#c7d4cb',500,mono,'center');
 }
 for(let k=0;k<=13;k++){
 let x=left+k*P;line(x,838,x,F+2,'#788e8b',2.4);circle(x,838,1.6,'#becec4');
 }
 line(left,F+1,left+13*P,F+1,'#b5c8bd',2);
 let landed=0;
 for(const b of balls){
  if(t<b.start)continue;
  if(t>=b.end){
   landed++;let age=t-b.end;
   bead(b.x,b.y-(age<.09?2.4*Math.sin(Math.PI*age/.09):0),b);continue;
  }
  let n=b.nodes;
  if(t<n[0].t){
   let u=(t-b.start)/(n[0].t-b.start);
   bead(n[0].x,374+32*u*u,b);continue;
  }
  if(t>=b.exit){
   let u=(t-b.exit)/(b.end-b.exit);
   bead(b.x+(n[12].x-b.x)*(1-u)*(1-u),n[12].y+(b.y-n[12].y)*(.17*u+.83*u*u),b);continue;
  }
  let j=0;while(j<11&&t>=n[j+1].t)j++;
  let a=n[j],d=n[j+1],u=(t-a.t)/(d.t-a.t);
  bead(a.x+(d.x-a.x)*u,a.y+H*u*u-9*u*(1-u),b);
 }
 if(landed){
  let amp=landed*step/(5*Math.sqrt(6*Math.PI));
  c.save();c.beginPath();
  for(let x=left;x<=left+13*P;x+=2){
   let z=(x-540)/(Math.sqrt(3)*P),y=F-amp*Math.exp(-.5*z*z);
   x===left?c.moveTo(x,y):c.lineTo(x,y);
  }
  c.strokeStyle='#ff886e';c.lineWidth=3.5;c.stroke();c.restore();
 }
 for(const x of [61,1019])for(const y of [301,1230]){
 circle(x,y,4,'#5b7070');line(x-1.6,y+1.6,x+1.6,y-1.6,'#1b3034',1);
 }
 // Instrument readouts
 line(54,1275,1026,1275,ink,1.5);
 text('已落下的球数',55,1313,23,ink,600);
 text(String(landed).padStart(3,'0'),51,1390,73,ink,600,mono);
 text('颗',201,1385,23,'#546562');
 line(318,1300,318,1392,'#b6c0b6');
 text('路径参数',349,1313,21,'#53635f',500);
 text('12 排钉  /  13 个槽',349,1368,29,ink,600);
 line(713,1300,713,1392,'#b6c0b6');
 text('左右概率',748,1313,21,'#53635f',500);
 text('50 : 50',745,1372,43,ink,500,mono);
}
window.seek=async t=>{draw(Math.max(0,Math.min(10,Number(t)||0)))};
document.fonts.ready.then(async()=>{await window.seek(0);window.READY=true});
})();
</script></body></html>
```