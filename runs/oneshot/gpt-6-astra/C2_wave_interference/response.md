```html
<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=1080,initial-scale=1">
<title>08 — 双波源干涉</title>
<style>
*{box-sizing:border-box}
html,body{margin:0;width:1080px;height:1440px;overflow:hidden;background:#f2f1e9;color:#172e30}
body{font-family:"Noto Sans CJK SC","Microsoft YaHei",sans-serif}
main{width:100%;height:100%;padding:48px 48px 0}
.mono{font-family:ui-monospace,"DejaVu Sans Mono",monospace;font-variant-numeric:tabular-nums}
header{display:flex;justify-content:space-between;align-items:center;border-top:3px solid #193638;padding-top:17px;font-size:21px;letter-spacing:2px}
.eng{font-size:15px;letter-spacing:2.4px;color:#5d7170}
h1{font-size:92px;line-height:1.16;letter-spacing:-4px;margin:24px 0 10px;font-weight:850}
.sub{font-size:32px;letter-spacing:1px;margin:0 0 30px}.sub b{color:#bd483b;font-weight:700}
.field{height:828px;position:relative;overflow:hidden;background:#082c38;border-radius:4px}
#water{display:block;width:984px;height:828px}
.hud{position:absolute;left:26px;right:26px;display:flex;align-items:center;justify-content:space-between;color:#d9f7ee}
.top{top:24px;font-size:16px;letter-spacing:2px}.top span:first-child{display:flex;align-items:center;gap:12px}.dot{width:9px;height:9px;border-radius:50%;background:#ff997a}
.bot{bottom:21px;font-size:15px;letter-spacing:2px}
.bot span{background:#092934ce;padding:8px 12px;border:1px solid #aadacd44}
#marks{position:absolute;inset:0;pointer-events:none}
.analysis{margin-top:23px;border-top:2px solid #284347;border-bottom:1px solid #aebdb8;display:grid;grid-template-columns:243px 1fr;height:159px;align-items:center;gap:20px}
.small{color:#5d7371;font-size:15px;letter-spacing:2px}
h2{font-size:31px;letter-spacing:1px;margin:7px 0 4px}
.desc{font-size:17px;color:#58706d}
#chart{width:720px;height:124px}
footer{padding-top:20px;display:flex;align-items:center;gap:20px;font-size:16px;letter-spacing:1px}
.track{flex:1;height:3px;background:#ced5cc}.fill{height:100%;background:#bf5144;transform-origin:left}
</style>
</head>
<body><main>
<header><span>08 — 测试 · 物理仿真</span><span class="eng mono">WAVE LAB &nbsp;/&nbsp; SERIES 01</span></header>
<h1>双波源干涉</h1>
<p class="sub">峰峰相遇<b>加强</b>，峰谷相遇<b>抵消</b></p>
<section class="field">
<canvas id="water" width="984" height="828"></canvas>
<canvas id="marks" width="984" height="828"></canvas>
<div class="hud top mono"><span><i class="dot"></i> SURFACE VIEW</span><span id="time"></span></div>
<div class="hud bot"><span id="stage"></span><span class="mono">λ = 0.96 m</span></div>
</section>
<section class="analysis"><div><div class="small mono">A—A′ / PROFILE</div><h2>截面波形</h2><div class="desc">沿虚线读取水面位移</div></div><canvas id="chart" width="720" height="124"></canvas></section>
<footer><span class="mono">TIME AXIS</span><div class="track"><div class="fill" id="fill"></div></div><span class="mono">00 — 10 s</span></footer>
</main>
<script>
window.DUR=10;
const $=id=>document.getElementById(id), W=984,H=828, scale=82,sy=.66,cy=Math.sqrt(1-sy*sy), section=-2.45;
const gl=$('water').getContext('webgl',{antialias:true,preserveDrawingBuffer:true,alpha:false});
const vs=`
precision highp float;
attribute vec2 pos;
uniform float t;
varying vec3 vP;
varying vec2 grad;
const float k=6.5449847;
vec3 wave(vec2 p,float x,float start){
 vec2 d=p-vec2(x,0.);
 float r=sqrt(dot(d,d)+.0064);
 float a=t-start-r/2.4;
 float e=smoothstep(0.,.55,a);
 float q=clamp(a/.55,0.,1.);
 float de=-6.*q*(1.-q)/(.55*2.4);
 float amp=.112*inversesqrt(1.+.085*r);
 float phase=k*r-15.707963*(t-start);
 float h=amp*e*cos(phase);
 float dr=amp*((de-e*.0425/(1.+.085*r))*cos(phase)-e*k*sin(phase));
 return vec3(h,dr*d/r);
}
void main(){
 vec3 w=wave(pos,-1.92,0.)+wave(pos,1.92,1.6);
 vP=vec3(pos.x,w.x,pos.y);grad=w.yz;
 gl_Position=vec4(pos.x/6.,(w.x*.7512656-pos.y*.66)/5.0487805,0.,1.);
}`;
const fs=`
precision highp float;
varying vec3 vP; varying vec2 grad;
void main(){
 vec2 p=vP.xz;
 vec3 n=normalize(vec3(-grad.x,1.,-grad.y));
 vec3 V=vec3(0.,.66,.7512656);
 vec3 r=reflect(-V,n);
 float facing=clamp(dot(n,V),0.,1.);
 float sky=smoothstep(-.36,.8,r.y);
 float ca=.5+.5*sin(p.x*.73+p.y*.46+sin(p.y*.83));
 vec3 deep=mix(vec3(.015,.127,.165),vec3(.035,.233,.254),.22+.55*ca);
 vec3 c=deep+vec3(.015,.11,.14)*sky;
 float fres=pow(1.-facing,2.);
 c+=vec3(.07,.28,.31)*fres;
 vec3 lamp=normalize(vec3(-.48,.68,-.56));
 float soft=exp(-4.*pow((r.x-lamp.x),2.)-18.*pow((r.z-lamp.z),2.)-5.*pow(r.y-lamp.y,2.));
 float strip=exp(-26.*pow(r.x+.36,2.)-190.*pow(r.z+.68,2.)-50.*pow(r.y-.64,2.));
 float rim=pow(max(dot(r,normalize(vec3(.56,.44,-.70))),0.),24.);
 c+=vec3(.21,.51,.51)*soft+vec3(.70,.77,.64)*strip+vec3(.43,.57,.50)*rim;
 c+=vec3(.025,.105,.095)*smoothstep(.04,.19,vP.y);
 float vign=1.-.14*smoothstep(.3,1.,length((gl_FragCoord.xy/vec2(984.,828.)-.5)*1.48));
 gl_FragColor=vec4(c*vign,1.);
}`;
function shader(type,src){const s=gl.createShader(type);gl.shaderSource(s,src);gl.compileShader(s);if(!gl.getShaderParameter(s,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(s));return s}
const pr=gl.createProgram();gl.attachShader(pr,shader(gl.VERTEX_SHADER,vs));gl.attachShader(pr,shader(gl.FRAGMENT_SHADER,fs));gl.linkProgram(pr);gl.useProgram(pr);
const nx=235,nz=272,pts=[],idx=[];
for(let j=0;j<nz;j++)for(let i=0;i<nx;i++){pts.push(-6.03+12.06*i/(nx-1),-8.1+16.2*j/(nz-1));if(i<nx-1&&j<nz-1){let n=j*nx+i;idx.push(n,n+1,n+nx,n+1,n+nx+1,n+nx)}}
function buf(t,a){gl.bindBuffer(t,gl.createBuffer());gl.bufferData(t,a,gl.STATIC_DRAW)}
buf(gl.ARRAY_BUFFER,new Float32Array(pts));const at=gl.getAttribLocation(pr,'pos');gl.enableVertexAttribArray(at);gl.vertexAttribPointer(at,2,gl.FLOAT,false,0,0);buf(gl.ELEMENT_ARRAY_BUFFER,new Uint16Array(idx));const ut=gl.getUniformLocation(pr,'t');
function height(x,z,t){
 let h=0;for(const [sx,st] of [[-1.92,0],[1.92,1.6]]){let r=Math.sqrt((x-sx)**2+z*z+.0064),q=Math.max(0,Math.min(1,(t-st-r/2.4)/.55));h+=.112*q*q*(3-2*q)*Math.cos(6.5449847*r-15.707963*(t-st))/Math.sqrt(1+.085*r)}return h}
const m=$('marks').getContext('2d'),c=$('chart').getContext('2d');
function paint(t){
 gl.viewport(0,0,W,H);gl.uniform1f(ut,t);gl.drawElements(gl.TRIANGLES,idx.length,gl.UNSIGNED_SHORT,0);
 m.clearRect(0,0,W,H);m.lineWidth=1;m.font='15px monospace';
 let y=H/2+section*sy*scale;m.strokeStyle='#c8e6dc85';m.setLineDash([5,8]);m.beginPath();m.moveTo(48,y);m.lineTo(W-48,y);m.stroke();m.setLineDash([]);m.fillStyle='#e2f0de';m.fillText('A',26,y+5);m.fillText('A′',W-39,y+5);
 for(let i=0;i<2;i++){let x=i?1.92:-1.92,px=W/2+x*scale,py=H/2-height(x,0,t)*cy*scale,col=t<(i?1.6:0)?'#a9c0bd':'#ffb08e';m.strokeStyle=col;m.fillStyle=col;m.lineWidth=1.6;m.beginPath();m.ellipse(px,py,10,6.6,0,0,7);m.stroke();m.beginPath();m.arc(px,py,3,0,7);m.fill();let d=i?1:-1;m.beginPath();m.moveTo(px+8*d,py-5);m.lineTo(px+27*d,py-27);m.lineTo(px+42*d,py-27);m.stroke();m.font='bold 18px monospace';m.textAlign=i?'left':'right';m.fillText(i?'S₂':'S₁',px+47*d,py-22);m.textAlign='left'}
 c.clearRect(0,0,720,124);c.lineWidth=1;c.strokeStyle='#d0d8cf';c.beginPath();for(let j=0;j<=12;j++){let x=12+j*58;c.moveTo(x,10);c.lineTo(x,108)}for(const y of [18,59,100]){c.moveTo(12,y);c.lineTo(708,y)}c.stroke();
 c.beginPath();for(let i=0;i<=696;i++){let h=height(i/696*12-6,section,t);let y=59-h*217;i?c.lineTo(12+i,y):c.moveTo(12,y)}c.strokeStyle='#167772';c.lineWidth=2.8;c.stroke();c.lineTo(708,59);c.lineTo(12,59);c.closePath();c.fillStyle='#18807918';c.fill();
 $('stage').textContent=t<1.6?'01  /  单源起振':t<4.7?'02  /  双源叠加':'03  /  稳态干涉';
 $('time').textContent='T + '+t.toFixed(2).padStart(5,'0')+' s';$('fill').style.transform='scaleX('+t/10+')'
}
window.seek=async t=>paint(Math.max(0,Math.min(10,Number(t))));
document.fonts.ready.then(async()=>{await window.seek(0);window.READY=true});
</script></body></html>
```