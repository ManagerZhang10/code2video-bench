```html
<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=1080,initial-scale=1">
<title>16 — 火山喷发</title>
<style>
*{box-sizing:border-box}
html,body{width:1080px;height:1440px;margin:0;overflow:hidden;background:#211927}
canvas,#veil{position:absolute;inset:0;width:1080px;height:1440px;display:block}
#veil{pointer-events:none;background:linear-gradient(180deg,rgba(22,15,29,.42),transparent 33%,transparent 82%,rgba(13,10,18,.66))}
header{position:absolute;top:68px;left:72px;color:#fff2e9;font-family:"Noto Sans CJK SC","PingFang SC","Microsoft YaHei",sans-serif}
.kicker{font-size:22px;letter-spacing:.17em;font-weight:500}
h1{font-size:103px;line-height:1.12;letter-spacing:.055em;margin:24px 0 14px;font-weight:900}
.sub{font-size:30px;letter-spacing:.14em;color:#ecd8d0}
.sub strong{color:#ff745e;font-weight:800}
footer{position:absolute;left:74px;right:74px;bottom:54px;color:#dfc5bd;font:15px/1.3 ui-monospace,monospace;letter-spacing:.16em}
.meta{display:flex;justify-content:space-between}
.track{height:2px;margin-top:17px;background:#e8c3b73c}
#progress{display:block;width:100%;height:100%;background:#fc8268;transform-origin:left}
</style>
<script type="importmap">{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js","three/addons/":"https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/"}}</script>
</head>
<body>
<div id="veil"></div>
<header>
  <div class="kicker">16 — 测试 · 三维场景</div>
  <h1>火山喷发</h1>
  <div class="sub"><strong>岩浆</strong>、火山灰与烟雾</div>
</header>
<footer>
  <div class="meta"><span>VOLCANIC ERUPTION / 016</span><span id="clock">00.00 / 10.00 s</span></div>
  <div class="track"><i id="progress"></i></div>
</footer>
<script type="module">
import * as THREE from 'three';

window.DUR=10;
window.READY=false;
const W=1080,H=1440, PI=Math.PI, TAU=2*PI;
const time={value:0};
const power={value:0};
const renderer=new THREE.WebGLRenderer({antialias:false,alpha:false,powerPreference:'high-performance'});
renderer.setSize(W,H,false);
renderer.autoClear=false;
document.body.prepend(renderer.domElement);
const scene=new THREE.Scene();
const camera=new THREE.PerspectiveCamera(40,W/H,.12,140);
const screenCamera=new THREE.Camera();
const plane=new THREE.PlaneGeometry(2,2);
const quadVS=`varying vec2 vUv;void main(){vUv=uv;gl_Position=vec4(position.xy,0.,1.);}`;
function shader(vertexShader,fragmentShader,uniforms={},rest={}){
  return new THREE.ShaderMaterial({vertexShader,fragmentShader,uniforms,...rest});
}
function pass(fragment,uniforms){
  const s=new THREE.Scene();
  s.add(new THREE.Mesh(plane,shader(quadVS,fragment,uniforms,{depthTest:false,depthWrite:false})));
  return s;
}
const inverse={value:camera.projectionMatrixInverse};
const cameraWorld={value:camera.matrixWorld};
const eye={value:new THREE.Vector3()};
const rayGL=`
uniform mat4 uInv,uCam;
uniform vec3 uEye;
varying vec2 vUv;
vec3 unproject(float z){
  vec4 q=uInv*vec4(vUv*2.-1.,z,1.);
  return (uCam*vec4(q.xyz/q.w,1.)).xyz;
}`;
const noiseGL=`
float hash21(vec2 p){
  vec3 q=fract(vec3(p.xyx)*.1031);
  q+=dot(q,q.yzx+33.33);
  return fract((q.x+q.y)*q.z);
}
float n2(vec2 p){
  vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);
  return mix(mix(hash21(i),hash21(i+vec2(1,0)),f.x),
    mix(hash21(i+vec2(0,1)),hash21(i+1.),f.x),f.y);
}`;
const sky=pass(rayGL+noiseGL+`
void main(){
  vec3 rd=normalize(unproject(1.)-uEye);
  float h=rd.y;
  vec3 c=mix(vec3(.47,.297,.303),vec3(.91,.515,.329),smoothstep(-.18,.018,h));
  c=mix(c,vec3(.462,.262,.350),smoothstep(.015,.115,h));
  c=mix(c,vec3(.107,.108,.195),smoothstep(.065,.31,h));
  vec3 sun=normalize(vec3(-.59,.045,-1.));
  float d=length(rd-sun);
  c+=vec3(.31,.106,.022)*exp(-7.*d);
  c+=vec3(.20,.072,.024)*exp(-27.*d);
  c=mix(c,vec3(1.,.77,.51),1.-smoothstep(.021,.0226,d));
  float a=atan(rd.x,-rd.z);
  float k=n2(vec2(a*5.4,h*100.))+n2(vec2(a*13.+4.,h*222.))*.5;
  float streak=smoothstep(.66,1.18,k)*smoothstep(.019,.041,h)*(1.-smoothstep(.16,.239,h));
  c=mix(c,vec3(.48,.297,.359)+vec3(.23,.098,.055)*exp(-4.*d),streak*.43);
  gl_FragColor=vec4(c,1.);
}`,{uInv:inverse,uCam:cameraWorld,uEye:eye});

const meshVS=`
varying vec3 p,n;
void main(){
  p=(modelMatrix*vec4(position,1.)).xyz;
  n=normalize(mat3(modelMatrix)*normal);
  gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);
}`;
function ridge(z,base,amp,seed,col){
  const s=320, pos=[],inds=[];
  for(let i=0;i<=s;i++){
    const x=-113+226*i/s;
    let f=.51+.22*Math.sin(x*.087+seed)+.12*Math.sin(x*.196+seed*3.)
      +.088*Math.sin(x*.39+seed)+.048*Math.sin(x*.86+seed*4.)+.019*Math.sin(x*1.73);
    pos.push(x,-9,z,x,base+amp*f,z+.8*Math.sin(x*.15+seed));
    if(i){let j=2*i;inds.push(j-2,j,j-1,j-1,j,j+1);}
  }
  const g=new THREE.BufferGeometry();
  g.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));g.setIndex(inds);g.computeVertexNormals();
  const m=shader(meshVS,`varying vec3 p;uniform vec3 hue;void main(){
    float w=.93+.07*sin(p.x*.13)+.12*exp(-abs(p.x+24.)*.055);
    gl_FragColor=vec4(hue*w,1.);
  }`,{hue:{value:new THREE.Vector3(...col)}},{side:THREE.DoubleSide});
  scene.add(new THREE.Mesh(g,m));
}
ridge(-63,1.1,6.1,1.8,[.532,.325,.344]);
ridge(-45,-.9,5.4,5.3,[.389,.247,.289]);
ridge(-29,-1.8,4.2,2.9,[.274,.183,.228]);

const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x));
function smooth(a,b,x){const q=clamp((x-a)/(b-a));return q*q*(3-2*q);}
function adiff(a,b){return Math.atan2(Math.sin(a-b),Math.cos(a-b));}
function height(r,a){
  const notch=Math.exp(-Math.pow(adiff(a,1.23)/.28,2));
  const rr=r/(1+.06*Math.sin(3*a+.6)+.047*Math.sin(7*a-1)+.027*Math.cos(13*a));
  let y;
  if(rr<1.04){
    y=3.78+(4.57-3.78)*smooth(.47,1.04,rr)-.325*notch*smooth(.57,1.04,rr);
  }else{
    y=4.57*Math.exp(-.143*(rr-1.04)-.034*(rr-1.04)*(rr-1.04))-.325*notch*Math.exp(-1.16*(rr-1.04));
  }
  const a2=a+.10*Math.sin(r*1.17+a*2)+.043*Math.sin(r*2.7);
  const ribs=.46*Math.sin(6*a2+.4)+.25*Math.sin(11*a2-.7)+.15*Math.sin(19*a2+1.4)+.088*Math.sin(31*a2);
  y+=ribs*(.12*smooth(.6,1.1,r)+.79*smooth(1.05,3.4,r))*Math.exp(-.020*(r-4)*(r-4));
  const x=r*Math.cos(a),z=r*Math.sin(a);
  y+=(.074*Math.sin(x*5.4+Math.sin(z*2.7)) *Math.sin(z*4.1-x*.6)
    +.039*Math.sin(x*12.7+z*8.3)*Math.cos(z*10.5-x*5)
    +.066*Math.sin(r*9+a*3.2))*smooth(.48,2.4,r)*Math.exp(-.003*r*r);
  y+=smooth(5,15,r)*(-.50+.28*Math.sin(x*.53+z*.17)+.23*Math.sin(z*.61-x*.21)+.11*Math.sin(x*1.27-z*1.81));
  return y;
}
const rock=new THREE.BufferGeometry();
{
  const rings=173, sides=352, pos=[],ix=[];
  for(let i=0;i<=rings;i++){
    const r=i===0?.0001:12*Math.min(i/126,1)+32*Math.pow(Math.max(0,(i-126)/(rings-126)),1.35);
    for(let j=0;j<sides;j++){
      const a=TAU*j/sides;
      pos.push(r*Math.cos(a),height(r,a),r*Math.sin(a));
    }
  }
  for(let i=0;i<rings;i++)for(let j=0;j<sides;j++){
    const a=i*sides+j,b=i*sides+(j+1)%sides,c=a+sides,d=b+sides;
    if((i+j)%2)ix.push(a,b,c,b,d,c);else ix.push(a,b,d,a,d,c);
  }
  rock.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));rock.setIndex(ix);rock.computeVertexNormals();
}
const ground=shader(meshVS,noiseGL+`
varying vec3 p,n;
uniform float uTime,uPower;
uniform vec3 uEye;
float ang(float a){return atan(sin(a),cos(a));}
float runnel(float a,float r,float lane,float reach,float phase,float rough){
  float path=lane+.095*sin(r*1.3+phase)+.053*sin(r*2.8+phase);
  float w=(.072-.006*r)*(.56+.67*n2(vec2(r*2.5,phase)));
  float dist=abs(ang(a-path))+rough*.016;
  float f=(1.-smoothstep(w*.18,w,dist))*smoothstep(.78,1.13,r)*(1.-smoothstep(reach-.77,reach,r));
  return f;
}
void main(){
  float r=length(p.xz),a=atan(p.z,p.x);
  vec2 q=p.xz;
  float coarse=n2(q*2.1);
  float grain=n2(q*37.+p.y*8.);
  float str=p.y*6.1+n2(q*2.9)*1.14+sin(a*14.+r*3.1)*.32;
  float bed=pow(.5+.5*sin(str*6.283),10.);
  float detail=n2(q*12.+p.y*3.)*.026+grain*.012;
  vec3 N=normalize(n+.25*vec3(sin(p.x*28.+p.z*3.5),0.,cos(p.z*24.-p.x*2.7)));
  float lit=max(dot(N,normalize(vec3(-.73,.37,-.4))),0.);
  float sky=max(dot(N,vec3(.12,.97,.14)),0.);
  vec3 col=vec3(.098,.075,.103)+(.060*coarse+detail-bed*.025)*vec3(1.1,.81,.79);
  col*=.52+.50*sky;
  col+=lit*vec3(.205,.126,.124)*(.62+.64*coarse);
  float nearRim=exp(-pow((r-1.05)*2.25,2.))*smoothstep(3.24,4.55,p.y);
  float inward=max(.15,dot(N,normalize(vec3(-p.x,.12,-p.z))));
  col+=nearRim*inward*vec3(.59,.153,.029)*(.59+.41*uPower);
  float f=runnel(a,r,1.27,5.7,1.6,grain);
  float branch=runnel(a,r,1.04,4.45,3.25,grain)*smoothstep(1.7,2.65,r);
  float side=runnel(a,r,2.32,3.7,.45,grain)*.70;
  f=max(f,max(branch,side));
  float flow=n2(vec2(r*7.-uTime*1.8,a*72.));
  vec3 lava=mix(vec3(.68,.121,.018),vec3(1.42,.62,.112),smoothstep(.04,.8,f*.76+flow*.56));
  col+=vec3(.14,.031,.006)*sqrt(f);
  col=mix(col,lava,pow(f,.84)*(.73+.27*uPower)*(.55+.45*flow));
  float dist=length(uEye-p);
  float fog=clamp((dist-20.)*.0065,0.,.47);
  col=mix(col,vec3(.42,.247,.276),fog);
  gl_FragColor=vec4(col,1.);
}`,{uEye:eye,uTime:time,uPower:power});
scene.add(new THREE.Mesh(rock,ground));

const lakeGeo=new THREE.CircleGeometry(1.025,112);
lakeGeo.rotateX(-PI/2);lakeGeo.translate(0,4.045,0);
const lake=shader(meshVS,noiseGL+`
varying vec3 p;uniform float uTime,uPower;
void main(){
  vec2 uv=p.xz;
  vec2 q=uv*9.+vec2(uTime*.45,-uTime*.24);
  q+=vec2(n2(q*.6),n2(q*.7+9.))*1.18;
  vec2 j=floor(q),f=fract(q);
  float m=20.,m2=20.;
  for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++){
    vec2 g=vec2(float(x),float(y));
    vec2 r=g+vec2(hash21(j+g),hash21(j+g+13.))*0.83-f;
    float d=dot(r,r);
    if(d<m){m2=m;m=d;}else{m2=min(m2,d);}
  }
  float seam=1.-smoothstep(.025,.185,m2-m);
  float heat=n2(uv*5.3+uTime*.19);
  vec3 col=mix(vec3(.68,.095,.016),vec3(1.31,.356,.043),heat);
  col+=seam*vec3(.75,.53,.18);
  col*=.78+.24*uPower;
  gl_FragColor=vec4(col,1.);
}`,{uTime:time,uPower:power});
scene.add(new THREE.Mesh(lakeGeo,lake));

let seed=162339;
function rand(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296;}
const sparks=[];
function spawn(at,burst){
  const a=rand()*TAU,r=rand()*.46, v=.44+rand()*2.35, off=a+(rand()-.5)*3;
  const p={at,x:r*Math.cos(a),z:r*Math.sin(a),y:4.16+rand()*.29,
    vx:v*Math.cos(off),vz:v*Math.sin(off),vy:1.6+Math.pow(rand(),.51)*(burst?5.3:3.6),
    g:3.35+rand()*1.1,h:rand(),size:1.4+Math.pow(rand(),2.5)*5.3,delay:rand(),end:4};
  for(let s=.16;s<4;s+=1/120){
    const x=p.x+p.vx*s,z=p.z+p.vz*s,y=p.y+p.vy*s-.5*p.g*s*s;
    if(y<Math.max(4.047*(Math.hypot(x,z)<1.02?1:0),height(Math.hypot(x,z),Math.atan2(z,x)))-.023){p.end=s;break;}
  }
  sparks.push(p);
}
for(let i=0;i<250;i++)spawn(.34+rand()*9.66,false);
for(const [at,count,spread] of [[.91,104,.53],[3.12,76,.69],[5.48,96,.71],[7.98,114,.79]]){
  for(let i=0;i<count;i++)spawn(at+Math.pow(rand(),1.65)*spread,true);
}
const trailN=7, count=sparks.length*trailN;
const sg=new THREE.BufferGeometry();
const sp=new Float32Array(count*3),ss=new Float32Array(count*3);
const pAttr=new THREE.BufferAttribute(sp,3).setUsage(THREE.DynamicDrawUsage);
const sAttr=new THREE.BufferAttribute(ss,3).setUsage(THREE.DynamicDrawUsage);
sg.setAttribute('position',pAttr);sg.setAttribute('aStyle',sAttr);
const sparksMat=shader(`
attribute vec3 aStyle;varying vec3 v;
void main(){v=aStyle;vec4 mv=modelViewMatrix*vec4(position,1.);
gl_Position=projectionMatrix*mv;gl_PointSize=max(1.,aStyle.x*21./(-mv.z));}
`,`
varying vec3 v;
void main(){
  vec2 q=gl_PointCoord*2.-1.;float r=dot(q,q);
  float a=exp(-r*6.)*(1.-smoothstep(.55,1.,r))*v.y;
  vec3 c=mix(vec3(1.10,.237,.035),vec3(1.60,.95,.31),v.z*(1.-.43*r));
  gl_FragColor=vec4(c,a);
}`,{},{transparent:true,depthWrite:false,blending:THREE.AdditiveBlending});
const points=new THREE.Points(sg,sparksMat);points.frustumCulled=false;scene.add(points);

const S=64;
const vox=new Uint8Array(S*S*S);
const grids=[4,8,16,32].map(n=>({n,data:Float32Array.from({length:n*n*n},rand)}));
function textureNoise(g,x,y,z){
  const n=g.n,d=g.data;
  const X=x*n,Y=y*n,Z=z*n, i=Math.floor(X),j=Math.floor(Y),k=Math.floor(Z);
  const a=smooth(0,1,X-i),b=smooth(0,1,Y-j),c=smooth(0,1,Z-k);
  const get=(dx,dy,dz)=>d[(((k+dz)&(n-1))*n+((j+dy)&(n-1)))*n+((i+dx)&(n-1))];
  const A=get(0,0,0)*(1-a)+get(1,0,0)*a,B=get(0,1,0)*(1-a)+get(1,1,0)*a;
  const C=get(0,0,1)*(1-a)+get(1,0,1)*a,D=get(0,1,1)*(1-a)+get(1,1,1)*a;
  return (A*(1-b)+B*b)*(1-c)+(C*(1-b)+D*b)*c;
}
for(let z=0;z<S;z++)for(let y=0;y<S;y++)for(let x=0;x<S;x++){
  const u=(x+.5)/S,v=(y+.5)/S,w=(z+.5)/S;
  const f=.53*textureNoise(grids[0],u,v,w)+.265*textureNoise(grids[1],u,v,w)+.135*textureNoise(grids[2],u,v,w)+.070*textureNoise(grids[3],u,v,w);
  vox[(z*S+y)*S+x]=Math.round(f*255);
}
const noiseTex=new THREE.Data3DTexture(vox,S,S,S);
noiseTex.format=THREE.RedFormat;noiseTex.type=THREE.UnsignedByteType;
noiseTex.minFilter=noiseTex.magFilter=THREE.LinearFilter;
noiseTex.wrapS=noiseTex.wrapT=noiseTex.wrapR=THREE.RepeatWrapping;
noiseTex.unpackAlignment=1;noiseTex.needsUpdate=true;

const full=new THREE.WebGLRenderTarget(W,H,{type:THREE.HalfFloatType,depthBuffer:true});
full.depthTexture=new THREE.DepthTexture(W,H,THREE.UnsignedIntType);
const volume=new THREE.WebGLRenderTarget(W/2,H/2,{type:THREE.HalfFloatType,depthBuffer:false});
const lobes=Array.from({length:9},()=>new THREE.Vector4());
const top={value:0};
const cloud=pass(rayGL+`
precision highp sampler3D;
uniform sampler3D uNoise;
uniform sampler2D uDepth;
uniform vec4 uLobes[9];
uniform float uTime,uPower,uTop;
float texN(vec3 p){return texture(uNoise,p).r;}
float envelope(vec3 p){
  float h=p.y-4.11;
  vec2 s=vec2(.056*h*h+.11*sin(h*1.8-uTime*.77)*smoothstep(0.,2.,h),-.065*h);
  float w=.28+h*.138+.16*exp(-pow((h-1.45)*.86,2.));
  float core=1.-length((p.xz-s)/max(.18,w));
  core=min(core,(uTop-p.y)*1.33);
  float blob=-2.;
  for(int i=0;i<9;i++){
    vec4 b=uLobes[i];
    vec3 d=(p-b.xyz)/max(b.w,.01);
    d.y*=.88;
    blob=max(blob,1.-dot(d,d));
  }
  return max(core,blob);
}
void main(){
  vec3 rd=normalize(unproject(1.)-uEye);
  vec3 inv=1./rd;
  vec3 a=(vec3(-2.7,4.04,-3.7)-uEye)*inv;
  vec3 b=(vec3(6.9,11.6,3.4)-uEye)*inv;
  vec3 lo=min(a,b),hi=max(a,b);
  float t0=max(0.,max(lo.x,max(lo.y,lo.z)));
  float t1=min(hi.x,min(hi.y,hi.z));
  float depth=texture2D(uDepth,vUv).r;
  if(depth<.999999)t1=min(t1,length(unproject(depth*2.-1.)-uEye)-.018);
  if(t1<=t0){gl_FragColor=vec4(0.);return;}
  float dt=(t1-t0)/44.;
  float jitter=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))));
  vec4 accum=vec4(0.);
  for(int i=0;i<44;i++){
    vec3 p=uEye+rd*(t0+(float(i)+.22+.58*jitter)*dt);
    float e=envelope(p);
    if(e<-.42)continue;
    float h=p.y-4.1;
    float th=.36*h-uTime*.48;
    vec2 xy=mat2(cos(th),-sin(th),sin(th),cos(th))*vec2(p.x-.044*h*h,p.z);
    vec3 q=vec3(xy.x,p.y-uTime*.75,xy.y)*.263;
    float coarse=texN(q);
    vec3 fineQ=q*2.67+vec3(uTime*.044,0.,.24);
    float fine=texN(fineQ);
    float f=e+(coarse-.54)*2.33+(fine-.5)*.68-.15;
    float base=smoothstep(-.035,.28,h);
    float density=smoothstep(-.09,.65,f)*base*(.78+.26*uPower);
    if(density<.008)continue;
    float sno=texN(q+vec3(-.072,.091,-.064));
    float sculpt=clamp(.50+(coarse-sno)*2.8-f*.41,0.,1.);
    float edge=pow(1.-clamp(f,0.,1.),2.);
    vec3 col=mix(vec3(.105,.086,.112),vec3(.371,.272,.289),sculpt);
    col+=edge*sculpt*vec3(.12,.066,.045);
    float furnace=exp(-length((p-vec3(.05,4.13,.17))*vec3(.86,1.02,.89))*1.16);
    col+=vec3(1.64,.413,.056)*furnace*(.63+.47*uPower)*(.50+.83*sculpt);
    float alpha=1.-exp(-density*dt*2.85);
    accum.rgb+=(1.-accum.a)*col*alpha;
    accum.a+=(1.-accum.a)*alpha;
    if(accum.a>.987)break;
  }
  gl_FragColor=accum;
}`,{uNoise:{value:noiseTex},uDepth:{value:full.depthTexture},uInv:inverse,uCam:cameraWorld,uEye:eye,uLobes:{value:lobes},uTime:time,uPower:power,uTop:top});

const composite=pass(noiseGL+`
varying vec2 vUv;
uniform sampler2D uBase,uSmoke;
vec3 hot(vec2 u){
  vec3 x=texture2D(uBase,u).rgb;
  return x*smoothstep(.60,1.31,x.r)*smoothstep(.15,.47,x.r-x.b);
}
void main(){
  vec4 s=texture2D(uSmoke,vUv);
  vec3 col=texture2D(uBase,vUv).rgb*(1.-s.a)+s.rgb;
  vec3 g=vec3(0.);
  vec2 px=vec2(.000926,.0006944);
  for(int i=0;i<12;i++){
    float f=float(i);
    vec2 dir=vec2(cos(f*2.399963),sin(f*2.399963));
    g+=hot(vUv+dir*px*(2.5+mod(f,3.)*2.65))*.052;
    g+=hot(vUv+dir*px*(12.+mod(f,4.)*4.))*.029;
  }
  col+=g*(1.-s.a*.63);
  col=col/(1.+max(vec3(0.),col-.72)*.75);
  vec2 p=(vUv-.5)*vec2(1.0,.93);
  col*=1.-.29*smoothstep(.29,.67,length(p));
  col+=(hash21(gl_FragCoord.xy)-.5)*.021;
  gl_FragColor=vec4(col,1.);
}`,{uBase:{value:full.texture},uSmoke:{value:volume.texture}});

const clock=document.getElementById('clock'),bar=document.getElementById('progress');
const plumeBirth=[-4.1,-2.8,-1.45,.73,1.22,2.31,3.22,4.24,5.53,6.49,7.74,8.45,9.31];
window.seek=async(t)=>{
  t=clamp(Number(t)||0,0,10);
  time.value=t;
  const push=t/10;
  power.value=.20+.44*smooth(.38,1.24,t)+.26*(.5+.5*Math.sin(t*2.46-.72))+ .10*Math.exp(-Math.pow((t-8.35)*2,2));
  camera.position.set(6.65-1.44*push,8.70-.68*push,21.65-3.67*push);
  camera.lookAt(.24+.22*push,4.71+.28*push,0);
  camera.updateMatrixWorld(true);
  eye.value.copy(camera.position);
  top.value=4.86+4.4*smooth(.1,5.8,t);
  let l=0;
  for(let i=plumeBirth.length-1;i>=0&&l<lobes.length;i--){
    const start=plumeBirth[i],age=t-start;
    if(age<=0||age>7.5)continue;
    const rise=start<0?Math.max(.04,age+start*.89)*.79:age*.88;
    const h=rise/(1.+.035*rise);
    const spin=i*2.39996+age*1.18;
    const spread=.15+h*.104;
    const x=.059*h*h+Math.cos(spin)*spread;
    const z=-.09*h+Math.sin(spin)*spread;
    const rad=(.26+.205*h)*smooth(0,.46,age)*(1.-smooth(5.85,7.5,age));
    lobes[l++].set(x,4.21+h,z,rad);
  }
  while(l<lobes.length)lobes[l++].set(0,-50,0,.01);
  let k=0;
  for(const p of sparks){
    for(let j=0;j<trailN;j++,k+=3){
      const delay=j*(.020+.008*p.delay),a=t-p.at-delay;
      if(a<0||a>p.end){
        sp[k+1]=-60;ss[k]=ss[k+1]=ss[k+2]=0;continue;
      }
      sp[k]=p.x+p.vx*a;
      sp[k+1]=p.y+p.vy*a-.5*p.g*a*a;
      sp[k+2]=p.z+p.vz*a;
      const tail=1-j/trailN;
      const age=clamp(a/p.end);
      ss[k]=p.size*(j===0?1.43:.82)*(.82+.23*tail);
      ss[k+1]=(j===0?1.22:.48)*tail*(1.-.45*age)*(.54+.46*p.h);
      ss[k+2]=clamp(1.-age*.94-j*.13);
    }
  }
  pAttr.needsUpdate=sAttr.needsUpdate=true;
  clock.textContent=t.toFixed(2).padStart(5,'0')+' / 10.00 s';
  bar.style.transform=`scaleX(${push})`;
  renderer.setRenderTarget(full);
  renderer.clear();
  renderer.render(sky,screenCamera);
  renderer.render(scene,camera);
  renderer.setRenderTarget(volume);
  renderer.render(cloud,screenCamera);
  renderer.setRenderTarget(null);
  renderer.render(composite,screenCamera);
};
await document.fonts.ready;
await window.seek(0);
window.READY=true;
</script>
</body>
</html>
```