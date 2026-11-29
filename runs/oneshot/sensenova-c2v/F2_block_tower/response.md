

```html
<!DOCTYPE html>
<html lang="zh">
<head>
<meta charset="utf-8">
<style>
 html,body{margin:0;padding:0;overflow:hidden;background:#000;width:100vw;height:100vh;}
 #c{display:block;}
 .ui{position:fixed;left:42px;top:34px;z-index:10;color:#fff;
     font-family:"PingFang SC","Microsoft YaHei","Hiragino Sans GB",sans-serif;}
 .kicker{font-size:21px;letter-spacing:1.5px;opacity:.82;}
 h1{margin:10px 0 8px;font-size:66px;font-weight:800;letter-spacing:3px;
    text-shadow:0 2px 14px rgba(0,0,0,.7);}
 .sub{font-size:31px;opacity:.95;text-shadow:0 2px 10px rgba(0,0,0,.6);}
 .hl{color:#ff2b2b;font-weight:800;}
</style>
</head>
<body>
<canvas id="c"></canvas>
<div class="ui">
 <div class="kicker">17 — 测试 · 三维场景</div>
 <h1>积木倒塌</h1>
 <div class="sub">一颗<span class="hl">发光球</span>撞倒整座塔</div>
</div>

<script type="importmap">
{"imports":{
 "three":"https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js",
 "three/addons/":"https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/",
 "cannon-es":"https://cdn.jsdelivr.net/npm/cannon-es@0.20.0/dist/cannon-es.js"
}}
</script>

<script type="module">
import * as THREE from 'three';
import * as CANNON from 'cannon-es';

const W=1080, H=1440, FPS=60, DUR=8;
const NF=Math.round(DUR*FPS)+1;

/* ---------- renderer / scene ---------- */
const canvas=document.getElementById('c');
const renderer=new THREE.WebGLRenderer({canvas,antialias:true});
renderer.setPixelRatio(1);
renderer.setSize(W,H);
renderer.shadowMap.enabled=true;
renderer.shadowMap.type=THREE.PCFSoftShadowMap;
renderer.toneMapping=THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure=1.1;

const scene=new THREE.Scene();
scene.background=new THREE.Color(0x0a0a0b);
scene.fog=new THREE.Fog(0x0a0a0b,26,80);

const camera=new THREE.PerspectiveCamera(45,W/H,0.1,200);
camera.position.set(13.5,6.6,3.2);
camera.lookAt(0,3.3,-0.2);

/* ---------- lights ---------- */
const hemi=new THREE.HemisphereLight(0xffffff,0x202020,0.55);
scene.add(hemi);
const sun=new THREE.DirectionalLight(0xffffff,1.3);
sun.position.set(7,16,6);
sun.castShadow=true;
sun.shadow.mapSize.set(2048,2048);
sun.shadow.bias=-0.0004;
sun.shadow.camera.near=0.5; sun.shadow.camera.far=60;
sun.shadow.camera.left=-16;sun.shadow.camera.right=16;
sun.shadow.camera.top=16;sun.shadow.camera.bottom=-16;
scene.add(sun);

/* ---------- checkerboard floor ---------- */
function checkerTex(){
  const s=512, cv=document.createElement('canvas'); cv.width=cv.height=s;
  const g=cv.getContext('2d'); const n=2, cell=s/n;
  for(let i=0;i<n;i++)for(let j=0;j<n;j++){
    g.fillStyle=((i+j)%2===0)?'#d9d6cf':'#1a1a1a';
    g.fillRect(i*cell,j*cell,cell,cell);
  }
  const t=new THREE.CanvasTexture(cv);
  t.wrapS=t.wrapT=THREE.RepeatWrapping;
  t.colorSpace=THREE.SRGBColorSpace;
  t.repeat.set(30,30); t.anisotropy=8;
  return t;
}
const floor=new THREE.Mesh(
  new THREE.PlaneGeometry(70,70),
  new THREE.MeshStandardMaterial({map:checkerTex(),roughness:0.82,metalness:0.0})
);
floor.rotation.x=-Math.PI/2; floor.receiveShadow=true;
scene.add(floor);

/* ---------- materials ---------- */
const matWhite=new THREE.MeshStandardMaterial({color:0xefeade,roughness:0.55});
const matBlack=new THREE.MeshStandardMaterial({color:0x1c1c1e,roughness:0.55});
const unitBox=new THREE.BoxGeometry(1,1,1);

/* ---------- physics world ---------- */
const world=new CANNON.World();
world.gravity.set(0,-10,0);
world.solver.iterations=30;
world.defaultContactMaterial.friction=0.5;

const mGround=new CANNON.Material('ground');
const mWood  =new CANNON.Material('wood');
const mBall  =new CANNON.Material('ball');
world.addContactMaterial(new CANNON.ContactMaterial(mGround,mWood,{friction:0.6,restitution:0.1}));
world.addContactMaterial(new CANNON.ContactMaterial(mWood,mWood,{friction:0.45,restitution:0.12}));
world.addContactMaterial(new CANNON.ContactMaterial(mBall,mWood,{friction:0.25,restitution:0.35}));
world.addContactMaterial(new CANNON.ContactMaterial(mBall,mGround,{friction:0.15,restitution:0.3}));

const groundBody=new CANNON.Body({mass:0,shape:new CANNON.Plane(),material:mGround});
groundBody.quaternion.setFromEuler(-Math.PI/2,0,0);
world.addBody(groundBody);

/* ---------- build tower ---------- */
const objs=[];   // {mesh, body}
function addBlock(cx,cy,cz,sx,sy,sz,isWhite){
  const mesh=new THREE.Mesh(unitBox, isWhite?matWhite:matBlack);
  mesh.scale.set(sx,sy,sz);
  mesh.castShadow=true; mesh.receiveShadow=true;
  scene.add(mesh);
  const body=new CANNON.Body({
    mass:1, shape:new CANNON.Box(new CANNON.Vec3(sx/2,sy/2,sz/2)), material:mWood
  });
  body.position.set(cx,cy,cz);
  world.addBody(body);
  objs.push({mesh,body});
}

const BH=0.4;
// 4 columns, 8 blocks high
const col=[[-0.55,-0.55],[0.55,-0.55],[-0.55,0.55],[0.55,0.55]];
for(let c=0;c<col.length;c++){
  for(let i=0;i<8;i++){
    const white=((i+c)%2===0);
    addBlock(col[c][0], 0.2+i*BH, col[c][1], 1.0,BH,1.0, white);
  }
}
// bridge beams on top (y from 3.2)
addBlock(0,3.4,-0.55,2.3,BH,0.9,true);
addBlock(0,3.4, 0.55,2.3,BH,0.9,false);
// second tier: 4 short columns (4 blocks)
for(let c=0;c<col.length;c++){
  for(let i=0;i<4;i++){
    const white=((i+c+1)%2===0);
    addBlock(col[c][0], 3.6+0.2+i*BH, col[c][1], 1.0,BH,1.0, white);
  }
}

/* ---------- glowing ball ---------- */
const BALL_R=0.6;
const ballMesh=new THREE.Mesh(
  new THREE.SphereGeometry(BALL_R,48,32),
  new THREE.MeshStandardMaterial({color:0xffffff,emissive:0xffffff,emissiveIntensity:2.4,roughness:0.3})
);
ballMesh.castShadow=true;
scene.add(ballMesh);

const ballLight=new THREE.PointLight(0xfff4e0, 70, 70, 2);
ballLight.castShadow=true;
ballLight.shadow.mapSize.set(1024,1024);
ballLight.shadow.bias=-0.0008;
ballLight.shadow.camera.near=0.1;
ballLight.shadow.camera.far=70;
ballMesh.add(ballLight);

function glowTex(){
  const s=128,cv=document.createElement('canvas');cv.width=cv.height=s;
  const g=cv.getContext('2d');
  const gr=g.createRadialGradient(s/2,s/2,0,s/2,s/2,s/2);
  gr.addColorStop(0,'rgba(255,255,255,1)');
  gr.addColorStop(0.25,'rgba(255,245,225,0.55)');
  gr.addColorStop(1,'rgba(255,240,210,0)');
  g.fillStyle=gr;g.fillRect(0,0,s,s);
  const t=new THREE.CanvasTexture(cv);t.colorSpace=THREE.SRGBColorSpace;return t;
}
const sprite=new THREE.Sprite(new THREE.SpriteMaterial({
  map:glowTex(),blending:THREE.AdditiveBlending,depthWrite:false,transparent:true,opacity:0.75
}));
sprite.scale.set(3.4,3.4,3.4);
ballMesh.add(sprite);

const ballBody=new CANNON.Body({mass:12,shape:new CANNON.Sphere(BALL_R),material:mBall});
ballBody.position.set(0,BALL_R,-4.2);
ballBody.velocity.set(0,0,3.6);
ballBody.angularVelocity.set(3.6/BALL_R,0,0);
world.addBody(ballBody);

/* ---------- precompute the whole simulation (deterministic) ---------- */
const dt=1/FPS;
const NB=objs.length;
const poses=new Float32Array(NB*NF*7);
const ballPose=new Float32Array(NF*7);
for(let f=0;f<NF;f++){
  for(let i=0;i<NB;i++){
    const b=objs[i].body, o=f*NB*7+i*7;
    poses[o]=b.position.x;poses[o+1]=b.position.y;poses[o+2]=b.position.z;
    poses[o+3]=b.quaternion.x;poses[o+4]=b.quaternion.y;
    poses[o+5]=b.quaternion.z;poses[o+6]=b.quaternion.w;
  }
  const bo=f*7;
  ballPose[bo]=ballBody.position.x;ballPose[bo+1]=ballBody.position.y;ballPose[bo+2]=ballBody.position.z;
  ballPose[bo+3]=ballBody.quaternion.x;ballPose[bo+4]=ballBody.quaternion.y;
  ballPose[bo+5]=ballBody.quaternion.z;ballPose[bo+6]=ballBody.quaternion.w;
  if(f<NF-1) world.step(dt);
}

/* ---------- apply frame ---------- */
function apply(idx){
  for(let i=0;i<NB;i++){
    const o=idx*NB*7+i*7, m=objs[i].mesh;
    m.position.set(poses[o],poses[o+1],poses[o+2]);
    m.quaternion.set(poses[o+3],poses[o+4],poses[o+5],poses[o+6]);
  }
  const bo=idx*7;
  ballMesh.position.set(ballPose[bo],ballPose[bo+1],ballPose[bo+2]);
  ballMesh.quaternion.set(ballPose[bo+3],ballPose[bo+4],ballPose[bo+5],ballPose[bo+6]);
}

window.DUR=DUR;
window.seek=async (t)=>{
  let idx=Math.round(t*FPS);
  if(idx<0)idx=0; if(idx>NF-1)idx=NF-1;
  apply(idx);
  renderer.render(scene,camera);
};

document.fonts.ready.then(()=>{
  apply(0);
  renderer.render(scene,camera);
  window.READY=true;
});
</script>
</body>
</html>
```