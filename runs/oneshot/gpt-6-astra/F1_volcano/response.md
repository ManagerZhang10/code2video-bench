```html
<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=1080,initial-scale=1">
<title>16 — 火山喷发</title>
<style>
*{box-sizing:border-box}html,body{width:1080px;height:1440px;margin:0;overflow:hidden;background:#282533;color:#fff3dd;font-family:"Noto Sans CJK SC","Microsoft YaHei",sans-serif}main,canvas#view{position:absolute;inset:0;width:1080px;height:1440px}header{position:absolute;top:68px;left:68px}header small{font-size:22px;letter-spacing:4px;font-weight:600}h1{font-size:100px;line-height:1.12;margin:22px 0 18px;letter-spacing:7px;font-weight:900}header p{font-size:32px;margin:0;letter-spacing:5px;color:#efe2d5}header b{color:#ff6756}.tag{position:absolute;right:64px;top:75px;font:15px monospace;letter-spacing:3px;color:#d2c9bf;text-align:right}.tag:after{content:"";display:block;width:78px;height:6px;background:repeating-linear-gradient(90deg,#d2c9bf 0 2px,transparent 2px 6px);margin:12px 0 0 auto}.rule{position:absolute;top:350px;left:70px;height:1px;width:185px;background:#b8a59a80}.rule:before{content:"";display:block;background:#ff7755;width:38px;height:3px}
footer{position:absolute;left:66px;right:66px;bottom:55px;font-family:monospace;color:#dbd1c4}.row{display:flex;align-items:flex-end;justify-content:space-between}.caption{font-size:15px;letter-spacing:3px;color:#baa99a}.phase{margin-top:9px;font:600 25px sans-serif;letter-spacing:4px}.dot{display:inline-block;width:9px;height:9px;background:#ff7647;margin-right:15px;vertical-align:middle}.clock{font-size:25px;letter-spacing:2px}.track{background:#c7ad9645;height:2px;margin:21px 0 10px}.fill{width:100%;height:2px;background:#fa9467;transform-origin:left}.scale{display:flex;justify-content:space-between;font-size:13px;letter-spacing:2px}
</style>
<script type="importmap">{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js","three/addons/":"https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/"}}</script>
</head>
<body><main><canvas id="view"></canvas><header><small>16 — 测试 · 三维场景</small><h1>火山喷发</h1><p><b>岩浆</b>、火山灰与烟雾</p></header><div class="tag">FIELD ATLAS / GEO</div><div class="rule"></div>
<footer><div class="row"><div><div class="caption">VOLCANOLOGY &nbsp;/&nbsp; OBS. 016</div><div class="phase"><i class="dot"></i><span id="phase"></span></div></div><div class="clock" id="clock"></div></div><div class="track"><div class="fill" id="fill"></div></div><div class="scale"><span>00</span><span>02</span><span>04</span><span>06</span><span>08</span><span>10 S</span></div></footer></main>
<script type="module">
import * as T from 'three';
window.DUR=10;
const R=new T.WebGLRenderer({canvas:document.querySelector('#view'),antialias:false,preserveDrawingBuffer:true});R.setSize(810,1080,false);
const scene=new T.Scene(),cam=new T.PerspectiveCamera(38,.75,.15,120),rt=new T.WebGLRenderTarget(810,1080);rt.depthTexture=new T.DepthTexture(810,1080);
let seed=16419;function rand(){seed=(Math.imul(1664525,seed)+1013904223)>>>0;return seed/4294967296}
const N=64,bytes=new Uint8Array(N**3);for(let i=0;i<bytes.length;i++)bytes[i]=rand()*256;
const tex=new T.Data3DTexture(bytes,N,N,N);tex.format=T.RedFormat;tex.type=T.UnsignedByteType;tex.minFilter=tex.magFilter=T.LinearFilter;tex.wrapS=tex.wrapT=tex.wrapR=T.RepeatWrapping;tex.unpackAlignment=1;tex.needsUpdate=true;
const noise=`
precision highp sampler3D;uniform sampler3D noiseMap;
float n(vec3 p){return texture(noiseMap,p/64.).r;}
float fb(vec3 p){return .54*n(p)+.27*n(p*2.03+11.)+.13*n(p*4.09+23.)+.06*n(p*8.1);}
`;
const S=Math.sin,C=Math.cos,pi=Math.PI;
function rough(a,r){return .043*S(7*a+.22*r)+.031*C(13*a-.42*r)+.023*S(22*a+.67*r)+.014*S(41*a+C(r*.7))}
function height(r,a){let k=rough(a,r);if(r<.59)return 3.61+.36*(r/.59)**3+.1*S(a*5)*r+.04*S(13*a)*r;
let d=r-.59;return 3.97*Math.exp(-.255*d-.012*d*d)+k*Math.min(4,d*5)+(.055*S(r*7+6*a)+.045*C(r*3-19*a))*Math.min(1,d)+.07*S(5*a)*Math.exp(-d)}
let pos=[],idx=[];const A=320,B=192;
for(let j=0;j<=B;j++){let r=.001+13*(j/B)**1.28;for(let i=0;i<=A;i++){let a=i/A*pi*2;pos.push(r*C(a),height(r,a),r*S(a));if(i<A&&j<B){let k=j*(A+1)+i;idx.push(k,k+1,k+A+1,k+1,k+A+2,k+A+1)}}}
const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(pos,3));g.setIndex(idx);g.computeVertexNormals();
const rock=new T.ShaderMaterial({uniforms:{noiseMap:{value:tex},tm:{value:0}},vertexShader:`varying vec3 P,V;void main(){P=position;V=normal;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,fragmentShader:noise+`
varying vec3 P,V;uniform float tm;
void main(){float r=length(P.xz),a=atan(P.z,P.x);float grain=fb(P*9.),grit=n(P*100.);vec3 norm=normalize(V+vec3(grain-.5,.0,n(P*22.)-.5)*.45);
float light=clamp(dot(norm,normalize(vec3(-1.,.6,-.7)))*.5+.5,0.,1.);
vec3 col=mix(vec3(.072,.069,.096),vec3(.41,.286,.248),light*light)*(.59+.75*grain+.18*grit);
float groove=abs(sin(a*11.+.8*sin(r*2.2+a*5.)+.5*sin(a*7.+r)+.22*(grain-.5)));
float lengthMask=smoothstep(4.8,1.,r+1.3*sin(a*7.)+.55*cos(a*13.));
float lava=exp(-groove*(25.+10.*r))*lengthMask*smoothstep(3.,.4,r*.54);
col+=vec3(.98,.25,.035)*lava*(.55+.65*grain);
col+=vec3(.54,.105,.014)*exp(-max(0.,r-.6)*3.)*(.4+.6*grain);
if(r<.54){float crust=smoothstep(.37,.57,fb(P*16.+vec3(tm*.45,0.,0.)));col=mix(vec3(.84,.19,.035),vec3(1.,.86,.30),crust);}
gl_FragColor=vec4(col,1.);}`.replace('smoothstep(4.8,1.,r+1.3*sin(a*7.)+.55*cos(a*13.))','(1.-smoothstep(1.,4.8,r+1.3*sin(a*7.)+.55*cos(a*13.)))').replace('smoothstep(3.,.4,r*.54)','(1.-smoothstep(.4,3.,r*.54))')});
scene.add(new T.Mesh(g,rock));
// Ballistic clasts and short incandescent wakes.
const count=2300,parts=[];for(let i=0;i<count;i++){let b=rand()*11.3-.45,a=rand()*2*pi,v=.25+2.15*rand()**1.45,vy=2.1+rand()*4.65,ar=rand()*6.28,r=rand()*.46;parts.push([b,C(a)*v,vy,S(a)*v,r*C(ar),r*S(ar),rand()**2,rand()])}
const pp=new Float32Array(count*3),sz=new Float32Array(count),heat=new Float32Array(count),lines=new Float32Array(count*6),lg=new T.BufferGeometry(),pg=new T.BufferGeometry();pg.setAttribute('position',new T.BufferAttribute(pp,3));pg.setAttribute('size',new T.BufferAttribute(sz,1));pg.setAttribute('heat',new T.BufferAttribute(heat,1));lg.setAttribute('position',new T.BufferAttribute(lines,3));
const sparks=new T.Points(pg,new T.ShaderMaterial({vertexShader:`attribute float size,heat;varying float H;void main(){H=heat;vec4 p=modelViewMatrix*vec4(position,1.);gl_PointSize=clamp(size*92./-p.z,1.,19.);gl_Position=projectionMatrix*p;}`,fragmentShader:`varying float H;void main(){float d=length(gl_PointCoord-.5)*2.;if(d>1.)discard;gl_FragColor=vec4(mix(vec3(1.,.18,.018),vec3(1.,.96,.52),H*(1.-d*d)),1.);}`}));sparks.frustumCulled=false;scene.add(sparks);const tails=new T.LineSegments(lg,new T.LineBasicMaterial({color:0xff7939,transparent:true,opacity:.62,depthWrite:false}));tails.frustumCulled=false;scene.add(tails);
const screen=new T.Scene(),ortho=new T.Camera(),U={img:{value:rt.texture},depthImg:{value:rt.depthTexture},noiseMap:{value:tex},invP:{value:cam.projectionMatrixInverse},cw:{value:cam.matrixWorld},eye:{value:cam.position},tm:{value:0}};
const post=new T.ShaderMaterial({uniforms:U,depthTest:false,depthWrite:false,vertexShader:`varying vec2 q;void main(){q=uv;gl_Position=vec4(position.xy,0.,1.);}`,fragmentShader:noise+`
varying vec2 q;uniform sampler2D img,depthImg;uniform mat4 invP,cw;uniform vec3 eye;uniform float tm;
float hash(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.54);}
vec3 sky(vec3 rd){
float h=rd.y;vec3 c=mix(vec3(.91,.56,.392),vec3(.195,.205,.306),smoothstep(-.12,.40,h));c=mix(c,vec3(.094,.126,.21),smoothstep(.21,.68,h));
float cloud=fb(vec3(rd.x*6.,h*30.,rd.z*4.+9.));c+=vec3(.16,.09,.07)*(cloud-.46);
float a=atan(rd.x,rd.z);for(int i=0;i<3;i++){float f=float(i);float ridge=-.09-.042*f+.026*sin(a*15.+f)+.017*sin(a*31.+2.*f)+.007*cos(a*67.+f);
c=mix(c,mix(vec3(.44,.337,.372),vec3(.235,.212,.267),f*.48),1.-smoothstep(ridge-.001,ridge+.001,h));}return c;}
float density(vec3 p){float y=p.y-3.73;if(y<0.)return 0.;
float top=min(4.12,.45+tm*1.05);float w=.27+.23*y+.16*smoothstep(2.,4.,y);
vec2 center=vec2(.105*y*y+.104*sin(y*2.-tm*1.3)*min(1.,y),.15*sin(y*1.8-tm*.85));
vec2 dx=p.xz-center;float rad=length(dx)/w;
if(rad>1.65||y>top+.6)return 0.;
vec3 u=vec3(dx.x,y-tm*.88,dx.y);u.x+=.22*sin(y*2.5-tm*2.+dx.y*2.);u.z+=.15*cos(dx.x*3.+y*2.-tm);
float k=fb(u*2.65+vec3(5.,2.,8.));
float edge=1.-rad+(k-.48)*2.85;return max(0.,edge)*smoothstep(-.02,.18,y)*(1.-smoothstep(top-.54,top+.55+(k-.5)*1.55,y))*2.9;}
void main(){vec4 v=invP*vec4(q*2.-1.,1.,1.);vec3 rd=normalize(mat3(cw)*v.xyz);float z=texture2D(depthImg,q).r;vec4 vz=invP*vec4(q*2.-1.,z*2.-1.,1.);
float end=length(vz.xyz/vz.w);vec3 col=z>.99999?sky(rd):texture2D(img,q).rgb;
vec3 lo=(vec3(-2.5,3.72,-2.45)-eye)/rd,hi=(vec3(4.3,8.7,2.45)-eye)/rd;
vec3 mn=min(lo,hi),mx=max(lo,hi);float st=max(0.,max(mn.x,max(mn.y,mn.z))),en=min(end,min(mx.x,min(mx.y,mx.z)));
float tr=1.;vec3 sum=vec3(0.);float stepL=.072;float s=st+stepL*hash(gl_FragCoord.xy);
for(int i=0;i<105;i++){if(s>en||tr<.014)break;vec3 p=eye+rd*s;float d=density(p);
if(d>.006){float y=p.y-3.72;float side=clamp(.51+(d-density(p+vec3(-.26,.19,-.12)))*.65,0.,1.);
vec3 ash=mix(vec3(.142,.131,.157),vec3(.55,.45,.428),side);
float hot=exp(-y*1.38-length(p.xz)*.45)*(.89+.13*sin(tm*5.));
ash=mix(ash,vec3(1.24,.47,.084),min(1.,hot*1.5));float alpha=1.-exp(-d*stepL*2.05);sum+=tr*alpha*ash;tr*=1.-alpha;}s+=stepL;}
col=col*tr+sum;vec3 delta=vec3(0.,3.99,0.)-eye;float dist=length(delta-rd*dot(rd,delta));col+=vec3(.20,.062,.009)*exp(-dist*dist*2.9)*(.6+.4*tr);
col*=1.-.14*dot(q-.5,q-.5)*2.;col*=mix(.48,1.,smoothstep(0.,.20,q.y));col+=(hash(gl_FragCoord.xy+13.)-.5)*.014;gl_FragColor=vec4(col,1.);}`});
screen.add(new T.Mesh(new T.PlaneGeometry(2,2),post));
window.seek=async t=>{t=Math.max(0,Math.min(10,t));const f=t/10;
cam.position.set(3.25-.65*f,6.95-.39*f,15.7-1.9*f);cam.lookAt(.12,3.96+.12*f,0);cam.updateMatrixWorld();rock.uniforms.tm.value=U.tm.value=t;
for(let i=0;i<count;i++){let [b,vx,vy,vz,ox,oz,size,h]=parts[i],u=t-b;let x=ox+vx*u,z=oz+vz*u,y=3.85+vy*u-4.05*u*u;
if(u<0||u>2.55||y<height(Math.hypot(x,z),Math.atan2(z,x))-.025||(b<.65&&h>.16))y=-150;
let j=i*3,k=i*6;pp[j]=lines[k]=x;pp[j+1]=lines[k+1]=y;pp[j+2]=lines[k+2]=z;let dt=.024+.025*h;lines[k+3]=x-vx*dt;lines[k+4]=y-(vy-8.1*u)*dt;lines[k+5]=z-vz*dt;sz[i]=.21+size*.99;heat[i]=.56+.44*h;}
for(let a of Object.values(pg.attributes))a.needsUpdate=true;lg.attributes.position.needsUpdate=true;
R.setRenderTarget(rt);R.render(scene,cam);R.setRenderTarget(null);R.render(screen,ortho);document.querySelector('#fill').style.transform='scaleX('+f+')';document.querySelector('#clock').textContent=t.toFixed(2).padStart(5,'0')+' s';document.querySelector('#phase').textContent=t<.8?'火口辉光':t<4?'熔岩喷发':'灰柱上升';};
await document.fonts.ready;await window.seek(0);window.READY=true;
</script></body></html>
```