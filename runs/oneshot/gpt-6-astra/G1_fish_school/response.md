```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=1080,initial-scale=1">
<title>19 — 鱼群涌现</title>
<style>
*{box-sizing:border-box}html,body{margin:0;width:1080px;height:1440px;overflow:hidden;background:#071f25;color:#e2f0e7;font-family:"Noto Sans CJK SC","Microsoft YaHei",sans-serif}main{position:relative;width:1080px;height:1440px;background:linear-gradient(120deg,#0f3135,#071d23 68%)}header{position:absolute;inset:52px 54px auto;border-top:1px solid #73908b;padding-top:20px}.meta{font-size:23px;letter-spacing:3px;color:#b5cdc4}.id{float:right;font:16px monospace;letter-spacing:3px;color:#8faea6;padding-top:6px}h1{font-size:90px;line-height:1.14;letter-spacing:3px;margin:26px 0 14px;font-weight:800}header p{font-size:31px;letter-spacing:2px;margin:0;color:#cadbd2}b{color:#ff756b}section{position:absolute;left:48px;top:322px;width:984px;height:860px;border:1px solid #597c79;overflow:hidden}canvas{display:block}.hud{position:absolute;left:24px;right:24px;top:23px;display:flex;align-items:center;justify-content:space-between;font:16px monospace;letter-spacing:2px;color:#d5ece1}.hud i{display:inline-block;background:#ff8677;width:9px;height:9px;border-radius:50%;margin-right:10px}.tag{background:#082e34c9;padding:9px 12px;border-left:2px solid #9ed8bf}.lower{position:absolute;bottom:19px;left:24px;right:24px;display:flex;align-items:end;justify-content:space-between;color:#c5dfd3;font:15px monospace;letter-spacing:2px}.scale{display:block;width:97px;height:7px;border:1px solid #a4c7ba;border-top:0;margin-bottom:8px}footer{position:absolute;left:52px;right:52px;top:1211px}.line{display:flex;align-items:center;justify-content:space-between;color:#a1beb4;font:17px monospace;letter-spacing:2px}.line strong{font:600 25px sans-serif;color:#e2eee4;letter-spacing:3px}.rules{display:flex;margin-top:23px;border-top:1px solid #4c6b67;border-bottom:1px solid #4c6b67;padding:22px 0}.rule{width:33.333%;display:flex;align-items:center;gap:16px;padding-left:28px;border-left:1px solid #42625f}.rule:first-child{padding-left:0;border:none}.rule svg{width:50px;height:42px;stroke:#addac8;stroke-width:2.5;fill:none}.rule span{font-size:24px;letter-spacing:3px}.rule small{display:block;color:#92b0a6;font:12px monospace;letter-spacing:2px;margin-top:4px}.rail{height:3px;background:#365451;margin-top:20px}.rail div{height:3px;background:#ff8273}
</style>
</head>
<body><main><header><div class="meta">19 — 测试 · 群体与粒子<span class="id">PELAGIC FIELD NOTES / 019</span></div><h1>鱼群涌现</h1><p>没有领头鱼，也能<b>一起转向</b></p></header>
<section><canvas id="sea" width="984" height="860"></canvas><div class="hud"><span class="tag"><i></i>俯视观测 / TRACKING</span><span> N = 360</span></div><div class="lower"><span><span class="scale"></span>FIELD / 19</span><span id="time"></span></div></section>
<footer><div class="line"><strong id="stage"></strong><span>BOIDS &nbsp;/&nbsp; LOCAL RULES</span></div><div class="rules">
<div class="rule"><svg viewBox="0 0 50 42"><path d="M20 21H4l7-7M4 21l7 7m19-7h16l-7-7m7 7-7 7"/></svg><span>分离<small>SEPARATION</small></span></div>
<div class="rule"><svg viewBox="0 0 50 42"><path d="M3 10h31l-5-5m5 5-5 5M10 22h33l-5-5m5 5-5 5M4 34h29l-5-5m5 5-5 5"/></svg><span>对齐<small>ALIGNMENT</small></span></div>
<div class="rule"><svg viewBox="0 0 50 42"><path d="M2 5l17 13-3-9m3 9-10-1M48 5 31 18l3-9m-3 9 10-1M25 40V26l-6 6m6-6 6 6"/></svg><span>聚合<small>COHESION</small></span></div></div><div class="rail"><div id="progress"></div></div></footer></main>
<script>
const C=sea.getContext('2d'),W=984,H=860,N=360,R=675,pi=Math.PI,dt=1/30;let seed=190019;
function rand(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296}
const clamp=(v,a,b)=>Math.min(b,Math.max(a,v)),mix=(a,b,k)=>a+(b-a)*k,S=x=>{x=clamp(x,0,1);return x*x*(3-2*x)};
let f=[],frames=[];for(let i=0;i<N;i++){let a=rand()*2*pi,r=Math.sqrt(rand()),x=Math.cos(a)*210*r,y=Math.sin(a)*126*r;f.push({x,y,u:125,v:0,h:y,k:x,side:y>0?1:-1,l:8+rand()*8,phase:rand()*6.28,tint:rand()})}
function path(x,p){let d=Math.abs(x-R),b=1-S((d-50)/256);return p.h*(1-.43*b)+p.side*150*b+13*Math.sin(x/180)-.83*Math.max(0,x-931)*S((x-931)/144)}
for(let n=0;n<=300;n++){
 let arr=new Float32Array(N*4),grid=new Map;
 f.forEach((p,i)=>{arr.set([p.x,p.y,p.u,p.v],i*4);let k=Math.floor(p.x/35)*1000+Math.floor(p.y/35);if(!grid.has(k))grid.set(k,[]);grid.get(k).push(p)});frames.push(arr);
 let vel=f.map(p=>{let sx=0,sy=0,ax=0,ay=0,cx=0,cy=0,count=0,gx=Math.floor(p.x/35),gy=Math.floor(p.y/35);
 for(let j=-1;j<=1;j++)for(let k=-1;k<=1;k++)for(let q of grid.get((gx+j)*1000+gy+k)||[]){let x=q.x-p.x,y=q.y-p.y,d=x*x+y*y;if(!d||d>1225)continue;count++;ax+=q.u;ay+=q.v;cx+=x;cy+=y;if(d<180){let w=(14-Math.sqrt(d))/Math.max(d,1);sx-=x*w;sy-=y*w}}
 let speed=132,goal=path(p.x,p),dv=(path(p.x+3,p)-goal)/3*speed;
 return [p.u+dt*(2*(speed-p.u)+.52*(p.k+speed*n*dt-p.x)+sx*61+(count?(.8*(ax/count-p.u)+.42*cx/count):0)),p.v+dt*(3.8*(dv-p.v)+5*(goal-p.y)+sy*66+(count?(.9*(ay/count-p.v)+.55*cy/count):0))]});
 f.forEach((p,i)=>{[p.u,p.v]=vel[i];p.x+=p.u*dt;p.y+=p.v*dt})
}
const dust=Array.from({length:245},()=>[rand()*W,rand()*H,rand(),rand()*6.28]);
let rock=[];for(let i=0;i<17;i++){let a=2*pi*i/17,r=.87+rand()*.18;rock.push([Math.cos(a)*91*r,Math.sin(a)*107*r])}
function poly(points,fill){C.beginPath();points.forEach(([x,y],i)=>i?C.lineTo(x,y):C.moveTo(x,y));C.closePath();C.fillStyle=fill;C.fill()}
function reef(x,y){C.save();C.translate(x,y);let g=C.createRadialGradient(15,22,40,22,32,148);g.addColorStop(0,'#001619b8');g.addColorStop(1,'#00161900');C.fillStyle=g;C.fillRect(-160,-150,350,355);
poly(rock,'#101e20');let inner=rock.map(([x,y],i)=>[x*.56-11+5*Math.sin(i*9),y*.6-13]);for(let i=0;i<17;i++){let j=(i+1)%17,z=Math.round(16-8*Math.cos(i*.37)-6*Math.sin(i*.37));poly([rock[i],rock[j],inner[j],inner[i]],`rgb(${z-6},${z+9},${z+10})`);poly([inner[i],inner[j],[-19,-24]],`rgb(${z-3},${z+13},${z+13})`)}C.restore()}
function water(t,cam,cy){let g=C.createLinearGradient(0,0,W,H);g.addColorStop(0,'#216768');g.addColorStop(.4,'#104d53');g.addColorStop(1,'#062a35');C.fillStyle=g;C.fillRect(0,0,W,H);
 for(let i=-2;i<10;i++){let x=i*165-cam*.14+24*Math.sin(t*.32+i);let g=C.createLinearGradient(x,0,x+115,55);g.addColorStop(0,'#bdfad400');g.addColorStop(.45,'#acf4ce0e');g.addColorStop(.76,'#a8efd206');g.addColorStop(1,'#aceed100');poly([[x,-30],[x+130,-30],[x-275,890],[x-450,890]],g)}
 function pt(i,j){return [i*105+(j%2)*40+26*Math.sin(i*7.3+j*2+t*.44)-cam*.27,j*64+18*Math.cos(i*3.1+j*6.7+t*.54)-cy*.22]}
 for(let j=-3;j<16;j++)for(let i=-2;i<15;i++){let a=pt(i,j),b=pt(i+1,j),d=pt(i+(j%2===0?-1:0),j+1),z=.025+.045*(.5+.5*Math.sin(i*5.1+j*1.1+t*.61));C.strokeStyle=`rgba(169,245,203,${z})`;C.lineWidth=1.8+1.1*Math.sin(j+i+t);C.beginPath();C.moveTo(b[0],b[1]);C.quadraticCurveTo((a[0]+b[0])/2,(a[1]+b[1])/2+16,...a);C.quadraticCurveTo((a[0]+d[0])/2+13,(a[1]+d[1])/2,...d);C.stroke()}
 for(let [x,y,s,a] of dust){x=((x-cam*(.2+s*.42)+7*Math.sin(t*.7+a))%W+W)%W;y=((y-cy*.4-t*s*2)%H+H)%H;C.fillStyle=`rgba(198,240,210,${.1+s*.31})`;C.beginPath();C.arc(x,y,.5+s*1.5,0,7);C.fill()}
}
function fish(x,y,u,v,p,t){C.save();C.translate(x,y);C.rotate(Math.atan2(v,u));let l=p.l,w=l*.198,sw=Math.sin(t*12+p.phase)*w*.74;
 C.fillStyle='#002b3480';C.beginPath();C.ellipse(1,5,l*.48,w*.9,0,0,7);C.fill();
 poly([[-l*.33,0],[-l*.77,sw-w*.87],[-l*.69,sw],[-l*.79,sw+w*.9]],p.tint>.55?'#99bbab':'#639e98');
 C.beginPath();C.moveTo(l*.54,0);C.bezierCurveTo(l*.4,-w,l*.04,-w*1.36,-l*.43,sw*.28);C.quadraticCurveTo(l*.15,w*1.84,l*.54,0);C.fillStyle=p.tint>.84?'#f5e2ae':p.tint>.36?'#c7ddc7':'#8fbdb2';C.fill();poly([[l*.31,-w*.49],[l*.02,-w*.95],[-l*.28,-w*.18]],'#e8f1d7');C.restore()}
window.DUR=10;window.seek=async(t)=>{t=clamp(+t,0,10);let n=t*30,i=Math.floor(n),a=frames[i],b=frames[Math.min(i+1,300)],k=n-i,cam=132*t,cy=-.72*Math.max(0,cam-930),ox=404-cam,oy=440-cy;water(t,cam,cy);reef(R+ox,oy);
 f.forEach((p,j)=>{let q=j*4;fish(ox+mix(a[q],b[q],k),oy+mix(a[q+1],b[q+1],k),mix(a[q+2],b[q+2],k),mix(a[q+3],b[q+3],k),p,t)});
 let rx=R+ox;if(rx>80&&rx<855){C.strokeStyle='#c2ded18c';C.lineWidth=1;C.beginPath();C.moveTo(rx+38,oy+82);C.lineTo(rx+89,oy+174);C.lineTo(rx+135,oy+174);C.stroke();C.fillStyle='#c8dfd3';C.font='16px monospace';C.fillText('礁石 / R01',rx+94,oy+165)}
 time.textContent='T + '+t.toFixed(2).padStart(5,'0')+' s';stage.textContent=t<2.65?'01  /  集群巡游':t<6.7?'02  /  遇礁分流':t<8.2?'03  /  双流汇合':'04  /  协同转向';progress.style.width=t*10+'%'};
(async()=>{await document.fonts.ready;await window.seek(0);window.READY=true})();
</script></body></html>
```