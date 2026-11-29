```html
<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=1080,height=1440,initial-scale=1">
<title>11 — 光线追踪</title>
<style>
*{box-sizing:border-box}
html,body{width:1080px;height:1440px;margin:0;overflow:hidden;background:#090f19}
body{color:#f0eee7;font-family:"PingFang SC","Microsoft YaHei","Noto Sans CJK SC",sans-serif}
canvas{position:absolute;inset:0;width:1080px;height:1440px;display:block}
.grade{position:absolute;inset:0;pointer-events:none;background:
linear-gradient(180deg,#090f19 0%,rgba(9,15,25,.94) 12%,rgba(9,15,25,.29) 32%,transparent 48%,transparent 70%,rgba(9,15,25,.22) 78%,#090f19 95%),
radial-gradient(ellipse at 52% 52%,transparent 40%,rgba(5,9,16,.43) 100%)}
header{position:absolute;top:58px;left:72px;right:72px;border-top:1px solid #a4b5c54d;padding-top:23px}
.kicker{font-size:24px;letter-spacing:3px;color:#b7c5cf}
h1{font-size:112px;font-weight:800;letter-spacing:6px;line-height:1.08;margin:27px 0 16px}
.sub{font-size:34px;letter-spacing:4px;color:#c7d1d9}
.sub b{color:#ff665e;font-weight:750}
.mono{font-family:ui-monospace,"SFMono-Regular",Consolas,monospace}
.diagram{position:absolute;right:0;top:42px;width:138px;height:149px;color:#aabcca;text-align:center;font-size:12px;letter-spacing:2px}
.diagram svg{display:block;margin:auto}
.edge{position:absolute;top:440px;bottom:280px;width:14px;border-top:1px solid #b0c6d26b;border-bottom:1px solid #b0c6d26b}
.edge.l{left:35px;border-left:1px solid #b0c6d24d}.edge.r{right:35px;border-right:1px solid #b0c6d24d}
footer{position:absolute;left:72px;right:72px;bottom:54px}
.legend{display:grid;grid-template-columns:1fr 1fr 1fr;gap:28px;margin-bottom:35px}
.cell{padding-top:15px;border-top:1px solid #a4b5c54d}
.name{display:flex;gap:11px;align-items:center;font-size:21px;letter-spacing:2px}
.key{height:8px;width:8px;border-radius:50%;background:#9bdfe6;box-shadow:0 0 12px #9bdfe66b}
.cell:nth-child(2) .key{background:#e2e8ef;box-shadow:0 0 12px #e2e8ef6b}
.cell:nth-child(3) .key{background:#ffc386;box-shadow:0 0 12px #ffc38680}
.en{font-size:12px;color:#9badba;letter-spacing:1.5px;margin:7px 0 0 19px}
.timeline{display:flex;align-items:center;gap:19px;color:#b6c4ce;font-size:13px;letter-spacing:1.4px}
.track{position:relative;height:1px;background:#455461;flex:1}
#fill{position:absolute;inset:0;background:#ff7368;transform-origin:left}
#pip{position:absolute;top:-3px;width:7px;height:7px;background:#ff7368;border-radius:50%;transform:translateX(-50%)}
#angle{width:4ch;text-align:right;font-variant-numeric:tabular-nums}
</style>
</head>
<body>
<canvas id="view" width="1080" height="1440"></canvas>
<div class="grade"></div>
<header>
  <div class="kicker">11 — 测试 · 光学渲染</div>
  <h1>光线追踪</h1>
  <div class="sub">反射、折射与<b>焦散</b></div>
  <div class="diagram mono" aria-hidden="true">
    <svg viewBox="0 0 132 114" width="132" height="114">
      <circle cx="66" cy="55" r="42" fill="none" stroke="#8fa6b7" stroke-opacity=".28" stroke-dasharray="2 5"/>
      <path d="M24 55a42 42 0 0 1 84 0M16 55h16m68 0h16M66 7v13m0 70v13" fill="none" stroke="#9ab1c1" stroke-opacity=".58"/>
      <path d="M39 55h54M66 31v48" fill="none" stroke="#9ab1c1" stroke-opacity=".22"/>
      <circle cx="57" cy="55" r="6" fill="none" stroke="#9bdfe6"/>
      <circle cx="75" cy="55" r="6" fill="#dbe4eb"/>
      <circle id="orbitDot" cx="24" cy="55" r="4" fill="#ff7368"/>
    </svg>
    180° ORBIT
  </div>
</header>
<div class="edge l"></div><div class="edge r"></div>
<footer>
  <div class="legend">
    <div class="cell"><div class="name"><i class="key"></i>玻璃 · 折射倒像</div><div class="en mono">GLASS / IOR 1.50</div></div>
    <div class="cell"><div class="name"><i class="key"></i>金属 · 镜面反射</div><div class="en mono">METAL / SPECULAR</div></div>
    <div class="cell"><div class="name"><i class="key"></i>地面 · 透射焦散</div><div class="en mono">FLOOR / CAUSTIC</div></div>
  </div>
  <div class="timeline mono"><span>CAM&nbsp; / &nbsp;01</span><div class="track"><div id="fill"></div><div id="pip"></div></div><span id="angle">000°</span></div>
</footer>

<script id="vert" type="x-shader/x-vertex">#version 300 es
void main(){
  vec2 p=vec2(float((gl_VertexID<<1)&2),float(gl_VertexID&2));
  gl_Position=vec4(p*2.-1.,0.,1.);
}
</script>
<script id="frag" type="x-shader/x-fragment">#version 300 es
precision highp float;
out vec4 frag;
uniform vec3 eye, fw, rt, up;
uniform vec3 lamp, lu, lv, ln;
uniform sampler2D photons;
const float SKY=1e5;
const vec3 G=vec3(-1.28,.99,.06);
const vec3 M=vec3(1.26,.97,-.24);
const float RG=.99, RM=.97;
const vec3 warm=vec3(1.,.86,.68);
const vec3 cool=vec3(.16,.27,.42);

float ball(vec3 o,vec3 d,vec3 c,float r){
  vec3 q=o-c;
  float b=dot(q,d), h=b*b-dot(q,q)+r*r;
  if(h<0.)return SKY;
  float t=-b-sqrt(h);
  return t>.0008?t:SKY;
}
float ground(vec3 o,vec3 d){
  if(d.y>-.00005)return SKY;
  float f=-o.y/d.y;
  return f>.0003?f:SKY;
}
float box(vec2 p,vec2 e,float blur){
  vec2 a=abs(p)-e;
  return 1.-smoothstep(-blur,blur,max(a.x,a.y));
}

vec3 studio(vec3 o,vec3 d){
  float den=dot(d,ln);
  if(den<-.001){
    float t=dot(lamp-o,ln)/den;
    if(t>.001){
      vec3 h=o+t*d-lamp;
      vec2 q=vec2(dot(h,lu),dot(h,lv));
      float a=box(q,vec2(1.28,.83),.018);
      if(a>.001){
        float face=box(q,vec2(1.22,.77),.023);
        return mix(vec3(.035,.043,.052),vec3(7.8,6.7,5.5),face)*a;
      }
    }
  }
  float da=max(dot(d.xz,d.xz),.0001);
  float b=dot(o.xz,d.xz);
  float h=max(b*b-da*(dot(o.xz,o.xz)-150.),0.);
  vec3 w=o+d*clamp((-b+sqrt(h))/da,0.,72.);
  float angle=atan(w.z,w.x);
  float band=fract(angle*.63661977+.19);
  float high=clamp(d.y*.66+.42,0.,1.);
  vec3 c=mix(vec3(.045,.066,.095),vec3(.16,.24,.37),high);
  c+=vec3(.08,.115,.16)*exp(-abs(w.y-2.1)*.31);
  float y=w.y;
  // Repeated architectural bays: tall glazing, a low rail and asymmetric slats.
  float glass=box(vec2(band-.43,(y-2.65)*.064),vec2(.291,.135),.006);
  c=mix(c,vec3(.32,.58,.70)*(.58+.42*exp(-abs(y-3.4)*.47)),glass*.79);
  float ribs=(1.-smoothstep(.021,.057,abs(fract((band-.142)*8.)-.5)))*glass;
  c=mix(c,vec3(.028,.066,.095),ribs*.95);
  float rail=box(vec2(band-.43,(y-1.37)*.11),vec2(.29,.008),.003);
  c=mix(c,vec3(.065,.107,.14),rail);
  float beam=box(vec2(band-.43,(y-4.64)*.1),vec2(.29,.009),.005);
  c+=vec3(.44,.61,.69)*beam;
  float bronze=box(vec2(band-.83,(y-1.76)*.09),vec2(.038,.125),.004);
  c=mix(c,vec3(.61,.29,.13),bronze*.72);
  float stripe=box(vec2(band-.903,(y-2.62)*.09),vec2(.009,.185),.003);
  c+=vec3(.63,.44,.25)*stripe;
  return c;
}

const vec2 taps[9]=vec2[9](
  vec2(0.,0.),vec2(-.85,-.71),vec2(.02,-.79),vec2(.79,-.60),
  vec2(-.65,.05),vec2(.7,.13),vec2(-.84,.72),vec2(-.03,.74),vec2(.84,.8)
);
float visibility(vec3 p){
  float result=0.;
  for(int i=0;i<9;i++){
    vec3 v=lamp+(lu*1.22)*taps[i].x+(lv*.77)*taps[i].y-p;
    float len=length(v);
    vec3 d=v/len, q=p-M;
    float b=dot(q,d), s2=max(dot(q,q)-b*b,0.);
    float metal=(b<0.&&-b<len)?smoothstep(.82,.99,s2):1.;
    q=p-G;
    b=dot(q,d);s2=max(dot(q,q)-b*b,0.);
    float glass=(b<0.&&-b<len)?mix(.28,1.,smoothstep(.45,1.02,s2)):1.;
    result+=metal*glass;
  }
  return result/9.;
}

vec3 floorShade(vec3 p,vec3 d){
  vec2 q=p.xz/1.04;
  vec2 f=fract(q);
  float ck=mod(floor(q.x)+floor(q.y),2.);
  float farD=length(p.xz);
  float aa=clamp(.003+farD*.0018,.003,.09);
  vec2 edge=min(f,1.-f);
  float seam=min(edge.x,edge.y);
  ck=mix(.5,ck,smoothstep(0.,aa,seam));
  vec3 al=mix(vec3(.033,.055,.08),vec3(.62,.67,.66),ck);
  al*=.88+.12*smoothstep(.0,.019,seam);
  al*=1.+.027*sin(p.x*97.+sin(p.z*205.))*sin(p.z*126.);
  vec3 toL=lamp-p;
  float attenuation=clamp(44./dot(toL,toL),0.,1.65);
  float diffuse=max(normalize(toL).y,0.);
  float vis=farD<12.?visibility(p):1.;
  float ag=smoothstep(.24,1.22,length(p.xz-G.xz));
  float am=smoothstep(.24,1.25,length(p.xz-M.xz));
  vec3 c=al*(cool*(.40+.60*ag*am)+warm*(1.04*attenuation*diffuse*vis));
  vec2 uv=(p.xz-vec2(-2.9,-1.65))/vec2(4.5,4.35);
  if(all(greaterThan(uv,vec2(0.)))&&all(lessThan(uv,vec2(1.)))){
    vec3 ca=texture(photons,uv).rgb;
    c+=ca*ca*4.9*vec3(1.,.88,.72)*(.36+.81*sqrt(al));
  }
  c+=vec3(.028,.046,.071)*(.25+.75*pow(1.-abs(d.y),4.))*smoothstep(.3,1.6,min(length(p.xz-G.xz),length(p.xz-M.xz)));
  float mist=1.-exp(-.0042*farD*farD);
  return mix(c,vec3(.062,.096,.142),mist);
}
vec3 base(vec3 o,vec3 d){
  float f=ground(o,d);
  return f<SKY?floorShade(o+f*d,d):studio(o,d);
}
vec3 pastGlass(vec3 o,vec3 d){
  float f=ground(o,d);
  float m=ball(o,d,M,RM);
  if(m<f){
    vec3 p=o+m*d,n=normalize(p-M);
    return base(p+n*.003,reflect(d,n))*vec3(.90,.93,.98);
  }
  return f<SKY?floorShade(o+f*d,d):studio(o,d);
}
vec3 glassShade(vec3 p,vec3 d){
  vec3 n=normalize(p-G);
  float cosI=max(0.,dot(n,-d));
  float fr=.04+.96*pow(1.-cosI,5.);
  vec3 inside=refract(d,n,1./1.5);
  float chord=max(.001,-2.*dot(p-G,inside));
  vec3 exitP=p+inside*chord;
  vec3 exitN=normalize(exitP-G);
  vec3 outD=refract(inside,-exitN,1.5);
  if(dot(outD,outD)<.01)outD=reflect(d,n);
  vec3 through=pastGlass(exitP+outD*.003,outD);
  through*=exp(-chord*vec3(.088,.021,.015));
  vec3 gloss=pastGlass(p+n*.003,reflect(d,n));
  return through*(1.-fr)*(.96+.04*cosI)+gloss*fr;
}
vec3 trace(vec3 o,vec3 d){
  float f=ground(o,d), g=ball(o,d,G,RG), m=ball(o,d,M,RM);
  if(g<min(m,f))return glassShade(o+g*d,d);
  if(m<f){
    vec3 p=o+m*d,n=normalize(p-M);
    vec3 rr=reflect(d,n), ro=p+n*.003;
    float g2=ball(ro,rr,G,RG);
    vec3 incident=g2<ground(ro,rr)?glassShade(ro+g2*rr,rr):base(ro,rr);
    vec3 tint=mix(vec3(.85,.90,.95),vec3(.98,.99,1.),pow(1.-max(0.,dot(n,-d)),5.));
    return incident*tint;
  }
  return f<SKY?floorShade(o+f*d,d):studio(o,d);
}
void main(){
  vec2 s=(gl_FragCoord.xy-vec2(540.,667.))/1440.;
  vec3 d=normalize(fw*1.235+rt*s.x+up*s.y);
  vec3 c=trace(eye,d);
  c=max(c*.98,0.);
  c=(c*(2.51*c+.03))/(c*(2.43*c+.59)+.14);
  c=pow(clamp(c,0.,1.),vec3(.4545));
  float grain=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))-.5;
  frag=vec4(clamp(c+grain*.013,0.,1.),1.);
}
</script>
<script>
"use strict";
window.DUR=10;
window.READY=false;
const $=id=>document.getElementById(id);
const gl=$("view").getContext("webgl2",{alpha:false,antialias:false,preserveDrawingBuffer:true});
const add=(a,b)=>[a[0]+b[0],a[1]+b[1],a[2]+b[2]];
const sub=(a,b)=>[a[0]-b[0],a[1]-b[1],a[2]-b[2]];
const mul=(a,s)=>[a[0]*s,a[1]*s,a[2]*s];
const dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2];
const cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
const unit=a=>mul(a,1/Math.sqrt(dot(a,a)));
const gy=[0,1,0], gc=[-1.28,.99,.06], radius=.99;
const lamp=[-4.30,5.05,-2.65], ln=unit(sub(gc,lamp));
const lu=unit(cross(ln,gy)), lv=cross(ln,lu);
const clamp=(x,a,b)=>Math.max(a,Math.min(b,x));
function refract(i,n,eta){
  const c=dot(n,i), k=1-eta*eta*(1-c*c);
  return k<0?null:sub(mul(i,eta),mul(n,eta*c+Math.sqrt(k)));
}
function radical(n,b){
  let a=0,f=1/b;
  while(n>0){a+=(n%b)*f;n=Math.floor(n/b);f/=b}
  return a;
}

// Forward trace through both glass interfaces. The texture stores only irradiance
// from rays that land on the floor; it is independent of the viewing camera.
function makeCaustic(){
  const N=352, fields=[new Float32Array(N*N),new Float32Array(N*N),new Float32Array(N*N)];
  const indices=[1.485,1.5,1.52];
  for(let k=1;k<=196;k++){
    const from=add(lamp,add(mul(lu,(radical(k,2)*2-1)*1.22),mul(lv,(radical(k,3)*2-1)*.77)));
    const axis=unit(sub(gc,from)), a=unit(cross(axis,gy)), b=cross(axis,a);
    for(let j=0;j<900;j++){
      const alpha=(j*.618033988749895+radical(k,5))*Math.PI*2;
      const r=radius*Math.sqrt((j+.5)/900);
      const d=unit(add(sub(gc,from),add(mul(a,r*Math.cos(alpha)),mul(b,r*Math.sin(alpha)))));
      const oc=sub(from,gc), v=dot(oc,d), h=v*v-dot(oc,oc)+radius*radius;
      if(h<=0)continue;
      const p=add(from,mul(d,-v-Math.sqrt(h))), n=unit(sub(p,gc));
      const cosI=-dot(d,n);
      const weight=Math.pow(.96-.96*Math.pow(1-cosI,5),2);
      for(let c=0;c<3;c++){
        const inn=refract(d,n,1/indices[c]);
        const e=add(p,mul(inn,-2*dot(sub(p,gc),inn)));
        const out=refract(inn,mul(unit(sub(e,gc)),-1),indices[c]);
        if(!out||out[1]>=-.0001)continue;
        const t=-e[1]/out[1];
        if(t<0)continue;
        const x=(e[0]+t*out[0]+2.9)*N/4.5-.5;
        const y=(e[2]+t*out[2]+1.65)*N/4.35-.5;
        const ix=Math.floor(x), iy=Math.floor(y);
        if(ix<1||iy<1||ix>=N-2||iy>=N-2)continue;
        const u=x-ix,w=y-iy,i=ix+iy*N, f=fields[c];
        f[i]+=weight*(1-u)*(1-w);
        f[i+1]+=weight*u*(1-w);
        f[i+N]+=weight*(1-u)*w;
        f[i+N+1]+=weight*u*w;
      }
    }
  }
  let peak=0;
  for(let c=0;c<3;c++){
    const f=fields[c], tmp=new Float32Array(N*N);
    for(let y=0;y<N;y++)for(let x=2;x<N-2;x++){
      const i=x+y*N;
      tmp[i]=(f[i-2]+4*f[i-1]+6*f[i]+4*f[i+1]+f[i+2])/16;
    }
    for(let i=2*N;i<N*(N-2);i++){
      f[i]=(tmp[i-2*N]+4*tmp[i-N]+6*tmp[i]+4*tmp[i+N]+tmp[i+2*N])/16;
      peak=Math.max(peak,f[i]);
    }
  }
  const data=new Uint8Array(N*N*4), scale=.76/Math.max(peak,1e-6);
  for(let i=0;i<N*N;i++){
    for(let c=0;c<3;c++)data[4*i+c]=Math.round(Math.sqrt(clamp(fields[c][i]*scale,0,1))*255);
    data[4*i+3]=255;
  }
  return {N,data};
}
function compile(type,src){
  const shader=gl.createShader(type);
  gl.shaderSource(shader,src);gl.compileShader(shader);
  if(!gl.getShaderParameter(shader,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(shader));
  return shader;
}
const program=gl.createProgram();
gl.attachShader(program,compile(gl.VERTEX_SHADER,$("vert").textContent));
gl.attachShader(program,compile(gl.FRAGMENT_SHADER,$("frag").textContent));
gl.linkProgram(program);
if(!gl.getProgramParameter(program,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(program));
gl.useProgram(program);
gl.bindVertexArray(gl.createVertexArray());
const loc={};
for(const name of ["lamp","ln","lu","lv","eye","fw","rt","up","photons"])loc[name]=gl.getUniformLocation(program,name);
for(const [key,value] of Object.entries({lamp,ln,lu,lv}))gl.uniform3fv(loc[key],value);
const {N,data}=makeCaustic();
const tex=gl.createTexture();
gl.activeTexture(gl.TEXTURE0);
gl.bindTexture(gl.TEXTURE_2D,tex);
gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA8,N,N,0,gl.RGBA,gl.UNSIGNED_BYTE,data);
gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR);
gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);
gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);
gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);
gl.uniform1i(loc.photons,0);
gl.viewport(0,0,1080,1440);
window.seek=async(t)=>{
  const u=clamp(t/window.DUR,0,1);
  const a=-.20+Math.PI*u;
  const lift=3.76+2.16*Math.pow(Math.sin(Math.PI*u),4);
  const range=8.18-.62*Math.pow(Math.sin(Math.PI*u),2);
  const eye=[range*Math.sin(a),lift,range*Math.cos(a)];
  const fw=unit(sub([-.02,.84,.03],eye));
  const rt=unit(cross(fw,gy)), up=cross(rt,fw);
  for(const [key,value] of Object.entries({eye,fw,rt,up}))gl.uniform3fv(loc[key],value);
  gl.drawArrays(gl.TRIANGLES,0,3);
  gl.flush();
  $("orbitDot").setAttribute("cx",66-42*Math.cos(Math.PI*u));
  $("orbitDot").setAttribute("cy",55-42*Math.sin(Math.PI*u));
  $("fill").style.transform=`scaleX(${u})`;
  $("pip").style.left=`${u*100}%`;
  $("angle").textContent=String(Math.round(u*180)).padStart(3,"0")+"°";
};
(async()=>{
  await document.fonts.ready;
  await window.seek(0);
  window.READY=true;
})();
</script>
</body>
</html>
```