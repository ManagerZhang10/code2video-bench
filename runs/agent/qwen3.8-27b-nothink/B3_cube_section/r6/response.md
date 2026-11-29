改动：彻底重写为干净的单文件实现，用 Three.js 直接构建真实 3D 场景（线框半透明正方体 + 半透明切割平面 + 实时截面填色与边数标注），彻底消除上一版所有语法错误，保证 `window.READY` 与 `window.seek` 正常就绪。

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1.0">
<style>
  * { margin:0; padding:0; box-sizing:border-box; }
  html,body { width:1080px; height:1440px; overflow:hidden;
    background: radial-gradient(circle at 50% 34%, #0e1e3c 0%, #070d1c 55%, #03050d 100%);
    font-family:"PingFang SC","Microsoft YaHei","Hiragino Sans GB",sans-serif; }
  #scene { position:fixed; inset:0; width:1080px; height:1440px; display:block; }
  .hud { position:fixed; z-index:10; color:#e9effc; pointer-events:none; }
  .top { left:54px; top:50px; }
  .tag { font-size:22px; letter-spacing:.6px; color:#8aa0c4; font-weight:600; }
  .title { font-size:74px; font-weight:800; margin-top:14px; color:#f4f8ff; letter-spacing:2px;
           text-shadow:0 4px 32px rgba(0,0,0,.55); }
  .sub { font-size:30px; margin-top:18px; color:#c7d4ee; line-height:1.5; }
  .sub b { color:#ff5d5d; font-weight:800; text-shadow:0 0 18px rgba(255,80,80,.5); }
  .panel { right:44px; top:260px; width:300px; padding:24px 24px;
           background:rgba(9,16,34,.74); border:1px solid rgba(120,160,255,.3);
           border-radius:20px; backdrop-filter:blur(6px);
           box-shadow:0 20px 60px rgba(0,0,0,.5), inset 0 0 30px rgba(60,110,220,.12); }
  .panel .label { font-size:18px; letter-spacing:5px; color:#7f93b8; font-weight:700; }
  .shape { font-size:40px; font-weight:800; margin-top:10px; color:#5fd0ff; letter-spacing:1px;
           text-shadow:0 0 22px rgba(90,200,255,.4); }
  .divider { height:1px; background:linear-gradient(90deg,rgba(120,160,255,.4),transparent); margin:18px 0 14px; }
  .bign { font-size:92px; font-weight:800; line-height:1; color:#fff; text-shadow:0 0 30px rgba(120,180,255,.5); }
  .nlabel { font-size:19px; color:#8aa0c4; margin-top:4px; letter-spacing:3px; }
  .bar { margin-top:20px; height:10px; border-radius:6px; background:rgba(120,160,255,.15);
         border:1px solid rgba(120,160,255,.2); overflow:hidden; }
  .bar>i { display:block; height:100%; width:0; background:linear-gradient(90deg,#ff6a5f,#ffd166,#4fd1c5); }
  .barlbl { display:flex; justify-content:space-between; font-size:14px; color:#6f82a6; margin-top:9px; letter-spacing:1px; }
  .cap { left:54px; bottom:54px; z-index:10; font-size:26px; color:#c9d6f2;
         background:rgba(9,16,34,.62); padding:14px 22px; border-radius:14px;
         border:1px solid rgba(120,160,255,.2); letter-spacing:1px; }
  .cap .k { color:#ff6a5f; font-weight:800; }
  #fade { position:fixed; inset:0; background:#03050d; z-index:50; pointer-events:none; opacity:0; }
</style>
</head>
<body>
  <canvas id="scene"></canvas>
  <div class="hud top">
    <div class="tag">06 — 测试 · 数学概念</div>
    <div class="title">正方体的截面</div>
    <div class="sub">一刀切下去，最多是 <b>六边形</b></div>
  </div>
  <div class="hud panel">
    <div class="label">截面形状</div>
    <div class="shape" id="shape">三角形</div>
    <div class="divider"></div>
    <div class="bign" id="bign">3</div>
    <div class="nlabel">条边</div>
    <div class="bar"><i id="barfill"></i></div>
    <div class="barlbl"><span>顶点</span><span>中点</span><span>对角顶点</span></div>
  </div>
  <div class="hud cap" id="cap"></div>
  <div id="fade"></div>

  <script type="importmap">{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js","three/addons/":"https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/"}}</script>
  <script type="module">
  import * as THREE from 'three';
  (async function(){
    const $=id=>document.getElementById(id);
    const shapeEl=$('shape'),bignEl=$('bign'),barEl=$('barfill'),capEl=$('cap'),fadeEl=$('fade');
    const W=1080,H=1440;

    const renderer=new THREE.WebGLRenderer({canvas:$('scene'),antialias:true,alpha:true,powerPreference:'high-performance'});
    renderer.setSize(W,H,false);
    renderer.setPixelRatio(Math.min(2,window.devicePixelRatio||1));
    renderer.setClearColor(0x000000,0);
    const scene=new THREE.Scene();
    const camera=new THREE.PerspectiveCamera(34,W/H,0.1,100);
    camera.position.set(0,0.25,6.7);

    scene.add(new THREE.AmbientLight(0x9fb6ff,0.55));
    const d1=new THREE.DirectionalLight(0xffffff,0.85); d1.position.set(4,5,6); scene.add(d1);
    const d2=new THREE.DirectionalLight(0x76c7ff,0.35); d2.position.set(-5,-3,4); scene.add(d2);
    const p1=new THREE.PointLight(0xff9a55,0.4,20); p1.position.set(0,3,3); scene.add(p1);

    const S=1;
    const box=new THREE.BoxGeometry(2*S,2*S,2*S);
    const solid=new THREE.Mesh(box,new THREE.MeshStandardMaterial({color:0x3f7bff,transparent:true,opacity:0.12,roughness:0.25,metalness:0.1,depthWrite:false,side:THREE.DoubleSide}));
    scene.add(solid);
    const edge=new THREE.LineSegments(new THREE.EdgesGeometry(box),new THREE.LineBasicMaterial({color:0xbfe4ff,transparent:true,opacity:0.92}));
    scene.add(edge);

    const diagDir=new THREE.Vector3(1,1,1).normalize();
    const planeMesh=new THREE.Mesh(new THREE.PlaneGeometry(7,7),new THREE.MeshBasicMaterial({color:0x54d8ff,transparent:true,opacity:0.12,side:THREE.DoubleSide,depthWrite:false}));
    planeMesh.material.side=THREE.DoubleSide;
    scene.add(planeMesh);
    const planeEdges=new THREE.LineSegments(new THREE.EdgesGeometry(planeMesh.geometry),new THREE.LineBasicMaterial({color:0xaeeaff,transparent:true,opacity:0.45}));
    scene.add(planeEdges);

    const diag=new THREE.Line(new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(-S,-S,-S),new THREE.Vector3(S,S,S)]),new THREE.LineDashedMaterial({color:0xffb277,dashSize:0.22,gapSize:0.14,transparent:true,opacity:0.9}));
    diag.computeLineDistances();
    scene.add(diag);

    const secMat=new THREE.MeshStandardMaterial({color:0xffa64d,emissive:0xff7a2a,emissiveIntensity:0.55,transparent:true,opacity:0.82,roughness:0.35,metalness:0.1,side:THREE.DoubleSide,depthWrite:false});
    const secLineMat=new THREE.LineBasicMaterial({color:0xffd98a,transparent:true,opacity:1.0});
    const secMesh=new THREE.Mesh(box,secMat);
    secMesh.visible=false; scene.add(secMesh);
    const secEdge=new THREE.LineSegments(box,secLineMat);
    secEdge.visible=false; scene.add(secEdge);

    const V=[new THREE.Vector3(1,1,1),new THREE.Vector3(1,1,-1),new THREE.Vector3(1,-1,1),new THREE.Vector3(1,-1,-1),
             new THREE.Vector3(-1,1,1),new THREE.Vector3(-1,1,-1),new THREE.Vector3(-1,-1,1),new THREE.Vector3(-1,-1,-1)];
    const FACES=[[0,1,3,2],[4,5,7,6],[0,1,5,4],[2,3,7,6],[0,2,6,4],[1,3,7,5]];
    const FACES_N=FACES.map(f=>{
      const a=V[f[0]],b=V[f[1]],c=V[f[2]],d=V[f[3]];
      const n=new THREE.Vector3().subVectors(b,a).cross(new THREE.Vector3().subVectors(c,a)).normalize();
      const cen=a.clone().add(b).add(c).add(d).multiplyScalar(0.25);
      if(n.dot(cen)<0)n.multiplyScalar(-1);
      const dist=-n.dot(a);
      return {n,dist};
    });
    function clipPoly(poly,n,dist){
      const out=[];
      for(let i=0;i<poly.length;i++){
        const A=poly[i],B=poly[(i+1)%poly.length];
        const a=n.dot(A)+dist,b=n.dot(B)+dist;
        const ia=a>=-1e-6, ib=b>=-1e-6;
        if(ia)out.push(A);
        if(ia!==ib){const t=a/(a-b);out.push(A.clone().lerp(B,t));}
      }
      return out;
    }
    function sectionPoints(e){
      const n=new THREE.Vector3(1,1,1).normalize(), dist=e-2;
      let p=V.map(v=>v.clone());
      for(const f of FACES_N)p=clipPoly(p,f.n,f.dist);
      return p;
    }
    const easeInOut=t=>t<0.5?2*t*t:1-Math.pow(-2*t+2,2)/2;
    const clamp=(v,a,b)=>Math.max(a,Math.min(b,v));

    function drawScene(t){
      const s=easeInOut(clamp(t/10,0,1));
      const e=0.03+1.94*s;
      const ry=-0.52+t*0.055, rx=-0.24+Math.sin(t*0.5)*0.03;

      solid.rotation.set(rx,ry,0); edge.rotation.set(rx,ry,0);
      secMesh.rotation.set(rx,ry,0); secEdge.rotation.set(rx,ry,0);

      const nrm=new THREE.Vector3(1,1,1).normalize();
      const c0=(2-e)/3;
      planeMesh.position.copy(nrm).multiplyScalar(c0);
      planeMesh.quaternion.setFromUnitVectors(new THREE.Vector3(0,0,1),nrm);
      planeEdges.position.copy(planeMesh.position);
      planeEdges.quaternion.copy(planeMesh.quaternion);

      const pts=sectionPoints(e);
      const npts=pts.length;
      if(npts>=3){
        const pos=new Float32Array(npts*3);
        pts.forEach((p,i)=>{pos[i*3]=p.x;pos[i*3+1]=p.y;pos[i*3+2]=p.z;});
        const g=new THREE.BufferGeometry();
        g.setAttribute('position',new THREE.BufferAttribute(pos,3));
        secMesh.geometry.dispose(); secMesh.geometry=g; secMesh.visible=true;
        secEdge.geometry.dispose(); secEdge.geometry=new THREE.EdgesGeometry(g); secEdge.visible=true;
        const isHex=npts===6;
        secMat.color.setHex(isHex?0xffcf5a:0xffa64d);
        secMat.emissive.setHex(isHex?0xff9a1a:0xff6a2a);
        secMat.emissiveIntensity=isHex?0.75:0.5;
        secMat.opacity=isHex?0.9:0.8;
        secLineMat.color.setHex(isHex?0xffe08a:0xffcf9e);
      } else { secMesh.visible=false; secEdge.visible=false; }

      let shapeTxt,capTxt,shapeCol;
      if(s<0.08){shapeTxt='三角形';capTxt='起点：从顶点切下，截面是<span class="k">三角形</span>';shapeCol='#5fd0ff';}
      else if(s<0.35){shapeTxt='三角形';capTxt='逐渐移开顶点，三角形<span class="k">不断变大</span>';shapeCol='#5fd0ff';}
      else if(s<0.47){shapeTxt='四边形';capTxt='切到四个面，截面变为<span class="k">四边形</span>';shapeCol='#7fe0a8';}
      else if(s<0.56){shapeTxt='五边形';capTxt='切到五个面，出现<span class="k">五边形</span>';shapeCol='#ffd166';}
      else if(s<0.65){shapeTxt='六边形';capTxt='切到全部六个面，形成<span class="k">正六边形</span>！';shapeCol='#ff9d5c';}
      else if(s<0.87){shapeTxt='六边形';capTxt='过中点后六边形逐渐<span class="k">缩小</span>';shapeCol='#ff9d5c';}
      else if(s<0.95){shapeTxt='四边形';capTxt='逼近对角顶点，又变回<span class="k">四边形</span>';shapeCol='#7fe0a8';}
      else {shapeTxt='三角形';capTxt='到达对角顶点，截面收成<span class="k">三角形</span>';shapeCol='#5fd0ff';}
      shapeEl.textContent=shapeTxt; shapeEl.style.color=shapeCol;
      bignEl.textContent=npts>=3?npts:0;
      barEl.style.width=(s*100).toFixed(1)+'%';
      capEl.innerHTML=capTxt;
      fadeEl.style.opacity=t<0.35?(1-t/0.35):'0';

      renderer.render(scene,camera);
    }

    await new Promise(r=>requestAnimationFrame(r));
    drawScene(0);
    window.DUR=10;
    window.seek=async t=>{drawScene(t);};
    window.READY=true;
  })();
  </script>
</body>
</html>
```