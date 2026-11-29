改动：降低并略拉远镜头，让玻璃球透出倒置的地平线和彩色背景；透过玻璃看到的地面减轻阴影遮蔽，倒像更清楚；软阴影和焦散加强。

```html
<!DOCTYPE html>
<html lang="zh">
<head>
<meta charset="utf-8">
<title>光线追踪</title>
<style>
  html,body{margin:0;padding:0;width:1080px;height:1440px;overflow:hidden;background:#000;}
  #wrap{position:relative;width:1080px;height:1440px;overflow:hidden;}
  canvas{position:absolute;left:0;top:0;width:1080px;height:1440px;display:block;}
  #shade{position:absolute;left:0;top:0;width:1080px;height:440px;
    background:linear-gradient(to bottom,rgba(6,8,14,0.82),rgba(6,8,14,0.0));pointer-events:none;}
  #hud{position:absolute;left:64px;top:56px;color:#fff;
    font-family:"PingFang SC","Noto Sans CJK SC","Microsoft YaHei","Source Han Sans SC","Helvetica Neue",Arial,sans-serif;}
  #tag{font-size:28px;letter-spacing:3px;opacity:0.85;}
  #title{font-size:112px;font-weight:800;margin-top:22px;letter-spacing:6px;text-shadow:0 4px 24px rgba(0,0,0,0.5);}
  #sub{font-size:46px;margin-top:14px;letter-spacing:3px;opacity:0.95;text-shadow:0 2px 12px rgba(0,0,0,0.6);}
  #sub b{color:#ff3b3b;font-weight:800;}
</style>
</head>
<body>
<div id="wrap">
  <canvas id="c" width="1080" height="1440"></canvas>
  <div id="shade"></div>
  <div id="hud">
    <div id="tag">11 — 测试 · 光学渲染</div>
    <div id="title">光线追踪</div>
    <div id="sub">反射、折射与<b>焦散</b></div>
  </div>
</div>
<script>
window.DUR = 10;
(function(){
const canvas = document.getElementById('c');
const gl = canvas.getContext('webgl2',{preserveDrawingBuffer:true,antialias:false});
const vs = `#version 300 es
in vec2 p; void main(){ gl_Position=vec4(p,0.,1.); }`;
const fs = `#version 300 es
precision highp float;
uniform float uT;
uniform vec2 uRes;
out vec4 outColor;
const float PI=3.14159265;
const vec4 SG=vec4(-1.2,1.0,0.0,1.0);   // glass
const vec4 SM=vec4(1.2,1.0,0.0,1.0);    // metal
const vec4 SR=vec4(0.1,0.38,-1.95,0.38);  // red
const vec4 SB=vec4(-0.1,0.33,1.95,0.33);  // blue
const vec3 LC=vec3(-2.8,4.6,1.8);
const float LH=1.1;
float JIT;
float THRU=0.0;

float hash1(float n){ return fract(sin(n*127.1)*43758.5453); }

float sph(vec3 ro, vec3 rd, vec4 s){
  vec3 oc=ro-s.xyz; float b=dot(oc,rd); float c=dot(oc,oc)-s.w*s.w;
  float h=b*b-c; if(h<0.) return -1.; h=sqrt(h);
  float t=-b-h; if(t>1e-3) return t; t=-b+h; if(t>1e-3) return t; return -1.;
}

vec3 sky(vec3 rd){
  float y=rd.y;
  vec3 base=mix(vec3(0.78,0.74,0.68),vec3(0.16,0.26,0.52),smoothstep(0.0,0.6,y));
  if(y<0.0) base=vec3(0.30,0.29,0.28);
  float az=atan(rd.z,rd.x);
  float seg=floor((az+PI)/(2.0*PI)*18.0);
  float h=0.05+0.20*hash1(seg+3.0);
  if(y>-0.01 && y<h){
    float k=hash1(seg+11.0);
    vec3 c = k<0.25?vec3(0.9,0.25,0.18): k<0.5?vec3(0.15,0.6,0.65): k<0.75?vec3(0.95,0.7,0.2):vec3(0.35,0.3,0.75);
    float fr=fract((az+PI)/(2.0*PI)*18.0);
    float edge=smoothstep(0.0,0.06,fr)*smoothstep(1.0,0.94,fr);
    base=mix(base,c*0.95,edge);
  }
  vec3 ld=normalize(LC);
  base+=vec3(1.0,0.9,0.75)*pow(max(dot(rd,ld),0.0),40.0)*0.6;
  return base;
}

vec2 scene(vec3 ro, vec3 rd, out vec3 n){
  float tm=1e9; float mat=-1.0; float t;
  t=sph(ro,rd,SG); if(t>0.&&t<tm){tm=t;mat=1.;n=(ro+rd*t-SG.xyz)/SG.w;}
  t=sph(ro,rd,SM); if(t>0.&&t<tm){tm=t;mat=2.;n=(ro+rd*t-SM.xyz)/SM.w;}
  t=sph(ro,rd,SR); if(t>0.&&t<tm){tm=t;mat=3.;n=(ro+rd*t-SR.xyz)/SR.w;}
  t=sph(ro,rd,SB); if(t>0.&&t<tm){tm=t;mat=4.;n=(ro+rd*t-SB.xyz)/SB.w;}
  if(rd.y<0.0){ t=-ro.y/rd.y; if(t>1e-3&&t<tm&&t<90.){tm=t;mat=0.;n=vec3(0,1,0);} }
  if(rd.y>0.0){ t=(LC.y-ro.y)/rd.y; if(t>1e-3&&t<tm){ vec3 p=ro+rd*t;
    if(abs(p.x-LC.x)<LH&&abs(p.z-LC.z)<LH){tm=t;mat=5.;n=vec3(0,-1,0);} } }
  return vec2(tm,mat);
}

float vis(vec3 p, vec3 lp){
  vec3 d=lp-p; float L=length(d); d/=L;
  float v=1.0; float t;
  t=sph(p,d,SM); if(t>0.&&t<L) return 0.0;
  t=sph(p,d,SR); if(t>0.&&t<L) return 0.0;
  t=sph(p,d,SB); if(t>0.&&t<L) return 0.0;
  t=sph(p,d,SG); if(t>0.&&t<L) v*=(THRU>0.5?0.6:0.08);
  return v;
}

float sphOcc(vec3 p, vec3 n, vec4 s){
  vec3 d=s.xyz-p; float l2=dot(d,d);
  return max(dot(n,d*inversesqrt(l2)),0.0)*s.w*s.w/l2;
}

vec3 shadeDiffuse(vec3 p, vec3 n, float mat, float dist, vec3 rd){
  vec3 alb;
  if(mat<0.5){
    float cx=floor(p.x)+floor(p.z);
    float ch=mod(cx,2.0);
    alb=mix(vec3(0.88,0.84,0.77),vec3(0.12,0.12,0.14),ch);
    alb=mix(alb,vec3(0.48,0.46,0.43),clamp((dist-14.0)/30.0,0.0,1.0));
  } else if(mat<3.5) alb=vec3(0.85,0.12,0.08);
  else alb=vec3(0.1,0.3,0.9);
  vec3 sp=p+n*2e-3;
  vec3 direct=vec3(0.0);
  for(int i=0;i<3;i++) for(int j=0;j<3;j++){
    float a=fract(JIT+float(i*3+j)*0.618);
    float b=fract(JIT*1.7+float(j*3+i)*0.382);
    vec3 lp=LC+vec3(((float(i)+a)/3.0*2.0-1.0)*LH,0.0,((float(j)+b)/3.0*2.0-1.0)*LH);
    vec3 d=lp-sp; float L2=dot(d,d); vec3 l=d*inversesqrt(L2);
    float cl=max(-l.y,0.0);
    direct+=vec3(max(dot(n,l),0.0)*cl*vis(sp,lp)/L2);
  }
  direct*=vec3(1.0,0.95,0.88)*64.0/9.0;
  float occ=sphOcc(p,n,SM)+0.6*sphOcc(p,n,SG)+sphOcc(p,n,SR)+sphOcc(p,n,SB);
  vec3 amb=vec3(0.05,0.06,0.085)*(0.6+0.4*n.y)*clamp(1.0-1.6*occ,0.0,1.0);
  if(THRU>0.5) amb*=2.5;
  vec3 col=alb*(direct+amb);
  if(mat<0.5){
    vec3 d=normalize(SG.xyz-LC);
    vec3 P=SG.xyz+d*(-SG.y/d.y)*0.92;
    vec2 q=p.xz-P.xz;
    float r=length(q);
    vec3 calb=max(alb,vec3(0.6));
    vec3 caus=vec3(1.0,0.92,0.72)*(13.0*exp(-r*r/(2.0*0.11*0.11))+1.6*exp(-r*r/(2.0*0.30*0.30)));
    col+=calb*caus;
    col=mix(col,sky(rd),1.0-exp(-dist*0.022));
  }
  return col;
}

vec3 traceSimple(vec3 ro, vec3 rd){
  vec3 n; vec2 h=scene(ro,rd,n);
  if(h.y<0.0) return sky(rd);
  vec3 p=ro+rd*h.x;
  if(h.y>4.5) return vec3(7.0);
  if(h.y>0.5&&h.y<2.5) return sky(reflect(rd,n))*0.8;
  return shadeDiffuse(p,n,h.y,h.x,rd);
}

vec3 trace(vec3 ro, vec3 rd){
  vec3 col=vec3(0.0), thr=vec3(1.0);
  THRU=0.0;
  for(int i=0;i<10;i++){
    vec3 n; vec2 h=scene(ro,rd,n);
    if(h.y<0.0){ col+=thr*sky(rd); break; }
    vec3 p=ro+rd*h.x;
    if(h.y>4.5){ col+=thr*vec3(7.0); break; }
    if(h.y<0.5||h.y>2.5){ col+=thr*shadeDiffuse(p,n,h.y,h.x,rd); break; }
    if(h.y>1.5){
      float c=1.0-max(dot(-rd,n),0.0);
      vec3 f0=vec3(0.92,0.90,0.86);
      thr*=f0+(1.0-f0)*pow(c,5.0);
      rd=reflect(rd,n); ro=p+n*2e-3; continue;
    }
    bool inside=dot(rd,n)>0.0;
    vec3 nn=inside?-n:n;
    float eta=inside?1.5:1.0/1.5;
    float cs=-dot(rd,nn);
    float F=0.04+0.96*pow(1.0-cs,5.0);
    vec3 rf=refract(rd,nn,eta);
    if(dot(rf,rf)<1e-6){ rd=reflect(rd,nn); ro=p+nn*2e-3; continue; }
    if(!inside){ col+=thr*F*traceSimple(p+nn*2e-3,reflect(rd,nn)); thr*=(1.0-F); }
    else { thr*=vec3(0.96,0.99,0.98); THRU=1.0; }
    rd=rf; ro=p-nn*2e-3;
  }
  return col;
}

vec3 aces(vec3 x){ return clamp((x*(2.51*x+0.03))/(x*(2.43*x+0.59)+0.14),0.0,1.0); }

void main(){
  vec2 fc=gl_FragCoord.xy;
  JIT=fract(sin(dot(fc,vec2(12.9898,78.233)))*43758.5453);
  float s=clamp(uT/10.0,0.0,1.0);
  float e=0.5*s+0.5*s*s*(3.0-2.0*s);
  float a=-0.35*PI+PI*e;
  vec3 tg=vec3(0.0,0.6,0.0);
  vec3 ro=tg+vec3(cos(a)*7.4,4.3,sin(a)*7.4);
  vec3 fw=normalize(tg-ro);
  vec3 rt=normalize(cross(fw,vec3(0,1,0)));
  vec3 up=cross(rt,fw);
  vec3 col=vec3(0.0);
  for(int k=0;k<2;k++){
    vec2 off=k==0?vec2(0.25,0.25):vec2(0.75,0.75);
    vec2 uv=(fc+off-0.5-0.5*uRes)/uRes.y;
    uv.y+=0.08;
    vec3 rd=normalize(fw*1.35+rt*uv.x+up*uv.y);
    col+=trace(ro,rd);
  }
  col*=0.5;
  col=aces(col*1.05);
  col=pow(col,vec3(1.0/2.2));
  vec2 q=fc/uRes; col*=0.82+0.18*pow(16.0*q.x*q.y*(1.0-q.x)*(1.0-q.y),0.25);
  outColor=vec4(col,1.0);
}`;
function sh(type,src){const s=gl.createShader(type);gl.shaderSource(s,src);gl.compileShader(s);
  if(!gl.getShaderParameter(s,gl.COMPILE_STATUS))console.error(gl.getShaderInfoLog(s));return s;}
const prog=gl.createProgram();
gl.attachShader(prog,sh(gl.VERTEX_SHADER,vs));
gl.attachShader(prog,sh(gl.FRAGMENT_SHADER,fs));
gl.linkProgram(prog);
if(!gl.getProgramParameter(prog,gl.LINK_STATUS))console.error(gl.getProgramInfoLog(prog));
gl.useProgram(prog);
const buf=gl.createBuffer();
gl.bindBuffer(gl.ARRAY_BUFFER,buf);
gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),gl.STATIC_DRAW);
const loc=gl.getAttribLocation(prog,'p');
gl.enableVertexAttribArray(loc);
gl.vertexAttribPointer(loc,2,gl.FLOAT,false,0,0);
const uT=gl.getUniformLocation(prog,'uT');
const uRes=gl.getUniformLocation(prog,'uRes');
gl.viewport(0,0,1080,1440);
function render(t){
  gl.uniform1f(uT,t);
  gl.uniform2f(uRes,1080,1440);
  gl.drawArrays(gl.TRIANGLES,0,3);
  gl.finish();
}
window.seek=async function(t){
  t=Math.max(0,Math.min(window.DUR,Number(t)||0));
  render(t);
};
render(0);
const fr=(document.fonts&&document.fonts.ready)?document.fonts.ready:Promise.resolve();
fr.then(()=>{ render(0); window.READY=true; });
})();
</script>
</body>
</html>
```