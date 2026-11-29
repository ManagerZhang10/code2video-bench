```html
<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=1080,initial-scale=1">
<title>光线追踪 · 光学渲染</title>
<style>
*{box-sizing:border-box}html,body{width:1080px;height:1440px;overflow:hidden;margin:0}body{background:#f3f1e9;color:#232a29;font-family:"Noto Sans CJK SC","Microsoft YaHei",sans-serif}
header{height:292px;padding:44px 54px 0;position:relative}.eyebrow{font-size:22px;letter-spacing:3px;font-weight:600}.eyebrow:before{content:"";display:inline-block;width:15px;height:15px;margin-right:16px;background:#c64d39}
h1{font-size:100px;line-height:1.12;letter-spacing:-5px;margin:14px 0 9px}.sub{font-size:31px;letter-spacing:3px}.sub b{color:#bc4937}
.stamp{position:absolute;right:53px;top:48px;font:15px/1.65 monospace;letter-spacing:2px;text-align:right}.stamp b{font:42px/1.3 Georgia,serif;letter-spacing:-2px;display:block}
main{position:relative;height:922px;margin:0 26px;border:1px solid #47524e;overflow:hidden;background:#777}canvas{width:100%;height:100%;display:block}
.label,.orbit{position:absolute;font:15px monospace;letter-spacing:1.5px;color:white;background:#24302fe8;padding:10px 15px}.label{left:19px;top:19px}.orbit{bottom:19px;right:19px}.dot{display:inline-block;width:8px;height:8px;background:#f4946c;border-radius:50%;margin-right:9px}
footer{padding:28px 52px 0}.materials{display:flex;align-items:center;justify-content:space-between}.item{display:flex;align-items:center;gap:15px}.item b{font-size:24px;letter-spacing:1px}.item small{font:14px monospace;display:block;letter-spacing:1px;color:#656c66;margin-top:4px}.icon{width:42px;height:42px;border-radius:50%;border:1px solid #555}.glass{background:radial-gradient(circle at 30% 23%,white 3%,transparent 10%),radial-gradient(circle at 64% 70%,#fafffd,#c8dbd9 47%,#869694 75%,#ecf6f1 84%,#71817e)}.metal{background:linear-gradient(158deg,#ebeee5 12%,#677671 40%,#f9f4dd 47%,#293330 49%,#abb3a9 74%,#414c48)}.lamp{border-radius:3px;height:27px;background:#fff9df;transform:skew(-17deg)}
.track{height:17px;margin-top:28px;border-top:1px solid #69736d;position:relative;background:repeating-linear-gradient(90deg,#737d76 0 1px,transparent 1px 5%);background-size:100% 7px;background-repeat:no-repeat}#cursor{position:absolute;width:4px;height:16px;background:#c44d39;top:-5px}.ticks{display:flex;justify-content:space-between;font:15px monospace;letter-spacing:1px;color:#4a534e}
</style>
</head>
<body>
<header><div class="eyebrow">11 — 测试 · 光学渲染</div><h1>光线追踪</h1><div class="sub">反射、折射与<b>焦散</b></div><div class="stamp">OPTICS LAB<br>RENDER STUDIES<b>Fig. 11</b></div></header>
<main><canvas id="view" width="1026" height="920"></canvas><div class="label"><span class="dot"></span>STUDIO / 01</div><div class="orbit">ORBIT &nbsp;<span id="deg">000.0</span>°</div></main>
<footer><div class="materials"><div class="item"><i class="icon glass"></i><div><b>光学玻璃</b><small>IOR &nbsp;1.52</small></div></div><div class="item"><i class="icon metal"></i><div><b>抛光金属</b><small>MIRROR &nbsp;0.98</small></div></div><div class="item"><i class="icon lamp"></i><div><b>矩形面光源</b><small>AREA EMITTER</small></div></div></div><div class="track"><i id="cursor"></i></div><div class="ticks"><span>0°</span><span>CAMERA AZIMUTH</span><span>180°</span></div></footer>
<script>
const gl=view.getContext('webgl2',{alpha:false,antialias:false,preserveDrawingBuffer:true});
function shader(type,s){let sh=gl.createShader(type);gl.shaderSource(sh,s);gl.compileShader(sh);if(!gl.getShaderParameter(sh,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(sh));return sh}
const prog=gl.createProgram();
gl.attachShader(prog,shader(gl.VERTEX_SHADER,`#version 300 es
void main(){vec2 p=vec2(float((gl_VertexID<<1)&2),float(gl_VertexID&2));gl_Position=vec4(p*2.-1.,0.,1.);}`));
gl.attachShader(prog,shader(gl.FRAGMENT_SHADER,`#version 300 es
precision highp float;
out vec4 color;
uniform float angle;
const vec3 G=vec3(-1.24,1.03,0.23), M=vec3(1.24,0.92,-0.22), L=vec3(-3.4,5.4,-3.3);
const float rg=1.03,rm=.92;
float sphere(vec3 o,vec3 d,vec3 c,float r){
vec3 v=c-o;float b=dot(v,d),h=r*r-dot(v,v)+b*b;if(h<=0.)return 1e4;
float t=b-sqrt(h);return t>.001?t:1e4;}
float shadow(vec3 p,vec3 c,float r){
vec3 l=normalize(L-p),q=c-p;float k=dot(q,l);
float w=.045+.19*max(k,0.);return mix(1.,smoothstep(r-w,r+w,length(q-l*k)),smoothstep(-.15,.25,k));}
vec3 ground(vec3 p,float dist){
vec2 uv=p.xz/0.92+vec2(.27,.14);
float a=clamp(.002*dist,.002,.19);
vec2 s=smoothstep(vec2(-a),vec2(a),sin(3.14159*uv));float ch=mix(s.x,1.-s.x,s.y);
vec3 tile=mix(vec3(.087,.132,.14),vec3(.71,.675,.57),ch);
vec3 dl=L-p;float illum=27.*max(normalize(dl).y,0.)/dot(dl,dl);
float sg=shadow(p,G,rg),sm=shadow(p,M,rm);
float ao=(1.-.58*exp(-2.8*length(p.xz-G.xz)))*(1.-.69*exp(-3.*length(p.xz-M.xz)));
vec2 axis=normalize(G.xz-L.xz),q=p.xz-G.xz-axis*.78;
vec2 f=vec2(dot(q,axis)/.75,dot(q,vec2(-axis.y,axis.x))/.51);
float r=length(f),phi=atan(f.y,f.x+.0001);
float rim=.72+.17*cos(3.*phi)-.07*cos(2.*phi);
float flux=2.25*exp(-3.6*r*r)+2.8*exp(-98.*(r-rim)*(r-rim))*exp(-.65*r*r);
return tile*ao*(vec3(.215,.24,.26)+illum*vec3(1.23,1.13,.98)*sm*mix(.13,1.,sg))+tile*vec3(1.29,1.30,1.10)*flux*sm;}
vec3 env(vec3 o,vec3 d){
float fl=d.y<-.0001?-o.y/d.y:1e4;
float b=dot(o.xz,d.xz),a=max(dot(d.xz,d.xz),.00001);
float wall=(-b+sqrt(max(0.,b*b-a*(dot(o.xz,o.xz)-100.))))/a;
float lt=(L.y-o.y)/(abs(d.y)<.00001?.00001:d.y);
vec3 lp=o+d*lt;
if(lt>0.&&lt<min(fl,wall)&&all(lessThan(abs(lp.xz-L.xz),vec2(1.35,.93))))return vec3(8.,7.4,6.);
if(fl<wall)return ground(o+d*fl,fl);
vec3 p=o+wall*d;
if(p.y>5.6){
vec2 roof=o.xz+d.xz*((5.6-o.y)/max(.00001,d.y));
float ribs=smoothstep(.025,.055,abs(fract(roof.x/3.8)-.5));
return mix(vec3(.069,.089,.095),vec3(.38,.44,.45)*(.74+.26*cos(roof.x*1.65)),ribs);}
float th=atan(p.z,p.x),u=fract(th*1.591549+.2)-.5;
vec3 plaster=mix(vec3(.214,.28,.27),vec3(.52,.399,.278),.5+.5*sin(th*3.));
float arch=max(abs(u)-.312,max(.66-p.y,p.y-2.59-2.6*sqrt(max(0.,.312*.312-u*u))));
float win=1.-smoothstep(-.004,.004,arch);
vec3 sky=mix(vec3(1.16,1.23,1.14),vec3(.45,.77,.90),smoothstep(.77,3.4,p.y));
float panes=smoothstep(.006,.011,abs(u))*smoothstep(.014,.028,abs(p.y-2.53));
vec3 pane=mix(vec3(.125,.17,.17),sky,panes);
vec3 res=mix(mix(vec3(.66,.59,.47),plaster,smoothstep(.01,.042,arch)),pane,win);
if(p.y<.54)res=mix(vec3(.123,.157,.15),vec3(.38,.39,.32),smoothstep(.42,.51,p.y));
return res;}
vec3 trace(vec3 o,vec3 d){
vec3 acc=vec3(0),weight=vec3(1);
for(int i=0;i<5;i++){
float g=sphere(o,d,G,rg),m=sphere(o,d,M,rm);
if(min(g,m)>9999.)break;
bool glass=g<m;vec3 p=o+d*min(g,m),n=normalize(p-(glass?G:M));
if(!glass){d=reflect(d,n);o=p+d*.002;weight*=vec3(.949,.969,.98);}
else{
vec3 refl=reflect(d,n);float fr=.043+.957*pow(1.-clamp(dot(-d,n),0.,1.),5.);
vec3 reflected=env(p,refl);float mt=sphere(p,refl,M,rm);
if(mt<9999.){vec3 mp=p+mt*refl;reflected=.97*env(mp,reflect(refl,normalize(mp-M)));}
acc+=weight*fr*reflected;
vec3 inside=refract(d,n,1./1.52);
float chord=-2.*dot(p-G,inside);
vec3 exitP=p+chord*inside;
d=refract(inside,-normalize(exitP-G),1.52);
weight*=(1.-fr)*exp(-vec3(.105,.023,.035)*chord);
o=exitP+d*.003;
}}
return acc+weight*env(o,d);}
void main(){
float side=sin(angle);
float elevation=.342+.40*pow(abs(side),4.);
vec3 eye=vec3(6.08*cos(elevation)*side,.96+6.08*sin(elevation),6.08*cos(elevation)*cos(angle));
vec3 fw=normalize(vec3(0,.96,0)-eye),rt=normalize(cross(fw,vec3(0,1,0))),up=cross(rt,fw);
vec2 uv=(gl_FragCoord.xy-.5*vec2(1026,920))/920.;
vec3 c=vec3(0);
for(int i=0;i<2;i++){vec2 v=uv+(float(i)-.5)*vec2(.69,.48)/920.;
c+=.5*trace(eye,normalize(fw*1.085+v.x*rt+v.y*up));}
c*=1.04-.19*dot(uv,uv);c=c*(2.51*c+.03)/(c*(2.43*c+.59)+.14);
color=vec4(pow(clamp(c,0.,1.),vec3(.4545)),1.);
}`));
gl.linkProgram(prog);if(!gl.getProgramParameter(prog,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(prog));gl.useProgram(prog);const ang=gl.getUniformLocation(prog,'angle');
window.DUR=10;window.seek=async(t)=>{let u=Math.min(1,Math.max(0,t/10));let f=u-Math.sin(2*Math.PI*u)*.05;gl.uniform1f(ang,(f-.084)*Math.PI);gl.viewport(0,0,1026,920);gl.drawArrays(gl.TRIANGLES,0,3);gl.finish();deg.textContent=(f*180).toFixed(1).padStart(5,'0');cursor.style.left=`calc(${f*100}% - 2px)`};
document.fonts.ready.then(async()=>{await window.seek(0);window.READY=true});
</script></body></html>
```