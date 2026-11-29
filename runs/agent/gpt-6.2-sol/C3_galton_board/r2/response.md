改动：加强了钉阵的碰撞反馈和收集槽的层叠效果，让球数增长、钟形堆积与红色正态曲线的关系更清楚。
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
<canvas id="screen" width="1080" height="1440" aria-label="高尔顿板：小球穿过十二排钉子，在十三个槽中堆成近似钟形，红线表示正态近似。"></canvas>
<script>
'use strict';
window.DUR=10;
window.READY=false;

const screen=document.getElementById('screen'), c=screen.getContext('2d');
const W=1080,H=1440,X=540,DX=65,Y0=417,DY=44,ROWS=12;
const BR=5.55,PR=6.2,G=6200,FEED=337,ENTRY=987,TOP=1008,FLOOR=1285;
const PITCH=11.75,LAYER=PITCH*Math.sqrt(3)/2,AVG=3.5;
const ink='#f1f5ed', muted='#a0b6b7', red='#ff8075', mint='#8af2cd';
const sans='"Noto Sans CJK SC","Microsoft YaHei","PingFang SC",sans-serif';
const mono='"DejaVu Sans Mono",monospace';
const clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x));
const ease=x=>{x=clamp(x);return x*x*(3-2*x)};
const slot=k=>X+(k-6)*DX;
const pad=(n,w=2)=>String(n).padStart(w,'0');
function random(seed){
  return ()=>{
    seed=(seed+0x6D2B79F5)|0;
    let v=Math.imul(seed^(seed>>>15),seed|1);
    v^=v+Math.imul(v^(v>>>7),v|61);
    return ((v^(v>>>14))>>>0)/4294967296;
  };
}
const direction=random(9041287), detail=random(453293);
const rows=Array.from({length:ROWS},(_,r)=>Array.from({length:r+1},(_,j)=>({
  x:X+(j-r/2)*DX,y:Y0+r*DY,hits:[]
})));
const bins=Array.from({length:13},()=>[]), balls=[];
let emit=-.031, previous=0;
for(let i=0;i<360;i++){
  const dirs=Array.from({length:ROWS},()=>direction()<.5?-1:1);
  emit+=(previous===dirs[0]?.042:.029)+detail()*.006;
  previous=dirs[0];
  if(emit>8.34)break;
  const pts=[{t:emit,x:X+(detail()-.5)*2.5,y:FEED}];
  let t=emit+.103,j=0;
  for(let r=0;r<ROWS;r++){
    const p=rows[r][j], offset=4.55+detail()*1.75;
    pts.push({t,x:p.x+dirs[r]*offset,y:p.y-Math.sqrt((BR+PR)**2-offset**2)});
    p.hits.push(t);
    if(dirs[r]>0)j++;
    if(r<ROWS-1)t+=.124+.012*detail();
  }
  t+=.168+.012*detail();
  pts.push({t,x:slot(j)+(detail()-.5)*5,y:ENTRY});
  const b={pts,born:emit,enter:t,bin:j,shade:Math.floor(detail()*4)};
  bins[j].push(b);balls.push(b);
}
for(const row of rows)for(const p of row)p.hits.sort((a,b)=>a-b);
for(const list of bins){
  list.sort((a,b)=>a.enter-b.enter);
  let layer=0,m=0;
  list.forEach((b,i)=>{
    const order=layer%2?[0,-1,1]:[-.5,.5,-1.5,1.5];
    const side=b.bin%2?-1:1;
    b.x=slot(b.bin)+side*order[m]*PITCH;
    b.y=FLOOR-BR-layer*LAYER;
    if(++m===order.length){m=0;layer++;}
    const q=b.pts.at(-2), p=b.pts.at(-1), dt=p.t-q.t;
    const v=(p.y-q.y)/dt+G*dt/2;
    const d=2*(b.y-ENTRY)/(Math.sqrt(v*v+2*G*(b.y-ENTRY))+v);
    b.hit=Math.max(b.enter+d,i?list[i-1].hit+.004:0);
    b.end=b.hit+.055;
  });
}
function position(b,t){
  if(t>=b.hit){
    const u=clamp((t-b.hit)/(b.end-b.hit));
    return [b.x,b.y-7.2*u*(1-u)];
  }
  if(t>=b.enter){
    const a=b.pts.at(-1),d=b.hit-b.enter,s=t-b.enter;
    return [
      a.x+(b.x-a.x)*ease(s/(d*.72)),
      a.y+((b.y-a.y)/d-G*d/2)*s+G*s*s/2
    ];
  }
  for(let i=1;i<b.pts.length;i++){
    const a=b.pts[i-1],z=b.pts[i];
    if(t<=z.t){
      const dt=z.t-a.t,s=t-a.t;
      return [
        a.x+(z.x-a.x)*s/dt,
        a.y+((z.y-a.y)/dt-G*dt/2)*s+G*s*s/2
      ];
    }
  }
  return [b.x,b.y];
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
  bg.addColorStop(0,'#152329');bg.addColorStop(1,'#0c161b');
  c.fillStyle=bg;c.fillRect(0,0,W,H);

  rect(55,48,8,19,2,mint);
  text('09 — 测试 · 物理仿真',77,66,23,muted,650);
  text('高尔顿板',50,171,94,ink,800);
  const lead='一颗颗随机，一堆就是';
  text(lead,55,227,34,ink,500);
  const wl=c.measureText(lead).width;
  text('正态',55+wl,227,34,red,800);

  line(55,255,1025,255,'#364c51');
  text('12 排钉子',55,290,20,muted,600);
  dot(173,283,2.4,'#658784');
  text('13 个收集槽',190,290,20,muted,600);
  rect(700,266,325,40,8,'#203439','#345054');
  text('已落下的球数',718,292,19,ink,550);
  text('颗',1008,292,17,muted,600,sans,'right');

  const halo=c.createRadialGradient(X,710,30,X,710,620);
  halo.addColorStop(0,'#254043');halo.addColorStop(1,'#111e24');
  rect(49,319,982,1012,23,halo,'#40575a');
  c.save();
  c.beginPath();c.roundRect(50,320,980,1010,22);c.clip();
  for(let x=68;x<1030;x+=20)for(let y=336;y<1330;y+=20)dot(x,y,.78,'rgba(177,215,205,.15)');
  c.beginPath();
  c.moveTo(X-28,365);c.lineTo(X+28,365);
  c.lineTo(972,959);c.lineTo(972,FLOOR+10);
  c.lineTo(108,FLOOR+10);c.lineTo(108,959);c.closePath();
  c.fillStyle='rgba(92,158,150,.065)';c.fill();
  c.lineWidth=1;c.strokeStyle='rgba(164,204,193,.23)';c.stroke();

  c.setLineDash([4,8]);line(X,366,X,977,'#426461');c.setLineDash([]);
  for(let r=0;r<ROWS;r++){
    const y=Y0+r*DY,ext=r*DX/2+15;
    text(pad(r+1),80,y+5,14,'#a5bebd',500,mono);
    line(109,y,119,y,'#587478');
    line(X-ext,y,X+ext,y,'rgba(177,216,203,.13)');
  }
  line(113,977,966,977,'#496669');
  rect(120,965,114,24,4,'#192b30','#456266');
  text('收 集 槽',177,982,14,ink,600,sans,'center');
  for(let k=0;k<13;k++){
    const x=slot(k), left=x-DX/2;
    rect(left+1,TOP,DX-2,FLOOR-TOP,0,k%2?'#13282c':'#192f33');
    rect(x-25,TOP+3,50,FLOOR-TOP-3,0,'rgba(7,20,24,.22)');
    line(left,TOP,left,FLOOR,'#5b7778',1.4);
    line(left+2,TOP+3,left+2,FLOOR,'#101e24',2);
    line(left-2,TOP,left+3,TOP,'#86a4a1',1.5);
    text(String(k),x,1312,16,k===6?mint:muted,500,mono,'center');
  }
  line(slot(12)+DX/2,TOP,slot(12)+DX/2,FLOOR,'#5b7778',1.4);
  for(const count of [20,40,60,80]){
    const y=FLOOR-count*LAYER/AVG;
    text(String(count),102,y+5,13,muted,500,mono,'right');
    c.setLineDash([3,6]);line(117,y,963,y,'rgba(164,206,197,.25)');c.setLineDash([]);
  }
  line(111,FLOOR+.5,969,FLOOR+.5,'#73918e',2);
  c.restore();

  for(const x of [66,1014])for(const y of [337,1313]){
    dot(x,y,3.5,'#587373');line(x-1.5,y+1,x+1.5,y-1,'#1a2b31');
  }
  text('槽号 = 向右弹开的次数',55,1376,20,muted,550);
  line(793,1369,833,1369,red,3);
  text('正态近似',847,1376,20,ink,650);
  rect(55,1404,970,3,1.5,'#2c454a');
}
function peg(p,t){
  let g=0;
  for(let i=p.hits.length-1;i>=0;i--){
    if(p.hits[i]<=t){g=Math.exp(-(t-p.hits[i])*39);break;}
  }
  if(g>.05){
    c.globalAlpha=g*.62;
    c.beginPath();c.arc(p.x,p.y,PR+3+(1-g)*5,0,Math.PI*2);
    c.strokeStyle=mint;c.lineWidth=1.4;c.stroke();
    c.globalAlpha=1;
  }
  dot(p.x,p.y+1.5,PR+1,'#14252b');
  dot(p.x,p.y,PR,g>.48?'#d1e5d9':'#829895');
  dot(p.x-1.6,p.y-1.7,2.25,'#d1ded5');
}
const palette=['#62d9b6','#88efc8','#a9f7d4','#70cdbb'];
function bead(b,x,y,live){
  dot(x,y+.65,BR+.25,'#173938');
  dot(x,y,BR,palette[b.shade]);
  dot(x-1.45,y-1.6,1.52,live?'#effff1':'#d3ffeb');
}
function bell(n){
  if(!n)return;
  const sigma=DX*Math.sqrt(3);
  const scale=n*LAYER*DX/(AVG*sigma*Math.sqrt(2*Math.PI));
  const y=x=>FLOOR-1-scale*Math.exp(-.5*((x-X)/sigma)**2);
  c.save();
  c.globalAlpha=.25+.75*ease(n/56);
  c.beginPath();
  for(let x=118;x<=962;x+=2){
    if(x===118)c.moveTo(x,y(x));else c.lineTo(x,y(x));
  }
  c.lineCap='round';c.lineJoin='round';
  c.strokeStyle='#182326';c.lineWidth=6;c.stroke();
  c.strokeStyle=red;c.lineWidth=3;c.stroke();
  c.restore();
}
function render(t){
  c.drawImage(plate,0,0);
  rect(X-18,325,36,41,5,'#1a3034','#688c85');
  rect(X-8,329,16,39,3,'#0c181d');
  for(const row of rows)for(const p of row)peg(p,t);

  let n=0;
  for(const list of bins)for(const b of list){
    if(t>=b.hit)n++;
    if(t>=b.end)bead(b,b.x,b.y,false);
  }
  for(const b of balls){
    if(t<b.born||t>=b.end)continue;
    const [x,y]=position(b,t);
    if(y<ENTRY&&t-b.born>.014){
      const [px,py]=position(b,t-.014);
      line(px,py,x,y,'rgba(136,247,211,.25)',2.2);
    }
    bead(b,x,y,true);
  }
  line(X-18,332,X-18,366,'#8eb1a6',1.5);
  line(X+18,332,X+18,366,'#8eb1a6',1.5);
  line(X-18,366,X-7,366,'#8eb1a6',1.5);
  line(X+7,366,X+18,366,'#8eb1a6',1.5);
  bell(n);
  text(pad(n,3),972,297,32,mint,700,mono,'right');
  if(t>0)rect(55,1404,970*t/window.DUR,3,1.5,'#79d9bb');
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