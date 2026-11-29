```html
<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=1080,initial-scale=1">
<title>24 — 像素巫师</title>
<style>
*{box-sizing:border-box}html,body{width:1080px;height:1440px;margin:0;overflow:hidden;background:#121624}canvas#frame{display:block;width:1080px;height:1440px;image-rendering:pixelated}
</style>
</head>
<body><canvas id="frame" width="270" height="360"></canvas>
<script>
const c=document.querySelector('#frame'),g=c.getContext('2d'),pi=Math.PI;
g.imageSmoothingEnabled=false;
const I=Math.round;
function box(x,y,w,h,col){g.fillStyle=col;g.fillRect(I(x),I(y),I(w),I(h))}
function line(x,y,X,Y,k,col){let n=Math.max(1,Math.ceil(Math.max(Math.abs(X-x),Math.abs(Y-y))));for(let i=0;i<=n;i++)box(x+(X-x)*i/n,y+(Y-y)*i/n,k,k,col)}
function disk(x,y,r,col){r=I(r);for(let j=-r;j<=r;j++){let w=Math.floor(Math.sqrt(r*r-j*j));box(x-w,y+j,w*2+1,1,col)}}
function poly(p,col){for(let y=Math.min(...p.map(v=>v[1]))|0;y<=Math.max(...p.map(v=>v[1]));y++){let a=[];for(let i=0;i<p.length;i++){let A=p[i],B=p[(i+1)%p.length];if((A[1]<=y+.5&&B[1]>y+.5)||(B[1]<=y+.5&&A[1]>y+.5))a.push(A[0]+(y+.5-A[1])*(B[0]-A[0])/(B[1]-A[1]))}a.sort((a,b)=>a-b);for(let i=0;i<a.length;i+=2)box(Math.ceil(a[i]),y,Math.ceil(a[i+1])-Math.ceil(a[i]),1,col)}}
let labels=new Map;
function text(s,x,y,size,col,bold=false){let key=[s,size,col,bold].join();if(!labels.has(key)){let b=document.createElement('canvas');b.width=270;b.height=size+6;let h=b.getContext('2d');h.font=`${bold?'bold ':''}${size}px "Noto Sans CJK SC","Microsoft YaHei",sans-serif`;h.textBaseline="top";h.fillStyle=col;h.fillText(s,0,0);let d=h.getImageData(0,0,b.width,b.height);for(let i=3;i<d.data.length;i+=4)d.data[i]=d.data[i]>=92?255:0;h.putImageData(d,0,0);labels.set(key,b)}g.drawImage(labels.get(key),x,y)}
const sky='#212640',ink='#151928',cream='#f6e8c8',mint='#83cbb5',gold='#ffba65',red='#ff796c';
function hash(i){let v=Math.sin(i*127.1+7.3)*43758.5453;return v-Math.floor(v)}
function pine(x,y,h,col){box(x-1,y-h*.8,3,h*.8,col);for(let i=0;i<4;i++){let top=y-h+i*h*.15,w=h*(.09+i*.033);poly([[x,top],[x+w,top+h*.44],[x-w,top+h*.44]],col)}}
function scene(t){
box(0,0,270,360,ink);
box(12,10,2,7,red);text('24 — 测试 · 排版与角色',18,8,8,'#b3bbbd',true);
text('像素巫师',10,20,25,cream,true);text('蓄力、',12,54,11,'#b8c3c5',true);text('施法',45,54,11,red,true);text('、回收',67,54,11,'#b8c3c5',true);
// Sigil stamp
box(230,18,28,29,'#3f4756');box(232,20,24,25,ink);
line(242,25,237,39,2,mint);line(242,25,249,39,2,mint);line(239,34,246,34,1,mint);box(251,22,2,2,gold);
box(0,76,270,211,sky);box(0,76,270,1,'#626879');
for(let i=0;i<76;i++){let x=hash(i)*270,y=81+hash(i+90)*96;box(x,y,i%13===0?2:1,1,i%3===0?'#bfc5be':'#687287')}
disk(201,117,17,'#3a4157');disk(201,117,13,'#ffeecc');box(192,115,5,2,'#d9cab9');box(203,108,3,2,'#dfd6c5');
poly([[0,178],[27,158],[41,164],[65,139],[77,148],[92,130],[116,159],[146,146],[170,167],[197,146],[216,159],[244,130],[270,153],[270,230],[0,230]],'#38445b');
for(let i=0;i<51;i++)pine(i*6-8,207+hash(i)*9,23+hash(i+101)*29,'#2d4553');
box(0,206,270,45,'#34535a');
for(let i=0;i<64;i++)box(hash(i+4)*270,210+hash(i+52)*25,3+hash(i)*17,1,'#47646a');
for(let i=0;i<28;i++){let x=i*11-12,h=12+hash(i+56)*18+Math.max(0,43-x, x-223)*.85;pine(x,245,h,'#203b41')}
poly([[0,236],[28,241],[59,239],[92,244],[127,242],[160,246],[200,239],[234,241],[270,231],[270,268],[0,268]],'#294448');
box(0,258,270,29,'#443b40');box(0,256,270,3,'#829b73');box(0,259,270,3,'#4f6e60');
for(let i=0;i<115;i++){let x=hash(i+300)*270;box(x,263+hash(i+180)*23,2+hash(i+3)*6,1+i%2,i%2?'#59494a':'#35343d');if(i%3===0){line(x,256,x-2,253-hash(i)*3,1,'#719277');box(x+2,254,1,2,'#99ae7f')}}
text('FIELD  /  024',10,83,7,'#b4c9c1',true);
let hit=t-4.85,shake=hit>=0&&hit<.65?I(4*Math.exp(-hit*5)*Math.sin(hit*33)):0;
let X=211+shake;
box(196,256,35,2,'#243538');
poly([[X-8,253],[X-8,218],[X-6,215],[X+7,215],[X+10,218],[X+9,251],[X+14,256],[X-13,256]],'#3c2d34');
box(X-6,218,14,35,'#986647');box(X-5,219,3,32,'#bb8756');box(X+5,220,2,33,'#6e493e');box(X,226,1,14,'#74503f');box(X-6,216,13,3,'#dfb676');box(X-3,216,8,1,'#876047');
for(let y of [223,245]){box(X-8,y,18,4,'#504045');box(X-7,y,16,1,'#c49a71')}
box(X-3,232,6,6,'#d6ae78');box(X-2,233,4,4,'#a45b49');
let ease=v=>(v=Math.max(0,Math.min(1,v)),v*v*(3-2*v));
let raise=ease((t-.55)/1.05)*(1-ease((t-5.15)/1.35)), thrust=ease((t-3.83)/.22)*(1-ease((t-4.85)/.7));
let bob=I(Math.sin(t*3.4)*(1-raise)),x=62+I(thrust*3),y=254+bob;
let sprite=[
"          bb          ","         bvvb         ","        bvllvb        ","       bvvvbb         ","      bvvvvvb         ","     bvvllvvvb        ","    bvvvvvvvllb       ","   bgggggggggggb      "," bbbbbbbbbbbbbbbbb    ","bvvvvvvvvvvvvvvvvvb   ","   bdddssssssb        ","    bddsffefsb        ","    bddwwssfffb       ","    bwwwiwwwbb        ","    bvwwwwwwb         ","   bvvlwwiwwvb        ","  bvvvvlwwwvvvb       ","  bvvvvlvwvgsvb       "," bvvlvvlvvvgssb       "," bvvvggggmggvvb       "," bvvvllvvvvlvvb       ","bvvvllvvvvlvvvbb      ","bvvllvvvvvlvvvvvb     ","bgggggggggggggggb     ","  bbbbbb bbbbb        ","  bddddb bddddbb      "," bbbbbbb bbbbbbbb     "];
let pal={b:'#232134',v:'#675289',l:'#9675ad',g:'#d19b60',m:'#96d8bf',s:'#ca8968',f:'#f2c292',d:'#64434b',e:'#252331',w:'#bec1c4',i:'#ebdcc7'};
box(39,255,46,3,'#263637');sprite.forEach((s,j)=>[...s].forEach((a,i)=>{if(pal[a])box(x-21+i*2,y-52+j*2,2,2,pal[a])}));
let hx=x+14+5*raise+5*thrust,hy=y-20-13*raise+4*thrust,ang=.31-.60*raise+1.45*thrust,dx=Math.sin(ang),dy=-Math.cos(ang),ox=I(hx+dx*27),oy=I(hy+dy*27);
line(hx-dx*20,hy-dy*20,ox,oy,3,'#45313b');line(hx-dx*19,hy-dy*19,ox,oy,1,'#ce935c');
line(x+10,y-24,hx,hy,5,'#4a3d61');line(x+11,y-26,hx,hy-1,4,'#9776aa');box(hx,hy,4,4,'#f0be8c');
disk(ox+1,oy,4,'#b78056');disk(ox+1,oy-1,2,'#aef2d2');
let charge=ease((t-.9)/3),flight=ease((t-3.98)/.87);
function orb(a,b,r){disk(a,b,r+2,'#477b76');disk(a,b,r,'#78cfb1');disk(a,b,r*.72,'#c9ffd7');disk(a-1,b-1,r*.4,'#fffae2')}
if(t>=.9&&t<3.98){orb(ox+1,oy-2,2+charge*8);for(let i=0;i<21;i++){let f=(t*(.68+hash(i)*.34)+hash(i+3))%1,rad=(1-f)*39+6,th=i*2.4+t*.48;if(f<charge+.13)box(ox+Math.cos(th)*rad,oy+Math.sin(th)*rad,1+(i%3===0),2,i%2?mint:cream)}}
if(t>=3.98&&t<4.85){let a=ox+(209-ox)*flight,b=oy+(234-oy)*flight-16*Math.sin(flight*pi);for(let i=1;i<16;i++)box(a-i*2,b+Math.sin(i*3+t*13)*5,4,2,i%2?mint:'#53847e');orb(a,b,8-flight*2)}
if(hit>=0&&hit<1.05){for(let i=0;i<38;i++){let a=i*2.4,v=19+hash(i+211)*55,f=hit*v;let xx=X-3+Math.cos(a)*f,yy=234+Math.sin(a)*f+32*hit*hit;if(hit<.55+hash(i+8)*.5)line(xx,yy,xx-3*Math.cos(a),yy-3*Math.sin(a),hit<.52?2:1,[gold,cream,red,mint][i%4])}if(hit<.18)disk(X-3,234,10*(1-hit/.18),'#fff1bd')}
box(0,287,270,1,'#71716b');
text('SPELL  SEQUENCE',10,296,8,cream,true);text('01  /  01',226,297,7,'#93a5a6',true);
let phase=t<3.98?0:t<5.16?1:2;
for(let i=0;i<3;i++){let a=10+i*84,active=i===phase,col=active?mint:'#697786';box(a,311,79,27,active?'#293e43':'#222835');box(a,311,79,1,col);text('0'+(i+1),a+5,320,8,col,true);text(['蓄力','施法','回收'][i],a+23,317,12,active?cream:'#a5adaf',true);if(active)box(a+69,322,3,3,gold)}
for(let i=0;i<62;i++)box(11+i*4,347,3,i%5===0?5:3,i/62<t/8?mint:'#3a4452');
}
window.DUR=8;
window.seek=async t=>scene(Math.max(0,Math.min(8,Number(t))));
document.fonts.ready.then(async()=>{await window.seek(0);window.READY=true});
</script></body></html>
```