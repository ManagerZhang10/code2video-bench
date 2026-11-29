

改动：增大了鱼的尺寸和细节（添加眼睛、背鳍），美化礁石外观（添加珊瑚纹理），增强水下焦散和光线效果，加入悬浮微粒提升水下氛围。

```html
<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
body { margin: 0; overflow: hidden; width: 1080px; height: 1440px; }
canvas { display: block; width: 1080px; height: 1440px; }
</style>
</head>
<body>
<canvas id="c" width="1080" height="1440"></canvas>
<script>
(function(){
const W = 1080, H = 1440;
const canvas = document.getElementById('c');
const ctx = canvas.getContext('2d');

function mulberry32(a){return function(){a|=0;a=a+0x6D2B79F5|0;var t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296;}}
const rng = mulberry32(12345);

const N = 320;
const dt = 1/30;
const SIM_TIME = 10;
const NUM_FRAMES = Math.ceil(SIM_TIME / dt) + 1;

const MAX_SPEED = 130;
const MIN_SPEED = 55;
const PERCEPTION = 80;
const PERC_SQ = PERCEPTION * PERCEPTION;
const SEPARATION_DIST = 30;
const SEP_SQ = SEPARATION_DIST * SEPARATION_DIST;
const SEPARATION_FORCE = 2.5;
const ALIGNMENT_FORCE = 1.2;
const COHESION_FORCE = 0.9;

// Reef - large irregular formation
const reefs = [
    {x: 540, y: 700, r: 95},
    {x: 600, y: 730, r: 80},
    {x: 480, y: 740, r: 82},
    {x: 545, y: 660, r: 65},
    {x: 505, y: 780, r: 62},
    {x: 575, y: 790, r: 55},
    {x: 530, y: 630, r: 52},
    {x: 610, y: 680, r: 50},
    {x: 470, y: 690, r: 48},
];

const fish = [];
for(let i=0;i<N;i++){
    const x = -200 + rng() * 350;
    const y = 200 + rng() * 1040;
    const angle = (rng()-0.5)*0.6;
    const speed = 70 + rng()*50;
    const hueChoice = rng();
    fish.push({
        x, y,
        vx: Math.cos(angle)*speed,
        vy: Math.sin(angle)*speed,
        size: 6 + rng()*5,
        hue: hueChoice < 0.5 ? 160 + rng()*40 : (hueChoice < 0.8 ? 45 + rng()*20 : 200 + rng()*30),
        light: 50 + rng()*25,
        sat: 55 + rng()*25,
    });
}

// Particles (plankton/debris)
const particles = [];
const prng = mulberry32(99999);
for(let i=0;i<80;i++){
    particles.push({
        x: prng()*W,
        y: prng()*H,
        size: 1+prng()*3,
        speed: 5+prng()*15,
        drift: (prng()-0.5)*10,
        phase: prng()*Math.PI*2,
    });
}

// Pre-compute all frames
const frames = [];
for(let f=0; f<NUM_FRAMES; f++){
    const snap = new Float32Array(N*4);
    for(let i=0;i<N;i++){
        snap[i*4]=fish[i].x; snap[i*4+1]=fish[i].y;
        snap[i*4+2]=fish[i].vx; snap[i*4+3]=fish[i].vy;
    }
    frames.push(snap);
    
    const sepX=new Float32Array(N), sepY=new Float32Array(N);
    const alignX=new Float32Array(N), alignY=new Float32Array(N);
    const cohX=new Float32Array(N), cohY=new Float32Array(N);
    const nCount=new Int32Array(N);
    
    for(let i=0;i<N;i++){
        const fi=fish[i];
        let sx=0,sy=0,ax=0,ay=0,cx=0,cy=0,n=0;
        for(let j=0;j<N;j++){
            if(i===j) continue;
            const fj=fish[j];
            const dx=fj.x-fi.x, dy=fj.y-fi.y;
            const dSq=dx*dx+dy*dy;
            if(dSq<PERC_SQ && dSq>0){
                n++;
                if(dSq<SEP_SQ){
                    const d=Math.sqrt(dSq);
                    sx -= dx/d;
                    sy -= dy/d;
                }
                ax+=fj.vx; ay+=fj.vy;
                cx+=fj.x; cy+=fj.y;
            }
        }
        if(n>0){
            sepX[i]=sx; sepY[i]=sy;
            alignX[i]=ax/n; alignY[i]=ay/n;
            cohX[i]=cx/n; cohY[i]=cy/n;
            nCount[i]=n;
        }
    }
    
    for(let i=0;i<N;i++){
        const fi=fish[i];
        if(nCount[i]>0){
            fi.vx += sepX[i]*SEPARATION_FORCE*dt*40;
            fi.vy += sepY[i]*SEPARATION_FORCE*dt*40;
            fi.vx += (alignX[i]-fi.vx)*ALIGNMENT_FORCE*dt;
            fi.vy += (alignY[i]-fi.vy)*ALIGNMENT_FORCE*dt;
            fi.vx += (cohX[i]-fi.x)*COHESION_FORCE*dt*0.012;
            fi.vy += (cohY[i]-fi.y)*COHESION_FORCE*dt*0.012;
        }
        
        for(const reef of reefs){
            const dx=fi.x-reef.x, dy=fi.y-reef.y;
            const dist=Math.sqrt(dx*dx+dy*dy);
            const avoidDist=reef.r+80;
            if(dist<avoidDist && dist>0){
                const force=(avoidDist-dist)/avoidDist;
                fi.vx += (dx/dist)*force*400*dt;
                fi.vy += (dy/dist)*force*400*dt;
                // Add tangential force to go around
                fi.vx += (-dy/dist)*force*200*dt;
                fi.vy += (dx/dist)*force*200*dt;
            }
        }
        
        let sp=Math.sqrt(fi.vx*fi.vx+fi.vy*fi.vy);
        if(sp>MAX_SPEED){ fi.vx=fi.vx/sp*MAX_SPEED; fi.vy=fi.vy/sp*MAX_SPEED; }
        if(sp<MIN_SPEED && sp>0.01){ fi.vx=fi.vx/sp*MIN_SPEED; fi.vy=fi.vy/sp*MIN_SPEED; }
        
        fi.x += fi.vx*dt;
        fi.y += fi.vy*dt;
        
        if(fi.x>W+80) fi.x=-80;
        if(fi.x<-280) fi.x=W+80;
        
        if(fi.y<60){ fi.y=60; fi.vy=Math.abs(fi.vy)*0.8; }
        if(fi.y>H-60){ fi.y=H-60; fi.vy=-Math.abs(fi.vy)*0.8; }
    }
}

function drawBackground(){
    const bg=ctx.createLinearGradient(0,0,0,H);
    bg.addColorStop(0,'#08343a');
    bg.addColorStop(0.2,'#0d4a4a');
    bg.addColorStop(0.5,'#0a3d40');
    bg.addColorStop(0.8,'#062a2e');
    bg.addColorStop(1,'#02161a');
    ctx.fillStyle=bg;
    ctx.fillRect(0,0,W,H);
}

function drawLightRays(t){
    ctx.save();
    ctx.globalCompositeOperation='lighter';
    for(let i=0;i<9;i++){
        const baseX=50+i*130+Math.sin(t*0.3+i*1.5)*60;
        const width=30+20*Math.sin(t*0.4+i*0.7);
        const opacity=0.04+0.02*Math.sin(t*0.5+i*1.1);
        
        ctx.globalAlpha=opacity;
        const grad=ctx.createLinearGradient(baseX,0,baseX+200,H);
        grad.addColorStop(0,'rgba(180,255,240,1)');
        grad.addColorStop(0.2,'rgba(120,240,210,0.8)');
        grad.addColorStop(0.5,'rgba(60,180,160,0.4)');
        grad.addColorStop(1,'rgba(20,80,70,0)');
        ctx.fillStyle=grad;
        ctx.beginPath();
        ctx.moveTo(baseX-width,0);
        ctx.lineTo(baseX+width,0);
        ctx.lineTo(baseX+width*3+150,H);
        ctx.lineTo(baseX-width*2+80,H);
        ctx.closePath();
        ctx.fill();
    }
    ctx.restore();
}

function drawCaustics(t){
    ctx.save();
    ctx.globalCompositeOperation='lighter';
    
    // Wave-based caustics mesh
    for(let band=0;band<12;band++){
        const yBase=80+band*120;
        const phase=band*0.7+t*0.8;
        ctx.globalAlpha=0.05+0.025*Math.sin(t*0.9+band*0.5);
        
        ctx.beginPath();
        for(let x=-20;x<=W+20;x+=10){
            const y=yBase+Math.sin(x*0.01+phase)*40+Math.sin(x*0.022-phase*1.5)*25+Math.cos(x*0.005+phase*0.3)*30;
            if(x===-20)ctx.moveTo(x,y);else ctx.lineTo(x,y);
        }
        for(let x=W+20;x>=-20;x-=10){
            const y=yBase+20+Math.sin(x*0.012+phase*0.8)*35+Math.cos(x*0.02-phase*1.1)*18;
            ctx.lineTo(x,y);
        }
        ctx.closePath();
        ctx.strokeStyle='rgba(180,255,240,1)';
        ctx.lineWidth=5+3*Math.sin(phase*0.5);
        ctx.stroke();
    }
    
    // Bright spots/caustic nodes
    for(let i=0;i<70;i++){
        const seed=i*7.31+3.7;
        const x=(seed*13.7+t*30+i*19)%(W+100)-50;
        const y=(seed*11.3+Math.sin(t*0.5+seed)*90+200)%(H-100)+50;
        const pulse=Math.sin(t*1.2+seed*0.5);
        const r=12+10*pulse;
        const alpha=0.07+0.05*pulse;
        
        if(alpha>0){
            ctx.globalAlpha=alpha;
            const g=ctx.createRadialGradient(x,y,0,x,y,r);
            g.addColorStop(0,'rgba(220,255,250,1)');
            g.addColorStop(0.3,'rgba(150,255,230,0.6)');
            g.addColorStop(1,'rgba(60,180,160,0)');
            ctx.fillStyle=g;
            ctx.beginPath();
            ctx.arc(x,y,r,0,Math.PI*2);
            ctx.fill();
        }
    }
    
    ctx.restore();
}

function drawReef(){
    ctx.save();
    
    // Soft glow/shadow around reef
    for(const reef of reefs){
        const g=ctx.createRadialGradient(reef.x,reef.y,reef.r*0.8,reef.x,reef.y,reef.r+40);
        g.addColorStop(0,'rgba(0,0,0,0.5)');
        g.addColorStop(0.5,'rgba(10,20,20,0.3)');
        g.addColorStop(1,'rgba(0,0,0,0)');
        ctx.fillStyle=g;
        ctx.beginPath();
        ctx.arc(reef.x,reef.y,reef.r+40,0,Math.PI*2);
        ctx.fill();
    }
    
    // Main reef body with rocky texture
    for(const reef of reefs){
        const g=ctx.createRadialGradient(reef.x-reef.r*0.3,reef.y-reef.r*0.3,0,reef.x,reef.y,reef.r);
        g.addColorStop(0,'#1a1a1a');
        g.addColorStop(0.6,'#0c0c0c');
        g.addColorStop(1,'#050505');
        ctx.fillStyle=g;
        ctx.beginPath();
        ctx.arc(reef.x,reef.y,reef.r,0,Math.PI*2);
        ctx.fill();
    }
    
    // Coral/rock highlights on top edges (lit from above)
    for(const reef of reefs){
        const g=ctx.createLinearGradient(reef.x,reef.y-reef.r,reef.x,reef.y);
        g.addColorStop(0,'rgba(40,60,55,0.4)');
        g.addColorStop(1,'rgba(0,0,0,0)');
        ctx.fillStyle=g;
        ctx.beginPath();
        ctx.arc(reef.x,reef.y-reef.r*0.2,reef.r*0.7,0,Math.PI*2);
        ctx.fill();
    }
    
    // Edge highlights
    for(const reef of reefs){
        ctx.strokeStyle='rgba(50,70,65,0.5)';
        ctx.lineWidth=1.5;
        ctx.beginPath();
        ctx.arc(reef.x,reef.y,reef.r,0,Math.PI*2);
        ctx.stroke();
    }
    
    ctx.restore();
}

function drawParticles(t){
    ctx.save();
    for(let i=0;i<particles.length;i++){
        const p=particles[i];
        const x=p.x+Math.sin(t*0.5+p.phase)*20+p.drift*t;
        const y=(p.y-p.speed*t+H)%H;
        const alpha=0.15+0.1*Math.sin(t*1.5+p.phase);
        
        ctx.globalAlpha=alpha;
        ctx.fillStyle='rgba(180,230,220,0.8)';
        ctx.beginPath();
        ctx.arc(x,y,p.size,0,Math.PI*2);
        ctx.fill();
    }
    ctx.restore();
}

function drawFish(state,t){
    for(let i=0;i<N;i++){
        const x=state[i*4], y=state[i*4+1];
        const vx=state[i*4+2], vy=state[i*4+3];
        const angle=Math.atan2(vy,vx);
        const fi=fish[i];
        const s=fi.size;
        const depthFactor=0.6+0.4*(1-y/H);
        
        ctx.save();
        ctx.translate(x,y);
        ctx.rotate(angle);
        
        const bodyAlpha=0.55+0.35*depthFactor;
        const h=fi.hue, l=fi.light, sa=fi.sat;
        
        // Body
        ctx.fillStyle=`hsla(${h},${sa}%,${l}%,${bodyAlpha})`;
        ctx.beginPath();
        ctx.ellipse(0,0,s*2.2,s*0.6,0,0,Math.PI*2);
        ctx.fill();
        
        // Belly (lighter)
        ctx.fillStyle=`hsla(${h+5},${sa-15}%,${l+18}%,${bodyAlpha*0.7})`;
        ctx.beginPath();
        ctx.ellipse(s*0.3,s*0.12,s*1.5,s*0.3,0,0,Math.PI*2);
        ctx.fill();
        
        // Dorsal fin
        ctx.fillStyle=`hsla(${h+10},${sa}%,${l-10}%,${bodyAlpha*0.8})`;
        ctx.beginPath();
        ctx.moveTo(s*0.5,-s*0.4);
        ctx.quadraticCurveTo(-s*0.2,-s*1.4,-s*0.8,-s*0.4);
        ctx.closePath();
        ctx.fill();
        
        // Tail with wag
        const wag=Math.sin(t*12+i*0.9)*0.4;
        ctx.fillStyle=`hsla(${h+15},${sa-5}%,${l-8}%,${bodyAlpha*0.85})`;
        ctx.beginPath();
        ctx.moveTo(-s*1.6,0);
        ctx.lineTo(-s*3.2,-s*1.1+wag*s*0.8);
        ctx.lineTo(-s*2.8,0+wag*s*0.4);
        ctx.lineTo(-s*3.2,s*1.1+wag*s*0.8);
        ctx.closePath();
        ctx.fill();
        
        // Eye
        ctx.fillStyle=`hsla(0,0%,${l+25}%,${bodyAlpha})`;
        ctx.beginPath();
        ctx.arc(s*1.3,-s*0.12,s*0.2,0,Math.PI*2);
        ctx.fill();
        ctx.fillStyle=`rgba(10,10,10,${bodyAlpha})`;
        ctx.beginPath();
        ctx.arc(s*1.35,-s*0.12,s*0.12,0,Math.PI*2);
        ctx.fill();
        
        ctx.restore();
    }
}

function drawTextOverlay(){
    ctx.save();
    const panelGrad=ctx.createLinearGradient(0,0,0,200);
    panelGrad.addColorStop(0,'rgba(0,20,25,0.8)');
    panelGrad.addColorStop(0.7,'rgba(0,25,30,0.5)');
    panelGrad.addColorStop(1,'rgba(0,25,30,0)');
    ctx.fillStyle=panelGrad;
    ctx.fillRect(0,0,600,200);
    
    ctx.font='20px "PingFang SC","Microsoft YaHei","Noto Sans SC",sans-serif';
    ctx.fillStyle='rgba(180,220,220,0.85)';
    ctx.fillText('19 — 测试 · 群体与粒子',40,48);
    
    ctx.font='bold 62px "PingFang SC","Microsoft YaHei","Noto Sans SC",sans-serif';
    ctx.fillStyle='#ffffff';
    ctx.fillText('鱼群涌现',40,115);
    
    ctx.font='26px "PingFang SC","Microsoft YaHei","Noto Sans SC",sans-serif';
    ctx.fillStyle='rgba(200,230,230,0.9)';
    const prefix='没有领头鱼，也能';
    ctx.fillText(prefix,40,160);
    const w1=ctx.measureText(prefix).width;
    ctx.fillStyle='#e83030';
    ctx.font='bold 28px "PingFang SC","Microsoft YaHei","Noto Sans SC",sans-serif';
    ctx.fillText('一起转向',40+w1,160);
    
    ctx.restore();
}

window.DUR=10;
window.READY=true;

window.seek=async function(t){
    const floatFrame=t/dt;
    const frame=Math.min(Math.floor(floatFrame),NUM_FRAMES-2);
    const alpha=floatFrame-frame;
    
    drawBackground();
    drawLightRays(t);
    drawCaustics(t);
    drawReef();
    drawParticles(t);
    
    const f1=frames[frame];
    const f2=frames[Math.min(frame+1,NUM_FRAMES-1)];
    const state=new Float32Array(N*4);
    for(let i=0;i<N*4;i++){
        state[i]=f1[i]+(f2[i]-f1[i])*alpha;
    }
    
    drawFish(state,t);
    drawTextOverlay();
};

window.seek(0);
})();
</script>
</body>
</html>
```