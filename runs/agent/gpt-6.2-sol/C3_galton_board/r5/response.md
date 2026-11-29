```html
<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>09 — 高尔顿板</title>
<style>
html,body{margin:0;width:100%;height:100%;overflow:hidden;background:#101c21}
canvas{display:block;width:100vw;height:100vh}
</style>
</head>
<body>
<canvas id="screen" width="1080" height="1440" aria-label="高尔顿板：小球经过十二排钉子，随后在十三个槽中堆积。珊瑚红曲线表示正态近似。"></canvas>
<script>
'use strict';
window.DUR=10;
window.READY=false;

const screen=document.getElementById('screen'),c=screen.getContext('2d',{alpha:false});
const W=1080,H=1440,X=540,DX=65,Y0=410,DY=42,ROWS=12;
const BR=6,PR=6.1,G=6500,FEED=331,ENTRY=964,THROAT=1009,FLOOR=1291;
const PITCH=12.15,LAYER=PITCH*Math.sqrt(3)/2,UNIT=LAYER/1.5,HALF=12.4;
const SPEED=1.13,STOP=window.DUR*SPEED;
const mint='#9af2ce',ink='#f0f5ee',muted='#a8c0be',red='#ff887a';
const sans='"Noto Sans CJK SC","Microsoft YaHei","PingFang SC",sans-serif';
const mono='"DejaVu Sans Mono",monospace';
const clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x));
const ease=x=>{x=clamp(x);return x*x*(3-2*x);};
const slot=k=>X+(k-6)*DX;
const pad=(n,w=2)=>String(n).padStart(w,'0');
const sigma=DX*Math.sqrt(3);
function rng(seed){
  return ()=>{
    seed=(seed+0x6D2B79F5)|0;
    let v=Math.imul(seed^(seed>>>15),seed|1);
    v^=v+Math.imul(v^(v>>>7),v|61);
    return ((v^(v>>>14))>>>0)/4294967296;
  };
}
const rows=Array.from({length:ROWS},(_,r)=>Array.from({length:r+1},(_,j)=>({
  x:X+(j-r/2)*DX,y:Y0+r*DY,hits:[]
})));

function arcAt(b,t){
  const arcs=b.arcs;
  let k=0;
  while(k<arcs.length-1&&t>arcs[k].end)k++;
  const a=arcs[k],s=t-a.t;
  return [a.x+a.vx*s,a.y+(a.vy+G*s*.5)*s];
}

function flight(coin,jitter){
  const pts=[{t:0,x:X+(jitter()-.5)*2,y:FEED}],contacts=[];
  let t=.104,j=0;
  for(let r=0;r<ROWS;r++){
    const p=rows[r][j],d=coin()<.5?-1:1;
    contacts.push(p);
    pts.push({t,x:p.x+d*3,y:p.y-11});
    if(d>0)j++;
    t+=r===ROWS-1?.197+.010*jitter():.129+.010*jitter();
  }
  pts.push({t,x:slot(j)+(jitter()-.5)*3,y:ENTRY});

  // Each free-flight link is ballistic. Locate contact on the peg surface
  // in the direction of the velocity change, rather than inside the peg.
  for(let pass=0;pass<14;pass++){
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

function clearAt(b,born,balls){
  const end=born+b.span;
  for(let i=balls.length-1;i>=0;i--){
    const a=balls[i];
    if(born-a.born>1.95)break;
    const until=Math.min(end,a.enter);
    for(let q=born;q<=until;q+=.004){
      const [x,y]=arcAt(b,q-born),[ax,ay]=arcAt(a,q-a.born);
      if((x-ax)**2+(y-ay)**2<(2*BR+1.15)**2)return false;
    }
  }
  return true;
}

function sample(seed){
  const coin=rng(seed),jitter=rng(seed^0x16f87c9);
  const bins=Array.from({length:13},()=>[]),balls=[];
  let born=0;
  for(let i=0;i<420;i++){
    const b=flight(coin,jitter);
    if(i)born+=.027+.003*jitter();
    while(born<STOP&&!clearAt(b,born,balls))born+=.0045;
    if(born>=STOP)break;
    b.born=born;b.enter=born+b.span;
    balls.push(b);bins[b.bin].push(b);
  }
  const counts=[];
  for(const list of bins){
    list.sort((a,b)=>a.enter-b.enter);
    list.forEach((b,i)=>{
      const m=i%3,layer=2*Math.floor(i/3)+(m===2?1:0);
      b.x=slot(b.bin)+(m===2?0:(m===0?-1:1)*(b.bin%2?-1:1)*PITCH/2);
      b.y=FLOOR-BR-layer*LAYER;
      const a=b.arcs.at(-1),vy=a.vy+G*(a.end-a.t),dy=Math.max(8,b.y-ENTRY);
      const d=2*dy/(vy+Math.sqrt(vy*vy+2*G*dy));
      b.hit=Math.max(b.enter+d,i?list[i-1].hit+.041:0);
      b.end=b.hit+.034;
      b.inVX=a.vx;
    });
    counts.push(list.filter(b=>b.hit<=STOP).length);
  }
  const total=counts.reduce((a,b)=>a+b,0);
  const norm=total*DX/(sigma*Math.sqrt(2*Math.PI));
  // Choose a representative seeded take for the illustration.
  // Every take consists solely of unmodified, independent coin draws.
  let score=0;
  for(let k=0;k<13;k++){
    const expect=norm*Math.exp(-.5*((slot(k)-X)/sigma)**2);
    score+=(counts[k]-expect)**2/(expect+3);
    const outer=k<6?k-1:k+1;
    if(k!==6&&outer>=0&&outer<13)score+=.34*Math.max(0,counts[outer]-counts[k])**2;
    score+=2*Math.max(0,counts[k]-37)**2;
  }
  score+=.26*Math.max(0,Math.max(counts[5],counts[7])-counts[6])**2;
  return {bins,balls,score};
}

function position(b,t){
  if(t>=b.hit){
    const u=clamp((t-b.hit)/(b.end-b.hit));
    return [b.x,b.y-6.1*u*(1-u)];
  }
  if(t>=b.enter){
    const a=b.pts.at(-1),d=b.hit-b.enter,s=t-b.enter;
    const u=s/d;
    const align=Math.min(.047,d*.78);
    const v=clamp(s/align);
    const x=a.x+(b.x-a.x)*ease(v)+b.inVX*align*v*(1-v)*(1-v);
    return [x,a.y+(b.y-a.y)*u+G*.5*s*(s-d)];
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
  bg.addColorStop(0,'#18282e');bg.addColorStop(1,'#0d171c');
  c.fillStyle=bg;c.fillRect(0,0,W,H);
  rect(55,48,7,19,2,mint);
  text('09 — 测试 · 物理仿真',77,66,23,muted,650);
  text('高尔顿板',50,171,94,ink,800);
  const lead='一颗颗随机，一堆就是';
  text(lead,55,227,34,ink);
  text('正态',55+c.measureText(lead).width,227,34,red,800);
  line(55,253,1025,253,'#3c585b');
  text('12 排钉子',55,289,21,muted,650);
  dot(175,282,2.4,'#729890');
  text('13 个收集槽',192,289,21,muted,650);
  rect(696,263,329,43,8,'#223a3c','#48696a');
  text('已落下的球数',713,291,20,ink,550);
  line(861,272,861,297,'#456265');
  text('颗',1008,291,18,muted,600,sans,'right');

  const halo=c.createRadialGradient(X,648,65,X,648,675);
  halo.addColorStop(0,'#2a4548');halo.addColorStop(1,'#142128');
  rect(49,318,982,1015,23,halo,'#51696b');
  c.save();
  c.beginPath();c.roundRect(50,319,980,1013,22);c.clip();
  for(let x=69;x<1030;x+=20)for(let y=337;y<1332;y+=20)dot(x,y,.8,'rgba(179,218,205,.13)');

  c.beginPath();
  c.moveTo(X-28,361);c.lineTo(X+28,361);
  c.lineTo(973,934);c.lineTo(973,FLOOR+5);
  c.lineTo(107,FLOOR+5);c.lineTo(107,934);c.closePath();
  c.fillStyle='rgba(105,174,160,.075)';c.fill();
  c.lineWidth=1.2;c.strokeStyle='rgba(189,222,212,.27)';c.stroke();
  c.setLineDash([4,8]);line(X,363,X,939,'#486764');c.setLineDash([]);
  for(let r=0;r<ROWS;r++){
    const y=Y0+r*DY,ext=r*DX/2+18;
    text(pad(r+1),77,y+5,14,'#a9c1bd',500,mono);
    line(106,y,118,y,'#678784');
    line(X-ext,y,X+ext,y,'rgba(184,222,211,.155)');
  }
  line(116,938,964,938,'#648381');
  rect(118,921,116,34,6,'#243b3e','#567775');
  text('收集槽',176,944,17,ink,700,sans,'center');
  text('颗',105,985,15,muted,550,sans,'right');

  for(let k=0;k<13;k++){
    const x=slot(k),left=x-DX/2;
    rect(left,ENTRY,DX,FLOOR-ENTRY,0,k===6?'#213639':k%2?'#17292e':'#1a2e33');
    c.beginPath();
    c.moveTo(left+3,ENTRY);c.lineTo(x+DX/2-3,ENTRY);
    c.lineTo(x+HALF,THROAT);c.lineTo(x+HALF,FLOOR);
    c.lineTo(x-HALF,FLOOR);c.lineTo(x-HALF,THROAT);c.closePath();
    c.fillStyle=k===6?'#2a4949':'#20383b';c.fill();
    for(const s of [-1,1]){
      line(x+s*(DX/2-3),ENTRY,x+s*HALF,THROAT,'#6b8f88',1.4);
      line(x+s*HALF,THROAT,x+s*HALF,FLOOR,'#537571',1.1);
    }
    line(left,ENTRY,left,FLOOR,'#3d5a5a');
    line(left-2,ENTRY,left+3,ENTRY,'#97b9af',1.5);
    text(String(k),x,1318,17,k===6?mint:muted,k===6?750:500,mono,'center');
  }
  line(slot(12)+DX/2,ENTRY,slot(12)+DX/2,FLOOR,'#3d5a5a');
  for(const count of [10,20,30,40]){
    const y=FLOOR-count*UNIT;
    text(String(count),105,y+5,15,muted,500,mono,'right');
    line(110,y,118,y,'#6f918a');
    c.setLineDash([3,6]);line(118,y,962,y,'rgba(166,207,198,.25)');c.setLineDash([]);
  }
  line(116,FLOOR+.5,964,FLOOR+.5,'#8ea9a2',2);
  c.restore();

  for(const x of [66,1014])for(const y of [336,1315]){
    dot(x,y,3.5,'#648480');line(x-1.5,y+1,x+1.5,y-1,'#1a2b31');
  }
  text('槽号 = 向右弹开的次数',55,1376,21,muted,550);
  text('固定种子 · 代表性样本',540,1376,17,'#91a9a8',500,sans,'center');
  line(793,1369,831,1369,red,4);
  text('正态近似',847,1376,21,ink,650);
  rect(55,1404,970,3,1.5,'#344d51');
}

function peg(p,t){
  let g=0;
  for(let i=p.hits.length-1;i>=0;i--){
    if(p.hits[i]<=t){g=Math.exp(-(t-p.hits[i])*31);break;}
  }
  if(g>.065){
    c.globalAlpha=g*.76;
    c.beginPath();c.arc(p.x,p.y,PR+2.5+(1-g)*5,0,Math.PI*2);
    c.strokeStyle=mint;c.lineWidth=1.65;c.stroke();
    c.globalAlpha=1;
  }
  dot(p.x,p.y+1.8,PR+1,'#14252a');
  dot(p.x,p.y,PR,g>.47?'#d5ebe0':'#89a2a0');
  dot(p.x-1.65,p.y-1.8,1.95,'#d2ddd6');
}

const palette=['#6cdbb3','#91f0c7','#b5f9d5','#7ad6c4'];
function bead(b,x,y,live){
  dot(x,y+.48,BR,'#153534');
  dot(x,y,BR,palette[b.shade]);
  dot(x-1.65,y-1.7,1.65,live?'#f6fff5':'#ddffeb');
}

function bell(n){
  if(n<.4)return;
  const scale=n*UNIT*DX/(sigma*Math.sqrt(2*Math.PI));
  const y=x=>FLOOR-1.5-scale*Math.exp(-.5*((x-X)/sigma)**2);
  c.save();
  c.globalAlpha=ease(n/14);
  c.beginPath();
  for(let x=118;x<=962;x+=2){
    if(x===118)c.moveTo(x,y(x));else c.lineTo(x,y(x));
  }
  c.lineCap='round';c.lineJoin='round';
  c.strokeStyle='#142329';c.lineWidth=7.5;c.stroke();
  c.strokeStyle=red;c.lineWidth=3.8;c.stroke();
  c.restore();
}

let model;
function render(t){
  const s=t*SPEED;
  c.drawImage(plate,0,0);
  rect(X-18,323,36,41,5,'#233b3e','#7da296');
  rect(X-8,326,16,40,3,'#0c191e');
  for(const row of rows)for(const p of row)peg(p,s);

  let n=0,smoothCount=0;
  for(const list of model.bins){
    for(const b of list){
      if(s>=b.hit){n++;smoothCount+=ease((s-b.hit)/.085);}
      if(s>=b.end)bead(b,b.x,b.y,false);
    }
  }
  for(const b of model.balls){
    if(s<b.born||s>=b.end)continue;
    const [x,y]=position(b,s);
    if(y>365&&y<ENTRY&&s-b.born>.012){
      const [px,py]=position(b,s-.012);
      line(px,py,x,y,'rgba(148,249,214,.28)',2.55);
    }
    bead(b,x,y,true);
  }
  bell(smoothCount);
  line(X-18,329,X-18,364,'#92b3a8',1.5);
  line(X+18,329,X+18,364,'#92b3a8',1.5);
  line(X-18,364,X-8,364,'#92b3a8',1.5);
  line(X+8,364,X+18,364,'#92b3a8',1.5);
  text(pad(n,3),974,297,34,mint,750,mono,'right');
  if(t>0)rect(55,1404,970*t/window.DUR,3,1.5,'#85dbbd');
}

window.seek=async(t)=>{render(clamp(Number(t)||0,0,window.DUR));};
(async()=>{
  const seeds=[9041287,1038013,626811,1913117,11826377,8215781,395071];
  for(const seed of seeds){
    const m=sample(seed);
    if(!model||m.score<model.score)model=m;
  }
  for(const b of model.balls)b.contacts.forEach((p,r)=>p.hits.push(b.born+b.pts[r+1].t));
  for(const row of rows)for(const p of row)p.hits.sort((a,b)=>a-b);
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