```html
<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>09 — 高尔顿板</title>
<style>
html,body{width:100%;height:100%;margin:0;overflow:hidden;background:#0d171c}
canvas{display:block;width:100vw;height:100vh}
</style>
</head>
<body>
<canvas id="screen" width="1080" height="1440" aria-label="高尔顿板模拟：小球穿过十二排钉子，落入十三个槽中，堆积形成近似钟形的分布。"></canvas>
<script>
'use strict';
window.DUR = 10;
window.READY = false;

const ctx = document.getElementById('screen').getContext('2d');
const W=1080,H=1440, X=540, DX=65, FIRST=419, DY=45, ROWS=12;
const BR=5.15, PR=6.15, OFF=5.05, CONTACT=Math.sqrt((BR+PR)**2-OFF**2);
const G=5300, FEED=343, ENTRY=1006, TOP=1026, FLOOR=1287;
const PITCH=11.05, LAYER=PITCH*Math.sqrt(3)/2, SZ=5;
const mint='#83efce', ink='#eff4e9', muted='#94abae', red='#ff796e';
const sans='"Noto Sans CJK SC","Microsoft YaHei","PingFang SC",sans-serif';
const mono='"DejaVu Sans Mono",monospace';
const clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x));
const mix=(a,b,u)=>a+(b-a)*u;
const smooth=u=>{u=clamp(u);return u*u*(3-2*u)};
const slot=k=>X+(k-6)*DX;
const pad=(n,l=2)=>String(n).padStart(l,'0');

function rng(seed) {
  return ()=> {
    seed=(seed+0x6D2B79F5)|0;
    let a=Math.imul(seed^(seed>>>15),seed|1);
    a^=a+Math.imul(a^(a>>>7),a|61);
    return ((a^(a>>>14))>>>0)/4294967296;
  };
}
const rand=rng(9041287), timing=rng(214007);
const rows=Array.from({length:ROWS},(_,r)=>Array.from({length:r+1},(_,j)=>({
  x:X+(j-r/2)*DX, y:FIRST+r*DY, hits:[]
})));
const balls=[], bins=Array.from({length:13},()=>[]);
let emit=-.023, previous=0;
for(let i=0;i<340;i++){
  const dirs=Array.from({length:ROWS},()=>rand()<.5?-1:1);
  emit+=(dirs[0]===previous?.035:.021)+.005*timing();
  previous=dirs[0];
  if(emit>8.24) break;
  const pts=[{t:emit,x:X+(timing()-.5)*3.2,y:FEED}];
  let j=0,t=emit+.150;
  for(let r=0;r<ROWS;r++){
    const p=rows[r][j];
    p.hits.push(t);
    pts.push({t,x:p.x+dirs[r]*OFF,y:p.y-CONTACT});
    if(dirs[r]>0) j++;
    if(r<ROWS-1) t+=.136+.015*timing();
  }
  t+=.204;
  pts.push({t,x:slot(j)+(timing()-.5)*6,y:ENTRY});
  const ball={born:emit,pts,enter:t,bin:j,shade:Math.floor(timing()*4)};
  balls.push(ball);bins[j].push(ball);
}

for(const list of bins){
  list.sort((a,b)=>a.enter-b.enter);
  list.forEach((b,n)=>{
    const row=Math.floor(n/SZ);
    const columns=row%2?[2,1,3,0,4]:[2,3,1,4,0];
    b.x=slot(b.bin)+(columns[n%SZ]-2+(row%2?.25:-.25))*PITCH;
    b.y=FLOOR-BR-.9-row*LAYER;
    const p=b.pts.at(-1), q=b.pts.at(-2);
    const d=p.t-q.t;
    const v=(p.y-q.y)/d+G*d/2;
    const flight=(Math.sqrt(v*v+2*G*(b.y-ENTRY))-v)/G;
    b.hit=Math.max(b.enter+flight,n?list[n-1].hit+.009:0);
    b.end=b.hit+.075;
  });
}

function round(x,y,w,h,r,fill,stroke){
  ctx.beginPath();ctx.roundRect(x,y,w,h,r);
  if(fill){ctx.fillStyle=fill;ctx.fill()}
  if(stroke){ctx.strokeStyle=stroke;ctx.lineWidth=1;ctx.stroke()}
}
function line(x1,y1,x2,y2,color,width=1){
  ctx.beginPath();ctx.moveTo(x1,y1);ctx.lineTo(x2,y2);
  ctx.strokeStyle=color;ctx.lineWidth=width;ctx.stroke();
}
function dot(x,y,r,color){
  ctx.beginPath();ctx.arc(x,y,r,0,Math.PI*2);ctx.fillStyle=color;ctx.fill();
}
function txt(s,x,y,size,color,weight=500,font=sans,align='left'){
  ctx.font=`${weight} ${size}px ${font}`;ctx.fillStyle=color;
  ctx.textAlign=align;ctx.textBaseline='alphabetic';ctx.fillText(s,x,y);
}
function position(b,t){
  if(t>=b.hit){
    const u=clamp((t-b.hit)/(b.end-b.hit));
    return [b.x,b.y-2.7*4*u*(1-u)];
  }
  const pts=b.pts;
  if(t>=b.enter){
    const a=pts.at(-1), d=b.hit-b.enter, elapsed=t-b.enter;
    return [mix(a.x,b.x,smooth(elapsed/Math.min(d*.73,.13))),
      a.y+((b.y-a.y)/d-G*d/2)*elapsed+G*elapsed*elapsed/2];
  }
  for(let i=1;i<pts.length;i++){
    const a=pts[i-1], z=pts[i];
    if(t<=z.t){
      const dt=t-a.t,d=z.t-a.t;
      return [mix(a.x,z.x,dt/d),a.y+((z.y-a.y)/d-G*d/2)*dt+G*dt*dt/2];
    }
  }
  return [b.x,b.y];
}

const base=document.createElement('canvas');base.width=W;base.height=H;
const colors=['#67d8ba','#8bf0cb','#a5f5d5','#5bbeaa'];
function backdrop(){
  const g=ctx.createLinearGradient(0,0,0,H);
  g.addColorStop(0,'#101b21');g.addColorStop(1,'#0b151a');
  ctx.fillStyle=g;ctx.fillRect(0,0,W,H);
  const halo=ctx.createRadialGradient(X,710,30,X,710,572);
  halo.addColorStop(0,'#1b3b3b');halo.addColorStop(1,'#101c21');
  round(48,317,984,1011,25,halo,'#33494d');
  ctx.save();
  ctx.beginPath();ctx.roundRect(49,318,982,1009,24);ctx.clip();
  for(let x=68;x<1032;x+=19)for(let y=335;y<1328;y+=19)dot(x,y,.8,'rgba(151,205,196,.14)');
  ctx.beginPath();ctx.moveTo(X-24,374);ctx.lineTo(X+24,374);
  ctx.lineTo(985,988);ctx.lineTo(985,1305);ctx.lineTo(95,1305);ctx.lineTo(95,988);ctx.closePath();
  ctx.fillStyle='rgba(103,183,167,.045)';ctx.fill();
  ctx.strokeStyle='rgba(140,192,181,.19)';ctx.lineWidth=1;ctx.stroke();
  ctx.setLineDash([3,8]);line(X,369,X,1019,'#3a605f');ctx.setLineDash([]);
  for(let r=0;r<ROWS;r++){
    const y=FIRST+r*DY;
    txt(pad(r+1),81,y+5,13,'#91a9a8',500,mono);
    line(109,y,119,y,'#4a6768');
    const ext=r*DX/2+16;
    line(X-ext,y,X+ext,y,'rgba(153,200,192,.115)');
  }
  for(let k=0;k<13;k++){
    const x=slot(k);
    round(x-DX/2+2,TOP,DX-4,FLOOR-TOP,0,k%2?'#112529':'#142a2d');
    line(x-DX/2,TOP,x-DX/2,FLOOR,'#3a5658',1);
    line(x-DX/2+1,TOP,x-DX/2+1,FLOOR,'#0d1c20',1);
    line(x-DX/2+3,TOP,x-DX/2+3,TOP+11,'#72938e');
    txt(String(k),x,1312,15,k===6?mint:'#96acab',500,mono,'center');
  }
  line(slot(12)+DX/2,TOP,slot(12)+DX/2,FLOOR,'#3a5658');
  for(const y of [1095.5,1159.5,1223.5]){
    ctx.setLineDash([3,6]);line(118,y,962,y,'rgba(140,187,179,.24)');ctx.setLineDash([]);
  }
  line(112,FLOOR+.5,968,FLOOR+.5,'#56716e',2);
  ctx.restore();

  for(const x of [66,1014])for(const y of [335,1310]){
    dot(x,y,3,'#4b6364');line(x-1.4,y,x+1.4,y,'#142327');
  }
  round(59,49,8,17,2,mint);
  txt('09 — 测试 · 物理仿真',81,66,23,muted,600);
  txt('高尔顿板',55,172,92,ink,800);
  txt('一颗颗随机，一堆就是',60,230,34,ink,500);
  const w=ctx.measureText('一颗颗随机，一堆就是').width;
  txt('正态',60+w,230,34,red,750);

  line(60,260,1020,260,'#385055');
  txt('12 排钉子',60,296,19,muted,600);
  dot(180,289,2.3,'#537374');
  txt('13 个收集槽',198,296,19,muted,600);
  txt('已落下的球数',682,296,19,muted,600);
  txt('颗',1018,296,19,muted,600,sans,'right');

  txt('槽号 = 向右弹开的次数',60,1376,20,muted,500);
  line(795,1369,834,1369,red,3);
  txt('正态近似',850,1376,20,ink,550);
}
function peg(p,t){
  let glow=0;
  for(let i=p.hits.length-1;i>=0;i--){
    const dt=t-p.hits[i];
    if(dt>=0){glow=Math.exp(-dt*37);break}
  }
  if(glow>.025){
    ctx.globalAlpha=glow*.65;
    ctx.beginPath();ctx.arc(p.x,p.y,PR+4+(1-glow)*5,0,Math.PI*2);
    ctx.strokeStyle=mint;ctx.lineWidth=1.3;ctx.stroke();
    ctx.globalAlpha=1;
  }
  dot(p.x,p.y+2,PR+1.2,'#0c2025');
  dot(p.x,p.y,PR,glow>.4?'#cce6db':'#849f9e');
  dot(p.x-1.6,p.y-1.8,2.35,'#d7e8dc');
}
function ballAt(b,x,y,active){
  dot(x,y+1,BR+.15,'#173b3a');
  dot(x,y,BR,colors[b.shade]);
  dot(x-1.45,y-1.55,1.55,active?'#edfff1':'#c9ffe3');
}
function curve(n){
  if(!n)return;
  const alpha=smooth(n/55);
  const h=n*LAYER*DX/(SZ*Math.sqrt(2*Math.PI)*DX*Math.sqrt(3));
  const bell=x=>FLOOR-.75-h*Math.exp(-.5*((x-X)/(DX*Math.sqrt(3)))**2);
  ctx.save();
  ctx.globalAlpha=alpha;
  ctx.beginPath();
  for(let x=117;x<=963;x+=3){
    if(x===117)ctx.moveTo(x,bell(x));else ctx.lineTo(x,bell(x));
  }
  ctx.lineJoin='round';ctx.lineCap='round';
  ctx.strokeStyle='#132023';ctx.lineWidth=6;ctx.stroke();
  ctx.strokeStyle=red;ctx.lineWidth=2.8;ctx.stroke();
  ctx.restore();
}
function render(t){
  ctx.drawImage(base,0,0);
  round(X-17,327,34,44,5,'#0e2025','#5a817c');
  round(X-8,331,16,40,3,'#0b171c');
  line(X-18,370,X+18,370,'#729f95',2);
  for(const row of rows)for(const p of row)peg(p,t);
  let n=0;
  const moving=[];
  for(const list of bins)for(const b of list){
    if(t>=b.hit)n++;
    if(t<b.born)continue;
    if(t>=b.end)ballAt(b,b.x,b.y,false);
    else moving.push(b);
  }
  for(const b of moving){
    const [x,y]=position(b,t);
    if(y<ENTRY && t-b.born>.017){
      const [px,py]=position(b,t-.017);
      line(px,py,x,y,'rgba(125,239,200,.20)',2);
    }
    ballAt(b,x,y,true);
  }
  line(X-17,330,X-17,369,'#719992');
  line(X+17,330,X+17,369,'#719992');
  curve(n);
  txt(pad(n,3),979,297,33,mint,700,mono,'right');
  round(60,1403,960,3,1.5,'#294046');
  if(t>0)round(60,1403,960*t/10,3,1.5,'#78dcbf');
}
window.seek=async (t)=>{render(clamp(Number(t)||0,0,window.DUR));};
(async()=>{
  await document.fonts.ready;
  backdrop();
  base.getContext('2d').drawImage(document.getElementById('screen'),0,0);
  await window.seek(0);
  window.READY=true;
})();
</script>
</body>
</html>
```