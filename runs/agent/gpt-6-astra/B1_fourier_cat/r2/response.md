改动：将起收笔点移到猫背，给椭圆下缘留足空间，并让 128 圆轮廓在第 9 秒前闭合，收笔后淡化圆链以突出双耳和尾巴。

```html
<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=1080,initial-scale=1">
<title>04 — 傅里叶级数</title>
<style>
*{box-sizing:border-box}
html,body{margin:0;width:1080px;height:1440px;overflow:hidden;background:#f5f2e9;color:#192d30}
body{font-family:"Noto Sans CJK SC","Microsoft YaHei",Arial,sans-serif}
header{position:absolute;left:58px;right:58px;top:45px}
.meta{font-size:25px;font-weight:650;letter-spacing:2px}
.tag{position:absolute;right:0;top:4px;font:16px/26px monospace;letter-spacing:2px;color:#536663;border-top:2px solid #536663}
h1{margin:18px 0 9px;font-size:94px;line-height:1.16;letter-spacing:-4px;font-weight:900}
.sub{font-size:34px;font-weight:550;letter-spacing:1px}.sub b{color:#c34839}
canvas{position:absolute;inset:0;pointer-events:none}
svg{position:absolute;width:0;height:0;overflow:hidden}
</style>
</head>
<body>
<header><div class="meta">04 — 测试 · 数学概念</div><span class="tag">MATH / VISUAL NOTES</span>
<h1>傅里叶级数</h1><div class="sub"><b>圆越多</b>，画得越像</div></header>
<svg xmlns="http://www.w3.org/2000/svg"><path id="cat" d="M154 80 Q158 75 164 82 L212 127 Q241 118 265 128 L316 77 Q321 73 321 83 L320 161
Q335 177 335 194 L346 208 L335 211 L344 223 L330 225
C344 251 380 265 411 298 C449 336 480 383 486 429
C531 442 567 413 573 375 C578 347 565 321 553 296
C540 267 542 242 557 225 C569 211 589 210 597 222
C603 231 598 241 590 249 C580 259 584 272 592 290
C610 325 623 359 614 394 C601 452 550 489 485 489
C465 489 451 502 415 505 Q379 509 329 505
C302 506 278 510 270 502 C263 492 275 480 293 477
C280 468 268 452 263 434 L254 484 Q253 503 240 505
L192 505 C179 504 180 490 192 483 L207 476
C200 443 197 413 199 383 C180 358 168 330 169 296
Q152 305 152 302  L158 273 Q140 266 128 248
L113 244 L122 235 L108 229 L123 221
Q115 197 127 173 L149 150 Z"/></svg>
<canvas width="1080" height="1440"></canvas>
<script>
const g=document.querySelector('canvas').getContext('2d'),TAU=2*Math.PI,
mono='ui-monospace,"DejaVu Sans Mono",monospace',sans='"Noto Sans CJK SC","Microsoft YaHei",sans-serif';
const mint='#a0f0cf',coral='#ff986f',ink='#192d30',paper='#f5f2e9';
const path=document.querySelector('#cat'),L=path.getTotalLength(),M=2048;
const pts=Array.from({length:M},(_,i)=>path.getPointAtLength(L*((i/M+.215)%1)));
const mean=pts.reduce((o,p)=>[o[0]+p.x/M,o[1]+p.y/M],[0,0]);
let modes=[];
for(let k=-105;k<=105;k++){if(!k)continue;let a=0,b=0;
 for(let i=0;i<M;i++){let t=-TAU*k*i/M,x=pts[i].x-mean[0],y=pts[i].y-mean[1],c=Math.cos(t),s=Math.sin(t);
 a+=x*c-y*s;b+=x*s+y*c}a/=M;b/=M;modes.push({k,a,b,r:Math.hypot(a,b)})}
modes.sort((a,b)=>(Math.abs(b.k)==1)-(Math.abs(a.k)==1)||b.r-a.r);
const counts=[2,16,128],D=1536;
function chain(n,u){let x=0,y=0,A=[[x,y]];for(let i=0;i<n;i++){let m=modes[i],t=TAU*m.k*u,c=Math.cos(t),s=Math.sin(t);
 x+=m.a*c-m.b*s;y+=m.b*c+m.a*s;A.push([x,y])}return A}
const traces=counts.map(n=>Array.from({length:D+1},(_,i)=>chain(n,i/D)[n]));
// Fit the moving circles as well as the three completed curves.
let x0=Infinity,x1=-Infinity,y0=Infinity,y1=-Infinity;
for(let j=0;j<512;j++){let A=chain(128,j/512);for(let i=0;i<128;i++){let [x,y]=A[i],r=modes[i].r;
 x0=Math.min(x0,x-r);x1=Math.max(x1,x+r);y0=Math.min(y0,y-r);y1=Math.max(y1,y+r)}}
const scale=Math.min(914/(x1-x0),610/(y1-y0)),ox=540-scale*(x0+x1)/2,oy=690-scale*(y0+y1)/2;
function text(s,x,y,size,color,font=mono,weight=500,align='left'){g.font=`${weight} ${size}px ${font}`;g.fillStyle=color;g.textAlign=align;g.fillText(s,x,y)}
function rect(x,y,w,h,c){g.fillStyle=c;g.fillRect(x,y,w,h)}
function line(x,y,X,Y,c,w=1){g.beginPath();g.moveTo(x,y);g.lineTo(X,Y);g.strokeStyle=c;g.lineWidth=w;g.stroke()}
function circ(x,y,r,c,w=0){g.beginPath();g.arc(x,y,r,0,TAU);if(w){g.lineWidth=w;g.strokeStyle=c;g.stroke()}else{g.fillStyle=c;g.fill()}}
window.DUR=10;
window.seek=async t=>{
 t=Math.max(0,Math.min(10,t));let j=t<2.68?0:t<5.98?1:2,start=[0,2.68,5.98][j],dur=[2.36,2.94,2.94][j],u=Math.min(1,(t-start)/dur),n=counts[j];
 let fade=Math.min(1,Math.max(0,(t-start-dur)/.32));
 g.clearRect(0,0,1080,1440);g.lineJoin='round';g.lineCap='round';
 rect(56,296,968,793,'#142b30');
 text('复平面  /  轮廓重构',83,344,23,'#d9e5df',sans,650);
 text(`PASS  0${j+1} / 03`,993,343,19,mint,mono,500,'right');
 g.save();g.beginPath();g.rect(57,368,966,642);g.clip();
 for(let x=ox%54;x<1025;x+=54)line(x,368,x,1010,'#233e42');
 for(let y=oy%54;y<1010;y+=54)line(56,y,1024,y,'#233e42');
 line(56,oy,1024,oy,'#365356');line(ox,368,ox,1010,'#365356');
 const tr=traces[j],A=chain(n,u===1?0:u).map(([x,y])=>[ox+x*scale,oy+y*scale]),end=A[n];
 g.beginPath();g.moveTo(ox+tr[0][0]*scale,oy+tr[0][1]*scale);
 for(let i=1;i<=Math.floor(u*D);i++)g.lineTo(ox+tr[i][0]*scale,oy+tr[i][1]*scale);g.lineTo(...end);
 if(u===1){g.closePath();g.fillStyle=`rgba(149,238,201,${.065*fade})`;g.fill()}
 g.strokeStyle=mint;g.lineWidth=5;g.stroke();
 g.globalAlpha=1-(j===2?.72:.26)*fade;
 for(let i=0;i<n;i++){let [x,y]=A[i];circ(x,y,modes[i].r*scale,i<2?'rgba(255,173,130,.72)':'rgba(255,173,130,.46)',i<2?2:1.4)}
 for(let i=0;i<n;i++){line(...A[i],...A[i+1],coral,i<3?2.7:1.6);if(modes[i].r>3)circ(...A[i],i===0?5:2.8,'#ffddac')}
 g.globalAlpha=1;circ(...end,12,'rgba(255,243,204,.18)');circ(...end,5,'#fff4cd');g.restore();
 line(82,1012,998,1012,'#486064');circ(94,1051,10,coral,1.8);line(94,1051,102,1045,coral,2);
 text('旋转圆链',117,1059,22,'#ecd8ca',sans);line(257,1051,291,1051,mint,4);text('笔尖轨迹',305,1059,22,'#cde9de',sans);
 text(u===1?'轮廓闭合   /   100 %':`周期  ${String(Math.floor(u*100)).padStart(3,'0')} %`,996,1058,20,u===1?mint:'#b0c6c4',sans,500,'right');
 text('圆的数量',57,1154,30,ink,sans,700);text('HARMONIC COUNT',996,1151,17,'#62716b',mono,500,'right');
 counts.forEach((v,i)=>{const x=56+i*329,active=i===j;rect(x,1177,310,143,active?ink:'#e6e6dc');
 text('0'+(i+1)+' /',x+17,1208,16,active?mint:'#667670');text(String(v),x+20,1289,65,active?paper:ink,mono,650);
 g.beginPath();traces[i].forEach(([a,b],k)=>{if(k%4)return;let X=x+240+(a+mean[0]-365)*.197,Y=1248+(b+mean[1]-293)*.197;k?g.lineTo(X,Y):g.moveTo(X,Y)});g.closePath();g.strokeStyle=active?mint:'#637872';g.lineWidth=2;g.stroke();
 if(active)rect(x,1314,310*u,6,'#d76248')});
 line(56,1360,1024,1360,'#aeb8ae');text('数学图解   /   周期与形状',57,1398,20,'#5e716b',sans);
 text('FIG. 04     •     FOURIER SERIES',1023,1396,16,'#65756f',mono,500,'right');
};
(async()=>{await document.fonts.ready;await window.seek(0);window.READY=true})();
</script>
</body></html>
```