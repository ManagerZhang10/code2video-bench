```html
<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=1080,height=1440,initial-scale=1">
<title>24 — 像素巫师</title>
<style>
html,body{margin:0;width:1080px;height:1440px;overflow:hidden;background:#eee3ce}
canvas{display:block;width:1080px;height:1440px;image-rendering:pixelated}
</style>
</head>
<body>
<canvas id="screen" width="270" height="360" role="img" aria-label="24 — 测试 · 排版与角色。像素巫师：蓄力、施法、回收。"></canvas>
<script>
'use strict';
window.DUR=8;
window.READY=false;
const canvas=document.getElementById('screen'), c=canvas.getContext('2d',{alpha:false});
c.imageSmoothingEnabled=false;
const paper='#eee3ce', ink='#282136', muted='#756775', red='#b93b38', rule='#c9b9a8';
function rect(x,y,w,h,col){
  if(w<=0||h<=0)return;
  c.fillStyle=col;c.fillRect(Math.round(x),Math.round(y),Math.round(w),Math.round(h));
}
function line(x,y,a,b,col,s=1){
  x=Math.round(x);y=Math.round(y);a=Math.round(a);b=Math.round(b);
  const dx=Math.abs(a-x),dy=-Math.abs(b-y),sx=x<a?1:-1,sy=y<b?1:-1;let e=dx+dy;
  for(;;){rect(x-Math.floor((s-1)/2),y-Math.floor((s-1)/2),s,s,col);if(x===a&&y===b)break;const q=2*e;if(q>=dy){e+=dy;x+=sx}if(q<=dx){e+=dx;y+=sy}}
}
function poly(p,col){
  const ys=p.map(v=>v[1]);
  for(let y=Math.floor(Math.min(...ys));y<Math.ceil(Math.max(...ys));y++){
    const z=y+.5,hits=[];
    for(let i=0,j=p.length-1;i<p.length;j=i++){
      const [a,b]=p[j],[d,e]=p[i];
      if((b>z)!==(e>z))hits.push(a+(d-a)*(z-b)/(e-b));
    }
    hits.sort((a,b)=>a-b);
    for(let i=0;i<hits.length;i+=2){const x=Math.ceil(hits[i]-.5);rect(x,y,Math.ceil(hits[i+1]-.5)-x,1,col)}
  }
}
function disk(x,y,r,col,inner=0){
  x=Math.round(x);y=Math.round(y);r=Math.round(r);
  for(let j=-r;j<=r;j++)for(let i=-r;i<=r;i++){
    const d=i*i+j*j;if(d<=r*r&&(!inner||d>=inner*inner))rect(x+i,y+j,1,1,col);
  }
}
function cross(x,y,r,col){rect(x-r,y,2*r+1,1,col);rect(x,y-r,1,2*r+1,col)}
function diamond(x,y,r,col){poly([[x,y-r],[x+r+1,y],[x,y+r+1],[x-r,y]],col)}
function clamp(x){return Math.max(0,Math.min(1,x))}
function ease(x){x=clamp(x);return x*x*(3-2*x)}
function lerp(a,b,u){return a+(b-a)*u}
function hash(i){const v=Math.imul(i+329,0x45d9f3b);return ((v^(v>>>16))>>>0)/4294967296}

const hz={
'像':'4,0 2,5 0,7/2,5 2,15/9,0 6,3 5,4/8,2 13,2 11,5/6,5 14,5 14,8 6,8 6,5/10,5 10,8 5,11/9,9 11,11 11,14 10,15 8,15/10,10 5,13/11,12 6,15/14,9 11,11 15,14',
'素':'3,2 13,2/4,4 12,4/1,6 15,6/8,0 8,6/8,7 5,9 9,9/11,8 6,11 13,11/12,9 14,12/8,11 8,15 6,15/4,12 1,14/11,12 15,14',
'巫':'2,2 14,2/8,2 8,14/5,5 4,8 2,11/4,8 6,10/12,5 11,8 9,11/11,8 14,11/0,14 15,14',
'师':'2,3 2,11/5,1 5,9 4,13 2,15/7,2 15,2/8,6 14,6 14,12 13,13/8,6 8,13/11,2 11,15',
'测':'0,2 2,4/0,6 2,8/0,14 2,10/4,2 9,2 9,10/4,2 4,10/6,4 6,11 4,14/7,11 9,14/11,3 11,11/14,1 14,14 12,14',
'试':'1,1 3,3/0,6 3,6 3,13 5,11/5,5 15,5/6,8 10,8/8,8 8,12/5,13 11,11/11,1 12,9 14,14 15,12/13,1 15,3',
'排':'0,5 5,5/3,1 3,14 1,14/0,10 5,8/8,1 8,15/12,1 12,15/5,4 8,4/5,7 8,7/5,10 8,10/12,4 15,4/12,7 15,7/12,10 15,10',
'版':'1,2 1,10 0,14/4,1 4,6/1,6 6,6/1,9 4,9 4,15/14,1 8,3 8,10 6,15/8,6 14,6 13,10 8,15/9,7 11,12 15,15',
'与':'4,1 3,8 12,8 11,14 8,14/4,4 13,4/0,11 10,11',
'角':'6,1 2,5/5,3 12,3 10,6/4,6 13,6 13,14 11,14/4,6 4,11 2,15/4,9 13,9/4,12 13,12/8,6 8,12',
'色':'6,1 2,5/5,3 12,3 10,6/3,6 13,6 13,10 3,10/8,6 8,10/3,6 3,13 5,14 14,14 15,12',
'蓄':'1,3 14,3/5,1 5,4/10,1 10,4/2,6 14,6/8,4 8,6 5,8 8,8/11,7 6,10 12,10/11,8 13,10/4,11 12,11 12,15 4,15 4,11/4,13 12,13/8,11 8,15',
'力':'1,5 13,5 12,13 11,14 8,14/7,1 7,6 5,11 1,15',
'、':'4,8 8,12',
'施':'2,1 4,3/0,5 6,5/3,5 3,10 0,15/3,8 6,8 5,14 4,14/10,1 7,5/9,4 15,4/8,6 8,13 9,14 15,14 15,12/7,9 14,7 14,11/11,6 11,12',
'法':'0,2 3,4/0,6 3,8/0,14 3,10/6,4 14,4/10,1 10,8/5,8 15,8/9,8 6,13 13,12/12,10 15,14',
'回':'1,2 14,2 14,14 1,14 1,2/5,6 10,6 10,10 5,10 5,6',
'收':'1,3 1,11 5,10/5,1 5,15/10,1 9,5 7,8/9,5 15,5/13,5 12,10 10,13 7,15/9,7 11,12 15,15'
};
function han(s,x,y,size,col,step=size+2){
  const scale=(size-1)/15, w=size>=30?4:size>=12?1:1;
  [...s].forEach((ch,i)=>{
    if(!hz[ch])return;
    for(const path of hz[ch].split('/')){
      const p=path.split(' ').map(p=>p.split(',').map(Number));
      for(let j=1;j<p.length;j++)line(x+i*step+p[j-1][0]*scale,y+p[j-1][1]*scale,x+i*step+p[j][0]*scale,y+p[j][1]*scale,col,w);
    }
  });
}
const font={
A:[14,17,17,31,17,17,17],B:[30,17,17,30,17,17,30],C:[14,17,16,16,16,17,14],D:[30,17,17,17,17,17,30],E:[31,16,16,30,16,16,31],F:[31,16,16,30,16,16,16],G:[14,17,16,23,17,17,15],H:[17,17,17,31,17,17,17],I:[14,4,4,4,4,4,14],J:[7,2,2,2,18,18,12],K:[17,18,20,24,20,18,17],L:[16,16,16,16,16,16,31],M:[17,27,21,21,17,17,17],N:[17,25,21,19,17,17,17],O:[14,17,17,17,17,17,14],P:[30,17,17,30,16,16,16],Q:[14,17,17,17,21,18,13],R:[30,17,17,30,20,18,17],S:[15,16,16,14,1,1,30],T:[31,4,4,4,4,4,4],U:[17,17,17,17,17,17,14],V:[17,17,17,17,17,10,4],W:[17,17,17,21,21,21,10],X:[17,17,10,4,10,17,17],Y:[17,17,10,4,4,4,4],Z:[31,1,2,4,8,16,31],
0:[14,17,19,21,25,17,14],1:[4,12,4,4,4,4,14],2:[14,17,1,2,4,8,31],3:[30,1,1,14,1,1,30],4:[2,6,10,18,31,2,2],5:[31,16,16,30,1,1,30],6:[14,16,16,30,17,17,14],7:[31,1,2,4,8,8,8],8:[14,17,17,14,17,17,14],9:[14,17,17,15,1,1,14],'.':[0,0,0,0,0,0,4],'/':[1,1,2,4,8,16,16],'-':[0,0,0,31,0,0,0]
};
function text(s,x,y,col){
  [...s].forEach((ch,i)=>{const a=font[ch];if(a)for(let j=0;j<7;j++)for(let k=0;k<5;k++)if(a[j]&(16>>k))rect(x+6*i+k,y+j,1,1,col)});
}
function outline(x,y,w,h,col){rect(x,y,w,1,col);rect(x,y+h-1,w,1,col);rect(x,y,1,h,col);rect(x+w-1,y,1,h,col)}

function tree(x,y,h,w,col){
  rect(x-1,y-h+3,2,h,col);
  for(let j=0;j<4;j++){
    const a=y-h+j*h*.17,b=a+h*.39,r=w*(.45+.16*j);
    poly([[x,a],[x+r,b],[x+2,b-2],[x,b+1],[x-2,b-2],[x-r,b]],col);
  }
}
function grass(x,y,s,col){
  line(x,y,x-2*s,y-2*s,col);line(x,y,x,y-3*s,col);line(x,y,x+2*s,y-s,col);
}
const scene=document.createElement('canvas');scene.width=242;scene.height=174;
function paintLandscape(){
  const bands=['#211a33','#291f3d','#322646','#3b2b4c','#463250','#533954','#624256','#694858'];
  const top=[0,21,42,58,75,91,104,118,174];
  bands.forEach((p,i)=>{
    rect(0,top[i],242,top[i+1]-top[i],p);
    if(i)for(let y=0;y<4;y++)for(let x=0;x<242;x++)if((x+2*y)%(y+2)===0&&hash(x+77*y+140*i)<.75)rect(x,top[i]-4+y,1,1,p);
  });
  for(let i=0;i<64;i++){
    let x=4+hash(i*3+12)*234,y=7+hash(i*3+34)*96;
    if((x-169)**2+(y-44)**2>460)rect(x,y,1,1,['#5e4765','#78576e','#ac8188'][i%3]);
  }
  cross(47,40,2,'#ac8188');cross(121,27,2,'#c69b93');cross(212,44,2,'#a47785');cross(86,68,1,'#a47785');
  disk(169,45,22,'#4f3852',21);disk(169,45,17,'#ddb09a');
  for(let j=-16;j<=16;j++)for(let i=-16;i<=16;i++){
    if(i*i+j*j>256)continue;
    if((j>6&&((i+j*3)%4===0||j>13))||(i<-6&&j>-3&&hash(i+23*j)<.28))rect(169+i,45+j,1,1,'#bc8790');
    if(j<-6&&i>0&&hash(i+27*j)<.20)rect(169+i,45+j,1,1,'#efc7a5');
  }
  for(const [x,y,w] of [[151,49,16],[160,51,24],[174,53,15],[140,57,20],[179,48,17],[28,69,28],[35,71,17],[202,75,34]]){
    rect(x,y,w,1,'#735367');
  }
  poly([[0,111],[27,91],[42,97],[67,83],[95,103],[114,97],[139,112],[164,87],[182,81],[201,94],[221,86],[242,105],[242,150],[0,150]],'#49354e');
  poly([[0,114],[20,103],[38,109],[54,101],[85,120],[107,108],[116,113],[149,108],[168,113],[195,102],[208,105],[230,97],[242,103],[242,151],[0,151]],'#3a2a46');
  for(let i=0;i<35;i++){
    const x=i*7+hash(i+424)*8;
    const h=11+hash(i*9+73)*22+((x<46||x>214)?12:0);
    tree(x,140+hash(i+63)*5,h,4+hash(i*8+13)*6,i%3===0?'#3b2a44':'#33253e');
  }
  poly([[0,132],[16,129],[31,132],[49,133],[61,137],[91,136],[106,139],[132,138],[145,135],[169,137],[189,133],[218,135],[232,131],[242,131],[242,174],[0,174]],'#2b2038');
  for(const [x,y,h,w] of [[8,138,54,15],[25,138,37,10],[40,140,27,8],[233,138,56,16],[220,139,40,11],[205,141,30,8]])tree(x,y,h,w,'#281e34');
  poly([[0,143],[14,143],[14,141],[27,141],[27,142],[47,142],[47,144],[83,144],[83,143],[110,143],[110,142],[137,142],[137,144],[170,144],[170,143],[193,143],[193,141],[217,141],[217,142],[242,142],[242,174],[0,174]],'#21192e');
  for(let i=0;i<195;i++){
    const x=hash(13*i+9)*242,y=146+hash(13*i+77)*27;
    rect(x,y,i%5===0?4:1,1,['#30233a','#392840','#463045','#261d32'][i%4]);
  }
  for(const [x,y,w] of [[3,144,10],[26,145,13],[45,146,8],[87,145,11],[107,144,22],[145,146,12],[164,145,10],[205,144,10],[228,144,11]])rect(x,y,w,1,'#694650');
  for(const [x,y,s] of [[7,151,1],[19,143,1],[38,145,1],[114,145,1],[137,155,1],[151,143,1],[208,144,1],[226,152,2],[235,144,1],[15,163,2],[42,162,1],[194,164,1]])grass(x,y,s,'#634552');
  for(const [x,y] of [[20,153],[24,155],[217,156]]){
    rect(x,y+1,1,3,'#9e7374');rect(x-1,y,3,2,'#a45759');rect(x,y,1,1,'#df936f');
  }
}
function makeScene(){
  c.save();paintLandscape();c.restore();
  scene.getContext('2d').drawImage(canvas,0,0,242,174,0,0,242,174);
}

function wizard(t,g,pose,sx,sy){
  const foot=146, bob=Math.floor((Math.sin(t*4.3+.4)+1)*1.1);
  const by=foot-31-bob-Math.round(g*2)+Math.round(pose*3);
  const lean=Math.round(pose*5-g*2);
  rect(42,147,32,2,'#181324');rect(47,149,23,1,'#181324');
  const boot='#21172b', outer='#1b1529', dark='#383254', mid='#52507c', light='#7773a1', edge='#a09abb';
  rect(49,foot-6,7,6,boot);rect(47,foot-2,11,3,boot);
  rect(62+lean,foot-7,7,7,boot);rect(62+lean,foot-2,10,3,boot);
  rect(49,foot-2,7,1,'#7b667e');rect(64+lean,foot-2,6,1,'#8d758b');
  const x=57+lean, y=by;
  const P=(p,col)=>poly(p.map(([a,b])=>[x+a,y+b]),col);
  const R=(a,b,w,h,col)=>rect(x+a,y+b,w,h,col);
  const wave=Math.round(Math.sin(t*7)*2+pose*4);
  P([[-5,0],[-12+wave,-1],[-19+wave,3],[-24+wave,1],[-21+wave,7],[-15+wave,8],[-7,5]],outer);
  P([[-6,1],[-13+wave,1],[-19+wave,4],[-22+wave,3],[-19+wave,6],[-15+wave,6],[-5,3]],'#ae5057');
  R(-16+wave,4,4,1,'#e38269');
  P([[-7,0],[6,1],[9,11],[10,25],[6,29],[-11,29],[-14,26],[-11,16],[-10,6]],outer);
  P([[-7,2],[4,2],[6,7],[7,18],[9,25],[5,27],[-11,27],[-10,22],[-8,12],[-9,7]],dark);
  P([[-6,3],[1,3],[0,12],[-3,19],[-4,25],[-10,26],[-8,18],[-8,10]],mid);
  P([[4,8],[5,12],[6,21],[7,25],[2,26],[2,22],[4,17]],'#666189');
  R(-9,25,5,1,light);R(-3,26,7,1,'#656184');R(-8,16,2,7,'#6d6793');
  R(-7,10,12,2,'#272039');R(-1,10,4,3,'#bc876e');R(0,11,2,1,'#50354c');
  P([[-6,-18],[7,-17],[10,-13],[10,-10],[13,-9],[13,-6],[10,-5],[10,-2],[4,2],[-4,1],[-8,-5],[-9,-13]],outer);
  P([[-5,-16],[6,-15],[9,-12],[9,-9],[12,-8],[12,-7],[8,-6],[8,-3],[3,0],[-4,-1],[-6,-6]],'#d68e78');
  R(0,-12,7,5,'#f2bc91');R(5,-12,2,3,'#2a2034');R(6,-12,1,1,'#f9e0ad');R(7,-5,2,1,'#6c3b50');
  P([[-5,-13],[-1,-10],[-1,-5],[2,-4],[5,-2],[9,-4],[8,0],[4,3],[-2,4],[-5,1],[-9,-1],[-8,-7]],'#b4a1ac');
  P([[-7,-7],[-5,-6],[-4,-2],[0,1],[4,1],[2,3],[-2,3],[-4,0],[-7,-1]],'#e3c6bd');
  R(-5,2,9,2,'#bb575c');R(-4,2,5,1,'#f28f73');
  P([[-19,-16],[-11,-20],[-9,-24],[-7,-29],[-9,-31],[-15,-31],[-18,-28],[-18,-32],[-14,-36],[-7,-37],[0,-34],[5,-28],[9,-21],[15,-19],[18,-16],[17,-13],[9,-12],[-7,-12],[-16,-13],[-19,-14]],outer);
  P([[-17,-16],[-9,-19],[-6,-26],[-5,-30],[-9,-33],[-14,-33],[-16,-31],[-14,-34],[-7,-35],[-1,-32],[4,-27],[7,-21],[12,-18],[16,-16],[13,-14],[-7,-14],[-15,-15]],mid);
  P([[-14,-34],[-7,-35],[-1,-32],[3,-27],[4,-24],[0,-25],[-3,-30],[-8,-33]],light);
  P([[-9,-20],[-7,-23],[-2,-21],[7,-22],[9,-19],[2,-17],[-5,-18]],'#a35b69');
  R(-1,-22,5,5,'#e2ae80');R(0,-21,3,3,'#5c3d58');R(1,-20,1,1,'#f1cc9a');
  R(-14,-16,8,1,edge);R(8,-16,6,1,'#8177a0');
  const hx=Math.round(lerp(x+14,x+22,pose)-g*3),hy=Math.round(lerp(y+12,y+4,pose)-g*11);
  line(x+3,y+5,hx,hy,outer,7);line(x+3,y+5,hx-1,hy,mid,5);line(x+6,y+4,hx-1,hy-1,light,1);
  const vx=hx-sx,vy=hy-sy,l=Math.hypot(vx,vy)||1, ex=hx+vx/l*18,ey=hy+vy/l*18;
  line(sx,sy,ex,ey,'#211725',4);line(sx,sy,ex,ey,'#8f5360',2);
  line(sx,sy,lerp(sx,ex,.46),lerp(sy,ey,.46),'#c88875');
  rect(hx-2,hy-2,5,5,outer);rect(hx-1,hy-2,3,3,'#edaf8d');rect(hx,hy+1,3,1,'#b46b63');
  diamond(sx,sy,4,outer);diamond(sx,sy,3,'#b17684');diamond(sx,sy,2,'#e4a78c');rect(sx,sy-1,1,2,'#ffe0aa');
}
function stump(t){
  const u=t-4.20;
  const sh=u>=0?Math.round(Math.sin(u*53)*5*Math.exp(-u*10)):0;
  const x=192+sh,y=119, flash=u>=0&&u<.14;
  rect(174,145,39,2,'#171222');rect(177,147,28,1,'#171222');
  const P=(p,col)=>poly(p.map(([a,b])=>[x+a,y+b]),col);
  P([[-12,2],[-8,-2],[6,-2],[11,1],[11,18],[16,24],[16,27],[9,28],[4,25],[-7,26],[-13,28],[-18,27],[-18,24],[-12,19]],'#211626');
  P([[-10,3],[9,3],[9,19],[14,25],[10,26],[4,23],[-7,24],[-13,26],[-16,25],[-10,20]],flash?'#bc685b':'#774755');
  P([[-9,5],[-5,7],[-5,20],[-10,23],[-13,24],[-9,19]],flash?'#eea173':'#a36662');
  P([[7,5],[9,5],[8,20],[12,24],[7,22],[5,20],[6,12]],'#523242');
  P([[-3,9],[-1,11],[-1,17],[-3,20],[-4,17]],'#4c3041');
  line(x+2,y+8,x+2,y+18,flash?'#eba372':'#a96861');
  P([[-11,1],[-7,-1],[6,-1],[10,2],[7,5],[-7,5],[-11,3]],flash?'#ffe1a0':'#c18b72');
  P([[-7,1],[4,0],[7,2],[4,4],[-6,3]],flash?'#e88a65':'#91605a');
  rect(x-3,y+1,7,2,flash?'#ffcc83':'#dca07a');rect(x-1,y+2,4,1,'#a66b60');
  if(u>=.14){rect(x-9,y+8,3,2,'#3b2537');rect(x-8,y+10,3,4,'#493044');rect(x-9,y+9,1,2,'#c57762')}
}
function orb(x,y,r,t){
  x=Math.round(x);y=Math.round(y);r=Math.max(1,Math.round(r));
  disk(x,y,r+4,'#56304e',r+2);
  disk(x,y,r+1,'#b64a55');disk(x,y,r,'#ec7453');disk(x,y,Math.max(1,r-2),'#ffb461');
  disk(x-1,y-1,Math.max(1,r-4),'#ffe4a2');
  if(r>4){rect(x-2,y-3,3,2,'#fff2c4');rect(x+r+4,y-1,2,1,'#e68167');rect(x-r-5,y+2,2,1,'#d05b60')}
  if(r>6){
    for(let i=0;i<6;i++){const a=t*3+i*Math.PI/3;
      rect(x+Math.cos(a)*(r+4),y+Math.sin(a)*(r+4),i%3===0?2:1,1,i%2?'#f39268':'#ffcc84');
    }
  }
}
const cast=3.62, hit=4.20, shotX=90, shotY=96;
function flight(u){return [lerp(shotX,182,u),lerp(shotY,127,u)-Math.sin(u*Math.PI)*12]}
function effects(t,sx,sy){
  if(t>=.74&&t<cast){
    const q=ease((t-.82)/2.72),r=1+8*q;
    for(let i=0;i<30;i++){
      const start=.74+hash(i+30)*1.22;
      if(t<start)continue;
      const f=((t-start)*(.54+hash(i+89)*.47))%1;
      const d=lerp(23+hash(i+70)*20,r+1,f);
      const a=hash(i+90)*Math.PI*2+f*.66+t*.24;
      const x=sx+Math.cos(a)*d,y=sy+Math.sin(a)*d*.82;
      const col=f>.75?'#ffca83':f>.34?'#e77964':'#a95165';
      if(i%7===0&&f>.35){rect(x,y,2,2,col);rect(x+Math.cos(a)*3,y+Math.sin(a)*3,1,1,'#a95165')}
      else rect(x,y,1,1,col);
    }
    orb(sx,sy,r,t);
  }
  if(t>=cast&&t<hit){
    const u=(t-cast)/(hit-cast);
    const [x,y]=flight(u);
    for(let i=23;i>=1;i--){
      const k=u-i*.012;
      if(k<0)continue;
      const [a,b]=flight(k);
      const d=Math.sin(i*2.1+t*20)*i*.37;
      rect(a,b+d,Math.max(1,4-Math.floor(i/7)),i<8?2:1,i<5?'#ffcb80':i<13?'#ef775a':'#a94a62');
    }
    for(let i=4;i>=1;i--){const [a,b]=flight(Math.max(0,u-i*.031));disk(a,b,7-i,'#b74c5b');disk(a,b,5-i,'#ef7957')}
    orb(x,y,8-u,t);
  }
  const d=t-hit;
  if(d>=0&&d<1.34){
    if(d<.30){
      const r=4+d*78;
      for(let i=0;i<34;i++){
        const a=i*Math.PI/17;
        if(i%6!==5)rect(182+Math.cos(a)*r,127+Math.sin(a)*r*.84,d<.13?2:1,1,d<.13?'#ffbd79':'#b75463');
      }
    }
    if(d<.16){
      const r=Math.max(2,16-d*65);
      diamond(182,127,r,'#ec7655');diamond(182,127,r*.72,'#ffc47c');diamond(182,127,r*.45,'#fff1bd');
      line(182-r*1.3,127,182+r,127,'#ffe6a1');line(182,127-r,182,127+r,'#ffe6a1');
    }
    for(let i=0;i<45;i++){
      const life=.22+hash(i*7+81)*1.12;
      if(d>life)continue;
      const a=hash(i*13+624)*Math.PI*2,v=20+hash(i*4+24)*104;
      const vx=Math.cos(a)*v,vy=Math.sin(a)*v*.88-32;
      const px=182+vx*d, py=127+vy*d+57*d*d;
      if(py>146)continue;
      const col=d/life<.30?'#ffe3a0':d/life<.58?'#ff9e65':d/life<.83?'#d15b56':'#8b465b';
      rect(px,py,i%6===0&&d<.45?3:i%3===0?2:1,i%4===0?2:1,col);
      if(d<.3&&i%3===0)line(px,py,px-vx*.043,py-vy*.043,'#ba5358');
    }
    for(let i=0;i<8;i++){
      const u=d-i*.062;
      if(u>.17&&u<.79)rect(184+(hash(i+88)-.5)*(7+u*19),121-u*34,2+(i%2),2,u<.46?'#805268':'#5b4058');
    }
  }
}

function frame(t){
  rect(0,0,270,360,paper);
  for(let i=0;i<350;i++){
    const x=Math.floor(hash(i*5+198)*270),y=Math.floor(hash(i*5+240)*360);
    rect(x,y,1,1,i%3===0?'#e4d6c3':'#e9dcc8');
  }
  text('24',14,17,ink);rect(29,20,10,1,ink);
  han('测试',43,16,10,ink,12);rect(69,20,2,2,red);han('排版与角色',76,16,10,ink,12);
  rect(219,20,14,1,red);text('08S',239,17,red);
  rect(14,30,242,1,rule);
  han('像素巫师',15,38,38,ink,44);
  const cx=230,cy=58;
  poly([[cx,cy-20],[cx+20,cy],[cx,cy+21],[cx-20,cy]],rule);
  poly([[cx,cy-18],[cx+18,cy],[cx,cy+19],[cx-18,cy]],paper);
  cross(cx,cy,12,red);diamond(cx,cy,8,red);diamond(cx,cy,4,paper);rect(cx,cy,1,1,ink);
  diamond(cx-12,cy-11,2,red);diamond(cx+12,cy+11,2,red);
  han('蓄力、',15,87,13,ink,15);
  han('施法',55,87,13,red,15);
  han('、回收',83,87,13,ink,15);
  rect(55,102,28,1,red);
  text('SPELL STUDY',191,92,muted);

  rect(14,112,242,178,ink);
  c.save();
  c.translate(14,114);
  c.beginPath();c.rect(0,0,242,174);c.clip();
  c.drawImage(scene,0,0);
  const raise=ease((t-.54)/.81)*(1-ease((t-3.38)/.24));
  const thrust=ease((t-3.38)/.24)*(1-ease((t-4.61)/1.03));
  const idleTip=124+Math.round(Math.sin(t*4.3)*1.1);
  const sx=lerp(lerp(74,72,raise),shotX,thrust);
  const sy=lerp(lerp(idleTip,73,raise),shotY,thrust);
  stump(t);
  wizard(t,raise,thrust,sx,sy);
  effects(t,sx,sy);
  rect(10,10,73,13,'#281f37');outline(10,10,73,13,'#51405b');
  rect(14,15,3,3,t<cast?'#e38470':t<4.73?'#ffbf80':'#aa8fad');
  text('FIELD 01',21,13,'#c9a7ad');
  rect(211,10,21,13,'#281f37');outline(211,10,21,13,'#51405b');
  text(t<cast?'01':t<4.73?'02':'03',216,13,'#c9a7ad');
  for(const [x,y,dx,dy] of [[3,4,1,1],[238,4,-1,1],[3,169,1,-1],[238,169,-1,-1]]){
    line(x,y,x+dx*4,y,'#925d70');line(x,y,x,y+dy*4,'#925d70');
  }
  c.restore();

  const current=t<cast?0:t<4.73?1:2;
  text('CASTING CYCLE',14,299,ink);
  text(t.toFixed(2)+' / 08.00',191,299,muted);
  rect(14,310,242,1,rule);
  const starts=[0,cast,4.73], ends=[cast,4.73,8];
  ['CHARGE','CAST','RESET'].forEach((label,i)=>{
    const x=14+i*82, active=i===current, done=i<current;
    rect(x,317,78,23,active?'#e7c8b8':'#e8dac7');
    rect(x,317,78,2,done?'#9c7277':active?'#cc9a8a':'#d6c3b3');
    rect(x,317,Math.floor(78*clamp((t-starts[i])/(ends[i]-starts[i]))),2,active?red:done?'#9c7277':rule);
    text('0'+(i+1),x+5,326,active?red:muted);
    text(label,x+24,326,active?red:ink);
  });
  rect(14,348,242,1,rule);
  for(let i=0;i<3;i++)rect(14+i*4,353,2,2,i===0?red:rule);
  for(let i=0;i<3;i++)rect(254-i*4,353,2,2,i===0?red:rule);
}
makeScene();
window.seek=async(t)=>{const u=Number(t);frame(Number.isFinite(u)?Math.max(0,Math.min(8,u)):0)};
window.seek(0).then(()=>document.fonts.ready).then(()=>{window.READY=true});
</script>
</body>
</html>
```