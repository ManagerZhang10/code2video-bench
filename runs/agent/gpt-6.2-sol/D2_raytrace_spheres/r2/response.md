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
body{position:relative;color:#f1efe9;font-family:"PingFang SC","Microsoft YaHei","Noto Sans CJK SC",sans-serif}
canvas{position:absolute;inset:0;width:1080px;height:1440px;display:block}
.veil{position:absolute;inset:0;pointer-events:none;background:linear-gradient(180deg,#090f19 0%,#090f19f5 11%,#090f19b0 24%,#090f192c 34%,transparent 43%,transparent 73%,#090f194a 82%,#090f19 95%),radial-gradient(ellipse at 50% 54%,transparent 39%,#05091059 100%)}
header,footer{position:absolute;left:72px;right:72px}
header{top:58px;padding-top:23px;border-top:1px solid #a4b5c55c}
.kicker{font-size:24px;letter-spacing:3px;color:#bac8d3}
h1{font-size:112px;font-weight:800;letter-spacing:6px;line-height:1.08;margin:27px 0 16px}
.sub{font-size:34px;letter-spacing:4px;color:#cbd5df}
.sub b{color:#ff6d64}
.mono{font-family:ui-monospace,"SFMono-Regular",Consolas,monospace}
.orbit{position:absolute;right:0;top:42px;width:138px;text-align:center;color:#abbcca;font-size:13px;letter-spacing:2px}
.orbit svg{display:block;margin:0 auto 4px}
.bracket{position:absolute;top:462px;bottom:269px;width:14px;border-block:1px solid #b0c6d25c;pointer-events:none}
.bracket.left{left:35px;border-left:1px solid #b0c6d24d}
.bracket.right{right:35px;border-right:1px solid #b0c6d24d}
.bracket::after{content:"";position:absolute;top:50%;width:8px;border-top:1px solid #b0c6d26b}
.bracket.right::after{right:0}
footer{bottom:54px}
.legend{display:grid;grid-template-columns:repeat(3,1fr);gap:28px;margin-bottom:36px}
.cell{border-top:1px solid #a4b5c55c;padding-top:15px}
.name{display:flex;gap:12px;align-items:center;font-size:22px;letter-spacing:2px;white-space:nowrap}
.key{display:inline-block;width:8px;height:8px;border-radius:50%;background:var(--accent);box-shadow:0 0 12px var(--accent)}
.en{font-size:13px;color:#a6b6c4;letter-spacing:1.5px;margin:8px 0 0 20px}
.timeline{display:flex;align-items:center;gap:19px;color:#bdcbd5;font-size:14px;letter-spacing:1.4px}
.track{position:relative;height:1px;background:#455461;flex:1}
.track:before{position:absolute;left:50%;top:-3px;content:"";height:7px;border-left:1px solid #8e9aa5}
#fill{position:absolute;inset:0;background:#ff7368;transform-origin:left;transform:scaleX(0)}
#pip{position:absolute;top:-3px;width:7px;height:7px;background:#ff7368;border-radius:50%;transform:translateX(-50%)}
#angle{width:5ch;text-align:right;font-variant-numeric:tabular-nums}
</style>
</head>
<body>
<canvas id="view" width="1080" height="1440"></canvas>
<div class="veil"></div>
<header>
  <div class="kicker">11 — 测试 · 光学渲染</div>
  <h1>光线追踪</h1>
  <div class="sub">反射、折射与<b>焦散</b></div>
  <div class="orbit mono" aria-hidden="true">
    <svg viewBox="0 0 132 114" width="132" height="114">
      <circle cx="66" cy="55" r="42" fill="none" stroke="#8fa6b7" stroke-opacity=".34" stroke-dasharray="2 5"/>
      <path id="arc" fill="none" stroke="#9ab1c1" stroke-opacity=".72"/>
      <path d="M39 55h54M66 31v48" fill="none" stroke="#9ab1c1" stroke-opacity=".32"/>
      <circle cx="56" cy="55" r="6" fill="none" stroke="#9bdfe6"/>
      <circle cx="76" cy="55" r="6" fill="#dbe4eb"/>
      <circle id="orbitDot" r="4" fill="#ff7368"/>
    </svg>
    180° ORBIT
  </div>
</header>
<div class="bracket left"></div><div class="bracket right"></div>
<footer>
  <div class="legend">
    <div class="cell" style="--accent:#9bdfe6"><div class="name"><i class="key"></i>玻璃 · 折射倒像</div><div class="en mono">GLASS / IOR 1.50</div></div>
    <div class="cell" style="--accent:#dce6ef"><div class="name"><i class="key"></i>金属 · 镜面反射</div><div class="en mono">METAL / SPECULAR</div></div>
    <div class="cell" style="--accent:#ffc386"><div class="name"><i class="key"></i>地面 · 透射焦散</div><div class="en mono">FLOOR / CAUSTIC</div></div>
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
uniform vec3 eye, fw, rt, up, G, M;
uniform vec3 lamp, lu, lv, ln;
uniform sampler2D photons;
const float INF=1e5;
const float RG=.99, RM=.96;
const vec3 warm=vec3(1.,.87,.71);
const vec3 cool=vec3(.18,.30,.47);
const vec2 texMin=vec2(-5.,-2.2), texSize=vec2(7.1,5.8);

float ball(vec3 o,vec3 d,vec3 c,float r){
  vec3 q=o-c;
  float b=dot(q,d), h=b*b-dot(q,q)+r*r;
  if(h<0.)return INF;
  float t=-b-sqrt(h);
  return t>.0008?t:INF;
}
float ground(vec3 o,vec3 d){
  float t=-o.y/min(-.00001,d.y);
  return d.y<-.00001&&t>.0003?t:INF;
}
float rect(vec2 p,vec2 e,float blur){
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
      float a=rect(q,vec2(1.22,.82),.013);
      if(a>.001){
        float face=rect(q,vec2(1.17,.77),.021);
        float diffuser=1.-.16*dot(q,q);
        return mix(vec3(.051,.057,.062),vec3(6.9,5.8,4.65)*diffuser,face)*a;
      }
    }
  }
  float da=max(dot(d.xz,d.xz),.0001);
  float b=dot(o.xz,d.xz);
  float h=max(b*b-da*(dot(o.xz,o.xz)-122.),0.);
  vec3 w=o+d*clamp((-b+sqrt(h))/da,0.,65.);
  float a=atan(w.z,w.x);
  float band=fract(a*.63661977+.18);
  float high=clamp(d.y*.74+.46,0.,1.);
  vec3 c=mix(vec3(.035,.053,.079),vec3(.121,.187,.30),high)+.085*vec3(.55,.78,1.)*exp(-abs(w.y-2.25)*.26);
  float y=w.y;
  float glazing=rect(vec2(band-.40,(y-2.65)*.067),vec2(.282,.133),.005);
  vec3 panes=mix(vec3(.17,.36,.49),vec3(.45,.73,.81),smoothstep(.8,4.2,y));
  panes*=.79+.21*sin(floor(band*12.)*2.4+a);
  c=mix(c,panes,glazing*.91);
  float ribs=(1.-smoothstep(.022,.062,abs(fract((band-.12)*9.)-.5)))*glazing;
  c=mix(c,vec3(.023,.052,.077),ribs*.97);
  float rail=rect(vec2(band-.40,(y-1.32)*.11),vec2(.284,.011),.004);
  c=mix(c,vec3(.04,.075,.105),rail);
  float beam=rect(vec2(band-.40,(y-4.58)*.1),vec2(.282,.012),.006);
  c+=vec3(.49,.69,.78)*beam;
  float amber=rect(vec2(band-.797,(y-2.01)*.10),vec2(.046,.166),.005);
  c=mix(c,vec3(.63,.318,.132),amber*.84);
  float trim=rect(vec2(band-.862,(y-2.43)*.10),vec2(.008,.212),.004);
  c+=vec3(.67,.44,.24)*trim;
  float upper=exp(-pow((d.y-.68)*3.7,2.))*exp(-pow((sin(a-.6)+.18)*2.,2.));
  return c+vec3(.102,.151,.22)*upper;
}

const vec2 taps[12]=vec2[12](
  vec2(-.84,-.77),vec2(-.27,-.82),vec2(.22,-.69),vec2(.83,-.80),
  vec2(-.79,-.04),vec2(-.22,.09),vec2(.31,-.13),vec2(.72,.16),
  vec2(-.74,.75),vec2(-.29,.64),vec2(.24,.84),vec2(.86,.67)
);
float visibility(vec3 p){
  float result=0.;
  for(int i=0;i<12;i++){
    vec3 v=lamp+lu*(1.17*taps[i].x)+lv*(.77*taps[i].y)-p;
    float len=length(v);
    vec3 d=v/len, q=p-M;
    float b=dot(q,d), s2=max(dot(q,q)-b*b,0.);
    float metal=(b<0.&&-b<len)?smoothstep(.84,1.01,s2):1.;
    q=p-G;
    b=dot(q,d);s2=max(dot(q,q)-b*b,0.);
    float glass=(b<0.&&-b<len)?mix(.31,1.,smoothstep(.43,1.04,s2)):1.;
    result+=metal*glass;
  }
  return result/12.;
}

vec3 floorShade(vec3 p,vec3 d){
  vec2 q=p.xz/1.03, f=fract(q);
  float ck=mod(floor(q.x)+floor(q.y),2.);
  float farD=length(p.xz);
  float aa=clamp(.003+farD*.0019,.003,.15);
  vec2 edge=min(f,1.-f);
  float seam=min(edge.x,edge.y);
  ck=mix(.5,ck,smoothstep(0.,aa,seam));
  vec3 al=mix(vec3(.031,.050,.073),vec3(.59,.64,.64),ck);
  al*=.89+.11*smoothstep(0.,.018,seam);
  al*=1.+.019*sin(p.x*84.+sin(p.z*116.))*sin(p.z*97.)*exp(-.12*farD);
  vec3 toL=lamp-p;
  float attenuation=clamp(73./dot(toL,toL),0.,1.52);
  float diffuse=max(normalize(toL).y,0.);
  float vis=farD<13.?visibility(p):1.;
  float dg=length(p.xz-G.xz), dm=length(p.xz-M.xz);
  float ag=smoothstep(.10,1.15,dg), am=smoothstep(.12,1.18,dm);
  vec3 c=al*(cool*(.30+.70*ag*am)+warm*(1.04*attenuation*diffuse*vis));
  vec2 uv=(p.xz-texMin)/texSize;
  if(all(greaterThan(uv,vec2(0.)))&&all(lessThan(uv,vec2(1.)))){
    vec3 ca=texture(photons,uv).rgb;
    c+=ca*ca*3.9*vec3(1.,.77,.52)*(.43+.85*sqrt(al));
  }
  c+=vec3(.029,.044,.066)*(.24+.76*pow(1.-abs(d.y),4.))*smoothstep(.16,1.65,min(dg,dm));
  float mist=1.-exp(-.0045*farD*farD);
  return mix(c,vec3(.058,.088,.129),mist);
}
vec3 base(vec3 o,vec3 d){
  float f=ground(o,d);
  return f<INF?floorShade(o+f*d,d):studio(o,d);
}
vec3 behindGlass(vec3 o,vec3 d){
  float f=ground(o,d), m=ball(o,d,M,RM);
  if(m<f){
    vec3 p=o+m*d,n=normalize(p-M);
    return base(p+n*.003,reflect(d,n))*vec3(.90,.94,.99);
  }
  return f<INF?floorShade(o+f*d,d):studio(o,d);
}
vec3 glassShade(vec3 p,vec3 d){
  vec3 n=normalize(p-G);
  float cosI=clamp(dot(n,-d),0.,1.);
  float fr=.04+.96*pow(1.-cosI,5.);
  vec3 inside=refract(d,n,1./1.5);
  float chord=max(.001,-2.*dot(p-G,inside));
  vec3 exitP=p+inside*chord;
  vec3 exitN=normalize(exitP-G);
  vec3 outD=refract(inside,-exitN,1.5);
  vec3 gloss=behindGlass(p+n*.003,reflect(d,n));
  if(dot(outD,outD)<.01)return gloss;
  vec3 through=behindGlass(exitP+outD*.003,outD);
  through*=exp(-chord*vec3(.129,.035,.020));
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
    vec3 tint=mix(vec3(.84,.90,.96),vec3(.99,.995,1.),pow(1.-max(0.,dot(n,-d)),5.));
    return incident*tint;
  }
  return f<INF?floorShade(o+f*d,d):studio(o,d);
}
void main(){
  vec2 s=(gl_FragCoord.xy-vec2(540.,680.))/1440.;
  vec3 d=normalize(fw*1.165+rt*s.x+up*s.y);
  vec3 c=max(trace(eye,d),0.);
  c=(c*(2.51*c+.03))/(c*(2.43*c+.59)+.14);
  c=pow(clamp(c,0.,1.),vec3(.4545));
  float grain=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))-.5;
  frag=vec4(clamp(c+grain*.012,0.,1.),1.);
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
const gy=[0,1,0], G=[-1.42,.99,.08], M=[1.40,.96,-.18], radius=.99;
const lamp=[-5.25,5.1,-5.25], ln=unit(sub(G,lamp));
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
function makeCaustic(){
  const N=384, fields=[new Float32Array(N*N),new Float32Array(N*N),new Float32Array(N*N)];
  const indices=[1.486,1.5,1.519], per=960;
  for(let k=1;k<=210;k++){
    const from=add(lamp,add(mul(lu,(radical(k,2)*2-1)*1.17),mul(lv,(radical(k,3)*2-1)*.77)));
    const oc=sub(from,G), sq=dot(oc,oc), axis=unit(mul(oc,-1));
    const a=unit(cross(axis,gy)), b=cross(axis,a);
    const apparentRadius=radius/Math.sqrt(1-radius*radius/sq);
    const phase=radical(k,5);
    for(let j=0;j<per;j++){
      const alpha=(j*.618033988749895+phase)*Math.PI*2;
      const r=apparentRadius*Math.sqrt((j+.5)/per);
      const d=unit(add(mul(oc,-1),add(mul(a,r*Math.cos(alpha)),mul(b,r*Math.sin(alpha)))));
      const v=dot(oc,d), h=v*v-sq+radius*radius;
      if(h<=0)continue;
      const p=add(from,mul(d,-v-Math.sqrt(h))), n=unit(sub(p,G));
      const cosI=clamp(-dot(d,n),0,1);
      const weight=Math.pow(.96-.96*Math.pow(1-cosI,5),2);
      for(let c=0;c<3;c++){
        const inn=refract(d,n,1/indices[c]);
        const e=add(p,mul(inn,-2*dot(sub(p,G),inn)));
        const out=refract(inn,mul(unit(sub(e,G)),-1),indices[c]);
        if(!out||out[1]>=-.0001)continue;
        const t=-e[1]/out[1];
        if(t<0)continue;
        const x=(e[0]+t*out[0]+5)*N/7.1-.5, y=(e[2]+t*out[2]+2.2)*N/5.8-.5;
        const ix=Math.floor(x), iy=Math.floor(y);
        if(ix<2||iy<2||ix>=N-3||iy>=N-3)continue;
        const u=x-ix,w=y-iy,i=ix+iy*N, f=fields[c];
        f[i]+=weight*(1-u)*(1-w);
        f[i+1]+=weight*u*(1-w);
        f[i+N]+=weight*(1-u)*w;
        f[i+N+1]+=weight*u*w;
      }
    }
  }
  let peak=0;
  for(const f of fields){
    const tmp=new Float32Array(N*N);
    for(let y=0;y<N;y++)for(let x=2;x<N-2;x++){
      const i=x+y*N;
      tmp[i]=(f[i-2]+4*f[i-1]+6*f[i]+4*f[i+1]+f[i+2])/16;
    }
    for(let y=2;y<N-2;y++)for(let x=2;x<N-2;x++){
      const i=x+y*N;
      f[i]=(tmp[i-2*N]+4*tmp[i-N]+6*tmp[i]+4*tmp[i+N]+tmp[i+2*N])/16;
      peak=Math.max(peak,f[i]);
    }
  }
  const data=new Uint8Array(N*N*4), scale=.79/Math.max(peak,1e-6);
  for(let i=0;i<N*N;i++){
    for(let c=0;c<3;c++)data[4*i+c]=Math.round(Math.sqrt(clamp(fields[c][i]*scale,0,1))*255);
    data[4*i+3]=255;
  }
  return {N,data};
}
function compile(type,src){
  const shader=gl.createShader(type);
  gl.shaderSource(shader,src);
  gl.compileShader(shader);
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
for(const name of ["G","M","lamp","ln","lu","lv","eye","fw","rt","up","photons"])loc[name]=gl.getUniformLocation(program,name);
for(const [key,value] of Object.entries({G,M,lamp,ln,lu,lv}))gl.uniform3fv(loc[key],value);
const {N,data}=makeCaustic(), tex=gl.createTexture();
gl.activeTexture(gl.TEXTURE0);
gl.bindTexture(gl.TEXTURE_2D,tex);
gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA8,N,N,0,gl.RGBA,gl.UNSIGNED_BYTE,data);
gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR);
gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);
gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);
gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);
gl.uniform1i(loc.photons,0);
gl.viewport(0,0,1080,1440);
const start=-.23, conjunction=Math.atan2(M[0]-G[0],M[2]-G[2]);
const orbitPoint=a=>[66+42*Math.sin(a),55+42*Math.cos(a)];
const startPt=orbitPoint(start), endPt=orbitPoint(start+Math.PI);
$("arc").setAttribute("d",`M${startPt.join(" ")} A42 42 0 0 0 ${endPt.join(" ")}`);
window.seek=async(t)=>{
  const u=clamp(t/window.DUR,0,1), a=start+Math.PI*u;
  // Lift the camera over the conjunction so the near sphere doesn't eclipse the far one.
  const elevation=.356+.586*Math.exp(-Math.pow((a-conjunction)/.69,2));
  const target=[-.025,.77,-.03], distance=8.72;
  const horizontal=distance*Math.cos(elevation);
  const eye=add(target,[horizontal*Math.sin(a),distance*Math.sin(elevation),horizontal*Math.cos(a)]);
  const fw=unit(sub(target,eye)), rt=unit(cross(fw,gy)), up=cross(rt,fw);
  for(const [key,value] of Object.entries({eye,fw,rt,up}))gl.uniform3fv(loc[key],value);
  gl.drawArrays(gl.TRIANGLES,0,3);
  gl.flush();
  const [x,y]=orbitPoint(a);
  $("orbitDot").setAttribute("cx",x);
  $("orbitDot").setAttribute("cy",y);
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