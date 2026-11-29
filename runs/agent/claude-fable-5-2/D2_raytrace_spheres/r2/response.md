改动：调整环绕起止角度（70°→-110°）并在两球连线附近抬高镜头，减少玻璃球对金属球的遮挡；金属球改为暖色铬以便与玻璃球区分；压低环境光让软阴影更清晰。

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>11 — 光线追踪</title>
<style>
  html,body{margin:0;padding:0;width:1080px;height:1440px;overflow:hidden;background:#0a1020;}
  #stage{position:relative;width:1080px;height:1440px;overflow:hidden;
    font-family:"PingFang SC","Hiragino Sans GB","Noto Sans CJK SC","Noto Sans SC","Source Han Sans SC","Microsoft YaHei",sans-serif;}
  canvas{position:absolute;left:0;top:0;width:1080px;height:1440px;display:block;}
  #shade{position:absolute;left:0;top:0;width:1080px;height:420px;
    background:linear-gradient(180deg,rgba(4,8,20,.62) 0%,rgba(4,8,20,.28) 55%,rgba(4,8,20,0) 100%);}
  #hud{position:absolute;left:64px;top:60px;color:#fff;text-shadow:0 2px 14px rgba(0,0,0,.55);}
  #tag{font-size:26px;letter-spacing:3px;opacity:.82;font-weight:500;}
  #title{font-size:112px;font-weight:800;letter-spacing:6px;line-height:1.18;margin-top:14px;}
  #sub{font-size:40px;font-weight:500;letter-spacing:4px;margin-top:10px;opacity:.96;}
  #sub b{color:#ff3b30;font-weight:800;}
  #chips{position:absolute;left:64px;right:64px;bottom:74px;display:flex;gap:18px;}
  .chip{flex:1;text-align:center;font-size:27px;letter-spacing:2px;color:#fff;padding:16px 0;
    border:2px solid rgba(255,255,255,.35);border-radius:10px;background:rgba(6,10,22,.45);}
  #bar{position:absolute;left:64px;right:64px;bottom:46px;height:4px;background:rgba(255,255,255,.2);border-radius:2px;}
  #barIn{height:100%;width:0;background:#ff3b30;border-radius:2px;}
</style>
</head>
<body>
<div id="stage">
  <canvas id="c" width="1080" height="1440"></canvas>
  <div id="shade"></div>
  <div id="hud">
    <div id="tag">11 — 测试 · 光学渲染</div>
    <div id="title">光线追踪</div>
    <div id="sub">反射、折射与<b>焦散</b></div>
  </div>
  <div id="chips">
    <div class="chip">镜面反射</div>
    <div class="chip">折射倒像</div>
    <div class="chip">焦散亮斑</div>
    <div class="chip">软阴影</div>
  </div>
  <div id="bar"><div id="barIn"></div></div>
</div>

<script>
(function(){
'use strict';
window.DUR = 10;
window.READY = false;

const VS = `#version 300 es
in vec2 aPos;
void main(){ gl_Position = vec4(aPos,0.0,1.0); }`;

const FS = `#version 300 es
precision highp float;
precision highp int;
uniform vec2 uRes;
uniform vec3 uCam;
uniform vec3 uTar;
out vec4 outColor;

const float PI = 3.14159265;
const vec3  GC = vec3(-1.3,1.0,0.3);   // glass sphere
const float GR = 1.0;
const vec3  MC = vec3(1.3,1.0,-0.2);   // metal sphere
const float MR = 1.0;
const vec3  LP = vec3(-3.0,6.0,-4.0);  // area light centre (faces down)
const vec2  LH = vec2(1.3,1.3);        // half size
const vec3  LE = vec3(36.0,33.0,29.0); // emission
const vec4  S1 = vec4(0.3,0.45,-2.7,0.45);  // red
const vec4  S2 = vec4(3.2,0.5,1.5,0.5);     // blue
const vec4  S3 = vec4(-3.3,0.4,1.6,0.4);    // yellow
const vec3  MF0 = vec3(0.95,0.80,0.58);     // warm chrome
const float EPS = 2e-3;

float ign(vec2 p){ return fract(52.9829189*fract(dot(p,vec2(0.06711056,0.00583715)))); }

vec3 sky(vec3 rd){
  float y = max(rd.y,0.0);
  vec3 hor = vec3(1.0,0.74,0.52)*0.95;
  vec3 zen = vec3(0.05,0.10,0.28);
  vec3 c = mix(hor,zen,pow(y,0.42));
  vec3 sd = normalize(vec3(0.6,0.10,-0.8));
  float g = max(dot(rd,sd),0.0);
  c += vec3(1.0,0.55,0.25)*(0.55*pow(g,6.0)+0.9*pow(g,60.0));
  vec3 sd2 = normalize(vec3(-0.7,0.25,0.65));
  c += vec3(0.20,0.30,0.55)*0.35*pow(max(dot(rd,sd2),0.0),4.0);
  return c;
}

float sph(vec3 ro, vec3 rd, vec3 c, float r){
  vec3 oc = ro-c;
  float b = dot(oc,rd);
  float cc = dot(oc,oc)-r*r;
  float h = b*b-cc;
  if(h<0.0) return -1.0;
  h = sqrt(h);
  float t = -b-h;
  if(t<1e-3) t = -b+h;
  return t<1e-3 ? -1.0 : t;
}

// ids: 0 none, 1 ground, 2 glass, 3 metal, 4 light, 5/6/7 small spheres
int scene(vec3 ro, vec3 rd, out float t, out vec3 n){
  t = 1e9; int id = 0; n = vec3(0.0,1.0,0.0);
  vec3 c = vec3(0.0); float r = 1.0; float tt;
  if(rd.y<0.0){ tt = -ro.y/rd.y; if(tt>1e-3){ t=tt; id=1; } }
  tt = sph(ro,rd,GC,GR); if(tt>0.0 && tt<t){ t=tt; id=2; c=GC; r=GR; }
  tt = sph(ro,rd,MC,MR); if(tt>0.0 && tt<t){ t=tt; id=3; c=MC; r=MR; }
  tt = sph(ro,rd,S1.xyz,S1.w); if(tt>0.0 && tt<t){ t=tt; id=5; c=S1.xyz; r=S1.w; }
  tt = sph(ro,rd,S2.xyz,S2.w); if(tt>0.0 && tt<t){ t=tt; id=6; c=S2.xyz; r=S2.w; }
  tt = sph(ro,rd,S3.xyz,S3.w); if(tt>0.0 && tt<t){ t=tt; id=7; c=S3.xyz; r=S3.w; }
  if(rd.y>0.0){
    tt = (LP.y-ro.y)/rd.y;
    if(tt>1e-3 && tt<t){
      vec3 p = ro+rd*tt;
      if(abs(p.x-LP.x)<LH.x && abs(p.z-LP.z)<LH.y){ t=tt; id=4; n=vec3(0.0,-1.0,0.0); return id; }
    }
  }
  if(id>=2) n = (ro+rd*t-c)/r;
  return id;
}

vec3 albedo(int id, vec3 p, float dist){
  if(id==1){
    float c = mod(floor(p.x)+floor(p.z),2.0);
    vec3 dk = vec3(0.06,0.07,0.09), lt = vec3(0.85,0.84,0.80);
    float k = exp(-0.0012*dist*dist);
    return mix((dk+lt)*0.5, mix(dk,lt,c), k);
  }
  if(id==5) return vec3(0.85,0.10,0.08);
  if(id==6) return vec3(0.10,0.30,0.85);
  return vec3(0.92,0.70,0.08);
}

float shadowT(vec3 ro, vec3 rd, float md){
  float t;
  t = sph(ro,rd,MC,MR); if(t>0.0 && t<md) return 0.0;
  t = sph(ro,rd,S1.xyz,S1.w); if(t>0.0 && t<md) return 0.0;
  t = sph(ro,rd,S2.xyz,S2.w); if(t>0.0 && t<md) return 0.0;
  t = sph(ro,rd,S3.xyz,S3.w); if(t>0.0 && t<md) return 0.0;
  t = sph(ro,rd,GC,GR); if(t>0.0 && t<md) return 0.12;
  return 1.0;
}

float occ(vec3 p, vec3 n, vec3 c, float r){
  vec3 d = c-p; float l = length(d);
  return max(dot(n,d/l),0.0)*r*r/(l*l);
}

// analytic ball-lens caustic (per-channel IOR -> slight dispersion)
vec3 caustic(vec3 P){
  vec3 a = normalize(GC-LP);
  float d = length(GC-LP);
  vec3 v = P-GC;
  float z = dot(v,a);
  if(z<0.0) return vec3(0.0);
  float rho = length(v-a*z);
  vec3 n3 = vec3(1.47,1.50,1.54);
  vec3 f = n3*GR/(2.0*(n3-1.0));
  vec3 sp = 1.0/(1.0/f-1.0/d);
  vec3 r = GR*abs(1.0-z/sp)+0.05+0.05*z;
  vec3 gain = min(GR*GR/(r*r),vec3(8.0));
  vec3 q = rho/r;
  vec3 prof = exp(-2.2*q*q) + 0.25*exp(-9.0*(q-0.95)*(q-0.95));
  return 1.0*gain*prof;
}

vec3 shade(vec3 p, vec3 n, vec3 alb, int ns, vec2 seed){
  float ao = 1.0;
  ao -= 0.55*occ(p,n,GC,GR);
  ao -= occ(p,n,MC,MR);
  ao -= occ(p,n,S1.xyz,S1.w);
  ao -= occ(p,n,S2.xyz,S2.w);
  ao -= occ(p,n,S3.xyz,S3.w);
  ao = clamp(ao,0.0,1.0);
  vec3 ambL = 0.72*mix(vec3(0.30,0.24,0.20),vec3(0.18,0.23,0.36),0.5+0.5*n.y);
  vec3 col = alb*ambL*ao;

  int g = ns>=9 ? 3 : (ns>=4 ? 2 : 1);
  float j1 = ign(seed), j2 = ign(seed.yx+vec2(5.3,91.7));
  float A = 4.0*LH.x*LH.y;
  vec3 po = p+n*EPS;
  float sum = 0.0;
  for(int i=0;i<9;i++){
    if(i>=ns) break;
    vec2 jit = fract(vec2(j1,j2)+float(i)*vec2(0.754877,0.569840));
    if(g==1) jit = vec2(0.5);
    vec2 u = (vec2(float(i%g),float(i/g))+jit)/float(g);
    vec3 S = LP+vec3((u.x-0.5)*2.0*LH.x,0.0,(u.y-0.5)*2.0*LH.y);
    vec3 w = S-po; float d2 = dot(w,w); float d = sqrt(d2); w /= d;
    float G = max(dot(n,w),0.0)*max(w.y,0.0)/d2;
    if(G>0.0) sum += G*shadowT(po,w,d-0.01);
  }
  sum /= float(ns);
  col += alb/PI*LE*A*sum;

  if(n.y>0.99 && p.y<0.01){
    vec3 w = LP-p; float d2 = dot(w,w); w /= sqrt(d2);
    float G = max(w.y,0.0)*max(w.y,0.0)/d2;
    // caustic light is blocked by the metal ball if it stands in the way
    float vis = 1.0;
    float tm = sph(po,w,MC,MR); if(tm>0.0) vis = 0.0;
    col += alb/PI*LE*A*G*caustic(p)*vis;
  }
  return col;
}

vec3 fogged(vec3 c, vec3 rd, float dist){
  vec3 h = sky(normalize(vec3(rd.x,0.0,rd.z)));
  return mix(c,h,1.0-exp(-dist*dist/2200.0));
}

// cheapest: one hit, single shadow sample
vec3 flatShade(vec3 ro, vec3 rd, vec2 seed){
  float t; vec3 n; int id = scene(ro,rd,t,n);
  if(id==0) return sky(rd);
  if(id==4) return LE;
  if(id==2 || id==3) return 0.7*sky(reflect(rd,n));
  vec3 p = ro+rd*t;
  vec3 c = shade(p,n,albedo(id,p,t),1,seed);
  if(id==1) c = fogged(c,rd,t);
  return c;
}

// secondary (glass Fresnel reflection)
vec3 shadeSimple(vec3 ro, vec3 rd, vec2 seed){
  float t; vec3 n; int id = scene(ro,rd,t,n);
  if(id==0) return sky(rd);
  if(id==4) return LE;
  if(id==2) return sky(rd);
  vec3 p = ro+rd*t;
  if(id==3){
    vec3 F0 = MF0;
    float cs = clamp(-dot(rd,n),0.0,1.0);
    vec3 F = F0+(1.0-F0)*pow(1.0-cs,5.0);
    return F*flatShade(p+n*EPS,reflect(rd,n),seed);
  }
  vec3 c = shade(p,n,albedo(id,p,t),4,seed);
  if(id==1) c = fogged(c,rd,t);
  return c;
}

vec3 trace(vec3 ro, vec3 rd, vec2 seed){
  vec3 col = vec3(0.0), thr = vec3(1.0);
  float dist = 0.0;
  for(int b=0;b<6;b++){
    float t; vec3 n; int id = scene(ro,rd,t,n);
    if(id==0){ return col+thr*sky(rd); }
    if(id==4){ return col+thr*LE; }
    vec3 p = ro+rd*t; dist += t;
    if(id==2){
      // glass: Fresnel reflection + refraction through the whole sphere
      float cs = clamp(-dot(rd,n),0.0,1.0);
      float F = 0.04+0.96*pow(1.0-cs,5.0);
      col += thr*F*shadeSimple(p+n*EPS,reflect(rd,n),seed+vec2(3.7,1.9));
      vec3 rin = refract(rd,n,1.0/1.5);
      float chord = 2.0*GR*max(dot(rin,-n),0.0);
      vec3 p2 = p+rin*chord;
      vec3 n2 = (p2-GC)/GR;
      vec3 rout = refract(rin,-n2,1.5);
      if(dot(rout,rout)<1e-6) rout = reflect(rin,-n2);
      thr *= (1.0-F)*(1.0-F)*vec3(0.96,0.985,0.975);
      dist += chord;
      ro = p2+n2*EPS; rd = normalize(rout);
      continue;
    }
    if(id==3){
      // mirror metal
      vec3 F0 = MF0;
      float cs = clamp(-dot(rd,n),0.0,1.0);
      thr *= F0+(1.0-F0)*pow(1.0-cs,5.0);
      ro = p+n*EPS; rd = reflect(rd,n);
      continue;
    }
    vec3 c = shade(p,n,albedo(id,p,dist),9,seed);
    if(id==1) c = fogged(c,rd,dist);
    return col+thr*c;
  }
  return col+thr*sky(rd);
}

vec3 aces(vec3 x){
  return clamp((x*(2.51*x+0.03))/(x*(2.43*x+0.59)+0.14),0.0,1.0);
}

void main(){
  vec3 fw = normalize(uTar-uCam);
  vec3 rt = normalize(cross(fw,vec3(0.0,1.0,0.0)));
  vec3 up = cross(rt,fw);
  float tanH = 0.55;
  float asp = uRes.x/uRes.y;
  vec3 acc = vec3(0.0);
  for(int s=0;s<4;s++){
    vec2 off;
    if(s==0) off = vec2(0.125,0.375);
    else if(s==1) off = vec2(-0.375,0.125);
    else if(s==2) off = vec2(0.375,-0.125);
    else off = vec2(-0.125,-0.375);
    vec2 uv = ((gl_FragCoord.xy+off)/uRes)*2.0-1.0;
    vec3 rd = normalize(fw+rt*uv.x*asp*tanH+up*uv.y*tanH);
    vec2 seed = gl_FragCoord.xy+float(s)*vec2(13.1,7.7);
    acc += min(trace(uCam,rd,seed),vec3(12.0));
  }
  vec3 c = acc*0.25;
  vec2 q = gl_FragCoord.xy/uRes-0.5;
  c *= 1.0-0.35*dot(q,q);
  c = aces(c*0.95);
  c = pow(c,vec3(1.0/2.2));
  outColor = vec4(c,1.0);
}`;

const canvas = document.getElementById('c');
const gl = canvas.getContext('webgl2',{antialias:false,preserveDrawingBuffer:true,alpha:false,powerPreference:'high-performance'});
let prog=null, uRes, uCam, uTar;

function sh(type,src){
  const s = gl.createShader(type);
  gl.shaderSource(s,src); gl.compileShader(s);
  if(!gl.getShaderParameter(s,gl.COMPILE_STATUS)) console.error(gl.getShaderInfoLog(s));
  return s;
}
if(gl){
  prog = gl.createProgram();
  gl.attachShader(prog,sh(gl.VERTEX_SHADER,VS));
  gl.attachShader(prog,sh(gl.FRAGMENT_SHADER,FS));
  gl.bindAttribLocation(prog,0,'aPos');
  gl.linkProgram(prog);
  if(!gl.getProgramParameter(prog,gl.LINK_STATUS)) console.error(gl.getProgramInfoLog(prog));
  gl.useProgram(prog);
  const buf = gl.createBuffer();
  gl.bindBuffer(gl.ARRAY_BUFFER,buf);
  gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),gl.STATIC_DRAW);
  gl.enableVertexAttribArray(0);
  gl.vertexAttribPointer(0,2,gl.FLOAT,false,0,0);
  uRes = gl.getUniformLocation(prog,'uRes');
  uCam = gl.getUniformLocation(prog,'uCam');
  uTar = gl.getUniformLocation(prog,'uTar');
  gl.viewport(0,0,1080,1440);
}

const chips = Array.from(document.querySelectorAll('.chip'));
const barIn = document.getElementById('barIn');

function render(t){
  t = Math.max(0,Math.min(window.DUR,t));
  const u = t/window.DUR;
  // slow half orbit: 70deg -> -110deg (180deg total), gentle ease
  const sm = u*u*(3-2*u);
  const s = u*0.55+sm*0.45;
  const th = (70-180*s)*Math.PI/180;
  const R = 8.3;
  const tar = [0,1.4,0.1];
  // raise the camera while passing the line through both spheres (s≈0.83)
  const bump = Math.exp(-Math.pow((s-0.83)/0.16,2));
  const camY = 3.2+0.35*Math.sin(u*Math.PI)+1.9*bump;
  const cam = [tar[0]+R*Math.sin(th), camY, tar[2]+R*Math.cos(th)];
  if(gl && prog){
    gl.useProgram(prog);
    gl.uniform2f(uRes,1080,1440);
    gl.uniform3f(uCam,cam[0],cam[1],cam[2]);
    gl.uniform3f(uTar,tar[0],tar[1],tar[2]);
    gl.drawArrays(gl.TRIANGLES,0,3);
    gl.finish();
  }
  // overlay (pure function of t)
  const seg = Math.min(3,Math.floor(u*4));
  for(let i=0;i<4;i++){
    const on = i===seg;
    chips[i].style.borderColor = on ? '#ff3b30' : 'rgba(255,255,255,.35)';
    chips[i].style.background = on ? 'rgba(255,59,48,.9)' : 'rgba(6,10,22,.45)';
    chips[i].style.opacity = on ? '1' : '.78';
  }
  barIn.style.width = (u*100).toFixed(3)+'%';
}

window.seek = async (t) => { render(+t||0); };

(async function init(){
  try{ if(document.fonts && document.fonts.ready) await document.fonts.ready; }catch(e){}
  render(0);
  window.READY = true;
})();
})();
</script>
</body>
</html>
```