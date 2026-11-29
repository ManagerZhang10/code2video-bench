改动：改用带导口的窄槽和交错堆球，让钟形轮廓随球数增长更明显，并将红色正态曲线与槽内球数刻度对齐。

```html
<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>09 — 高尔顿板</title>
<style>
html,body{width:100%;height:100%;margin:0;overflow:hidden;background:#101b21}
canvas{display:block;width:100vw;height:100vh}
</style>
</head>
<body>
<canvas id="screen" width="1080" height="1440" aria-label="高尔顿板：小球经过十二排钉子后落入十三个槽，红线表示正态近似。"></canvas>
<script>
'use strict';
window.DUR=10;
window.READY=false;

const screen=document.getElementById('screen'),c=screen.getContext('2d');
const W=1080,H=1440,X=540,DX=65,Y0=414,DY=43,ROWS=12;
const BR=6,PR=6.25,G=6500,FEED=334,ENTRY=983,FLOOR=1286,THROAT=1034;
const PITCH=12.3,LAYER=PITCH*Math.sqrt(3)/2,UNIT=LAYER/1.5,HALF=12.35;
const mint='#9af2ce',ink='#f0f5ee',muted='#a7bbbb',red='#ff8176';
const sans='"Noto Sans CJK SC","Microsoft YaHei","PingFang SC",sans-serif';
const mono='"DejaVu Sans Mono",monospace';
const clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x));
const ease=x=>{x=clamp(x);return x*x*(3-2*x);};
const slot=k=>X+(k-6)*DX;
const pad=(n,w=2)=>String(n).padStart(w,'0');

function rng(seed){
  return ()=>{
    seed=(seed+0x6D2B79F5)|0;
    let v=Math.imul(seed^(seed>>>15),seed|1);
    v^=v+Math.imul(v^(v>>>7),v|61);
    return ((v^(v>>>14))>>>0)/4294967296;
  };
}
const coin=rng(9041287),jitter=rng(453293);
const rows=Array.from({length:ROWS},(_,r)=>Array.from({length:r+1},(_,j)=>({
  x:X+(j-r/2)*DX,y:Y0+r*DY,hits:[]
})));
const bins=Array.from({length:13},()=>[]),balls=[];

function arcAt(b,t){
  for(let i=0;i<b.arcs.length;i++){
    const a=b.arcs[i];
    if(t<=a.end||i===b.arcs.length-1){
      const s=t-a.t;
      return [a.x+a.vx*s,a.y+(a.vy+G*s*.5)*s];
    }
  }
}

function flight(){
  const pts=[{t:0,x:X+(jitter()-.5)*2,y:FEED}],contacts=[];
  let t=.103,j=0;
  for(let r=0;r<ROWS;r++){
    const p=rows[r][j],d=coin()<.5?-1:1;
    contacts.push(p);
    pts.push({t,x:p.x+d*3,y:p.y-11});
    if(d>0)j++;
    t+=r===ROWS-1?.201+.012*jitter():.130+.010*jitter();
  }
  pts.push({t,x:slot(j)+(jitter()-.5)*3,y:ENTRY});

  // Place the center one combined radius from each peg, along the impulse normal.
  for(let pass=0;pass<12;pass++){
    for(let i=1;i<=ROWS;i++){
      const a=pts[i-1],b=pts[i],z=pts[i+1],p=contacts[i-1];
      const u=b.t-a.t,v=z.t-b.t;
      const nx=(z.x-b.x)/v-(b.x-a.x)/u;
      const ny=(z.y-b.y)/v-(b.y-a.y)/u-G*(v+u)*.5;
      const m=(BR+PR)/Math.hypot(nx,ny);
      b.x=p.x+nx*m;b.y=p.y+ny*m;
    }
  }
  const arcs=pts.slice(0,-1).map((a,i)=>{
    const z=pts[i+1],d=z.t-a.t;
    return {x:a.x,y:a.y,t:a.t,end:z.t,vx:(z.x-a.x)/d,vy:(z.y-a.y)/d-G*d*.5};
  });
  return {pts,contacts,arcs,bin:j,span:t,shade:(jitter()*4)|0};
}

function clearAt(b,born){
  const end=born+b.span;
  for(let i=balls.length-1;i>=0;i--){
    const a=balls[i];
    if(born-a.born>1.88)break;
    const until=Math.min(end,a.enter);
    for(let q=born;q<=until;q+=.0045){
      const [x,y]=arcAt(b,q-born),[ax,ay]=arcAt(a,q-a.born);
      if((x-ax)**2+(y-ay)**2<(2*BR+1)**2)return false;
    }
  }
  return true;
}
let born=0;
for(let i=0;i<330;i++){
  const b=flight();
  if(i)born+=.028+.003*jitter();
  while(!clearAt(b,born))born+=.005;
  if(born>=window.DUR)break;
  b.born=born;b.enter=born+b.span;
  b.contacts.forEach((p,r)=>p.hits.push(born+b.pts[r+1].t));
  balls.push(b);bins[b.bin].push(b);
}
for(const row of rows)for(const p of row)p.hits.sort((a,b)=>a-b);

for(const list of bins){
  list.sort((a,b)=>a.enter-b.enter);
  list.forEach((b,i)=>{
    const m=i%3,layer=2*Math.floor(i/3)+(m===2?1:0);
    b.x=slot(b.bin)+(m===2?0:(m===0?-1:1)*(b.bin%2?-1:1)*PITCH/2);
    b.y=FLOOR-BR-layer*LAYER;
    const a=b.arcs.at(-1),vy=a.vy+G*(a.end-a.t),dy=b.y-ENTRY;
    const d=2*dy/(vy+Math.sqrt(vy*vy+2*G*dy));
    b.hit=Math.max(b.enter+d,i?list[i-1].hit+.018:0);
    b.end=b.hit+.034;
    b.inVX=a.vx;
  });
}

function position(b,t){
  if(t>=b.hit){
    const u=clamp((t-b.hit)/(b.end-b.hit));
    return [b.x,b.y-4.8*u*(1-u)];
  }
  if(t>=b.enter){
    const a=b.pts.at(-1),d=b.hit-b.enter,s=t-b.enter;
    const align=Math.min(.060,d*.65);
    const u=clamp(s/align);
    const x=a.x+(b.x-a.x)*ease(u)+b.inVX*align*u*(1-u)*(1-u);
    return [x,a.y+((b.y-a.y)/d-G*d/2)*s+G*s*s/2];
  }
  return arcAt(b,t-b.born);
}

function rect(x,y,w,h,r,fill,stroke){
  c.beginPath();c.roundRect(x,y,w,h,r);
  if(fill){c.fillStyle=fill;c.fill();}
  if(stroke){c.strokeStyle=stroke;c.lineWidth=1;c.stroke();}
}
function line(x,y,z,w,color,width=1){
  c.beginPath();c.moveTo(x,y);c.lineTo(z,w);
  c.lineWidth=width;c.strokeStyle=color;c.stroke();
}
function dot(x,y,r,color){
  c.beginPath();c.arc(x,y,r,0,Math.PI*2);c.fillStyle=color;c.fill();
}
function text(s,x,y,size,color,weight=500,font=sans,align='left'){
  c.font=`${weight} ${size}px ${font}`;
  c.fillStyle=color;c.textAlign=align;c.textBaseline='alphabetic';
  c.fillText(s,x,y);
}

const plate=document.createElement('canvas');plate.width=W;plate.height=H;
function backdrop(){
  const bg=c.createLinearGradient(0,0,0,H);
  bg.addColorStop(0,'#17252b');bg.addColorStop(1,'#0d171c');
  c.fillStyle=bg;c.fillRect(0,0,W,H);

  rect(55,48,7,19,2,mint);
  text('09 — 测试 · 物理仿真',77,66,23,muted,650);
  text('高尔顿板',50,171,94,ink,800);
  const lead='一颗颗随机，一堆就是';
  text(lead,55,227,34,ink);
  text('正态',55+c.measureText(lead).width,227,34,red,800);

  line(55,254,1025,254,'#385054');
  text('12 排钉子',55,290,21,muted,600);
  dot(175,283,2.4,'#729890');
  text('13 个收集槽',192,290,21,muted,600);
  rect(693,265,332,41,8,'#22383b','#416063');
  text('已落下的球数',710,292,20,ink,550);
  text('颗',1008,292,18,muted,600,sans,'right');

  const halo=c.createRadialGradient(X,650,30,X,650,650);
  halo.addColorStop(0,'#2a4547');halo.addColorStop(1,'#122026');
  rect(49,319,982,1012,23,halo,'#486064');
  c.save();
  c.beginPath();c.roundRect(50,320,980,1010,22);c.clip();
  for(let x=68;x<1030;x+=20)for(let y=337;y<1329;y+=20)dot(x,y,.8,'rgba(179,218,205,.14)');

  c.beginPath();
  c.moveTo(X-28,364);c.lineTo(X+28,364);
  c.lineTo(972,948);c.lineTo(972,FLOOR+10);
  c.lineTo(108,FLOOR+10);c.lineTo(108,948);c.closePath();
  c.fillStyle='rgba(104,168,156,.075)';c.fill();
  c.lineWidth=1;c.strokeStyle='rgba(177,216,204,.24)';c.stroke();
  c.setLineDash([4,8]);line(X,367,X,957,'#466965');c.setLineDash([]);

  for(let r=0;r<ROWS;r++){
    const y=Y0+r*DY,ext=r*DX/2+17;
    text(pad(r+1),79,y+5,14,'#abc0bd',500,mono);
    line(107,y,118,y,'#658381');
    line(X-ext,y,X+ext,y,'rgba(184,222,211,.14)');
  }

  line(112,955,968,955,'#567778');
  rect(122,941,119,28,5,'#20363b','#507171');
  text('收 集 槽',181.5,961,15,ink,650,sans,'center');
  text('颗',104,1003,15,muted,550,sans,'right');

  for(let k=0;k<13;k++){
    const x=slot(k),left=x-DX/2;
    rect(left,ENTRY,DX,FLOOR-ENTRY,0,k===6?'#203538':k%2?'#16272c':'#192c30');
    c.beginPath();
    c.moveTo(left+3,ENTRY);c.lineTo(x+DX/2-3,ENTRY);
    c.lineTo(x+HALF,THROAT);c.lineTo(x+HALF,FLOOR);
    c.lineTo(x-HALF,FLOOR);c.lineTo(x-HALF,THROAT);c.closePath();
    c.fillStyle=k===6?'#294648':'#20383b';c.fill();
    for(const s of [-1,1]){
      line(x+s*(DX/2-3),ENTRY,x+s*HALF,THROAT,'#638784',1.3);
      line(x+s*HALF,THROAT,x+s*HALF,FLOOR,'#50716f',1.05);
    }
    line(left,ENTRY,left,FLOOR,'#385456');
    line(left-2,ENTRY,left+3,ENTRY,'#95b5ac',1.45);
    text(String(k),x,1313,17,k===6?mint:muted,k===6?700:500,mono,'center');
  }
  line(slot(12)+DX/2,ENTRY,slot(12)+DX/2,FLOOR,'#385456');
  for(const count of [10,20,30]){
    const y=FLOOR-count*UNIT;
    text(String(count),104,y+5,15,muted,500,mono,'right');
    line(111,y,118,y,'#658381');
    c.setLineDash([3,6]);line(118,y,962,y,'rgba(166,207,198,.24)');c.setLineDash([]);
  }
  line(116,FLOOR+.5,964,FLOOR+.5,'#8aa6a1',2);
  c.restore();

  for(const x of [66,1014])for(const y of [337,1313]){
    dot(x,y,3.5,'#5f7c7b');line(x-1.5,y+1,x+1.5,y-1,'#1a2b31');
  }
  text('槽号 = 向右弹开的次数',55,1376,20,muted,550);
  line(793,1369,833,1369,red,3.4);
  text('正态近似',847,1376,20,ink,650);
  rect(55,1404,970,3,1.5,'#30494d');
}

function peg(p,t){
  let g=0;
  for(let i=p.hits.length-1;i>=0;i--){
    if(p.hits[i]<=t){g=Math.exp(-(t-p.hits[i])*35);break;}
  }
  if(g>.065){
    c.globalAlpha=g*.74;
    c.beginPath();c.arc(p.x,p.y,PR+2.5+(1-g)*5,0,Math.PI*2);
    c.strokeStyle=mint;c.lineWidth=1.6;c.stroke();
    c.globalAlpha=1;
  }
  dot(p.x,p.y+1.5,PR+1,'#15262b');
  dot(p.x,p.y,PR,g>.48?'#c8e4d8':'#849d99');
  dot(p.x-1.65,p.y-1.8,2.05,'#cfddd5');
}

const palette=['#65d7b5','#8befc8','#b1f9d7','#72cebd'];
function bead(b,x,y,live){
  dot(x,y+.45,BR,'#163837');
  dot(x,y,BR,palette[b.shade]);
  dot(x-1.55,y-1.65,1.55,live?'#f3fff4':'#d9ffec');
}

function bell(n){
  if(!n)return;
  const sigma=DX*Math.sqrt(3);
  const scale=n*UNIT*DX/(sigma*Math.sqrt(2*Math.PI));
  function y(x){return FLOOR-1-scale*Math.exp(-.5*((x-X)/sigma)**2);}
  c.save();
  c.globalAlpha=.34+.66*ease(n/26);
  c.beginPath();
  for(let x=118;x<=962;x+=2){
    if(x===118)c.moveTo(x,y(x));else c.lineTo(x,y(x));
  }
  c.lineCap='round';c.lineJoin='round';
  c.strokeStyle='#142328';c.lineWidth=7;c.stroke();
  c.strokeStyle=red;c.lineWidth=3.65;c.stroke();
  c.restore();
}

function render(t){
  c.drawImage(plate,0,0);
  rect(X-18,324,36,41,5,'#1a3034','#72958d');
  rect(X-8,327,16,39,3,'#0c191e');
  for(const row of rows)for(const p of row)peg(p,t);

  let n=0;
  for(const list of bins)for(const b of list){
    if(t>=b.hit)n++;
    if(t>=b.end)bead(b,b.x,b.y,false);
  }
  for(const b of balls){
    if(t<b.born||t>=b.end)continue;
    const [x,y]=position(b,t);
    if(y>367&&y<ENTRY&&t-b.born>.011){
      const [px,py]=position(b,t-.011);
      line(px,py,x,y,'rgba(143,248,216,.27)',2.4);
    }
    bead(b,x,y,true);
  }
  bell(n);
  line(X-18,331,X-18,366,'#8eb1a6',1.5);
  line(X+18,331,X+18,366,'#8eb1a6',1.5);
  line(X-18,366,X-8,366,'#8eb1a6',1.5);
  line(X+8,366,X+18,366,'#8eb1a6',1.5);
  text(pad(n,3),973,297,33,mint,750,mono,'right');
  if(t>0)rect(55,1404,970*t/window.DUR,3,1.5,'#83dabd');
}

window.seek=async(t)=>{render(clamp(Number(t)||0,0,window.DUR));};
(async()=>{
  await document.fonts.ready;
  backdrop();
  plate.getContext('2d').drawImage(screen,0,0);
  await window.seek(0);
  window.READY=true;
})();
</script>
</body>
</html>
```