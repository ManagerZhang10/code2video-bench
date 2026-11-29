

改动：增加鱼数至400条、增强礁石黑色对比度、强化水下焦散和光线效果、添加水面光带和暗角提升水下氛围。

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

const N = 400;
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

// Reef - large irregular black formation
const reefs = [
    {x: 540, y: 700, r: 100},
    {x: 610, y: 735, r: 85},
    {x: 470, y: 740, r: 88},
    {x: 545, y: 650, r: 70},
    {x: 500, y: 790, r: 68},
    {x: 580, y: 800, r: 58},
    {x: 530, y: 610, r: 55},
    {x: 615, y: 670, r: 52},
    {x: 460, y: 680, r: 50},
    {x: 560, y: 760, r: 75},
    {x: 510, y: 620, r: 45},
];

const fish = [];
for(let i=0;i<N;i++){
    const x = -220 + rng() * 380;
    const y = 150 + rng() * 1140;
    const angle = (rng()-0.5)*0.5;
    const speed = 70 + rng()*50;
    const hueChoice = rng();
    fish.push({
        x, y,
        vx: Math.cos(angle)*speed,
        vy: Math.sin(angle)*speed,
        size: 5.5 + rng()*4.5,
        hue: hueChoice < 0.5 ? 160 + rng()*40 : (hueChoice < 0.8 ? 45 + rng()*20 : 200 + rng()*30),
        light: 50 + rng()*25,
        sat: 55 + rng()*25,
    });
}

// Particles (plankton/debris)
const particles = [];
const prng = mulberry32(99999);
for(let i=0;i<120;i++){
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
            const avoidDist=reef.r+90;
            if(dist<avoidDist && dist>0){
                const force=(avoidDist-dist)/avoidDist;
                fi.vx += (dx/dist)*force*420*dt;
                fi.vy += (dy/dist)*force*420*dt;
                fi.vx += (-dy/dist)*force*220*dt;
                fi.vy += (dx/dist)*force*220*dt;
            }
        }
        
        let sp=Math.sqrt(fi.vx*fi.vx+fi.vy*fi.vy);
        if(sp>MAX_SPEED){ fi.vx=fi.vx/sp*MAX_SPEED; fi.vy=fi.vy/sp*MAX_SPEED; }
        if(sp<MIN_SPEED && sp>0.01){ fi.vx=fi.vx/sp*MIN_SPEED; fi.vy=fi.vy/sp*MIN_SPEED; }
        
        fi.x += fi.vx*dt;
        fi.y += fi.vy*dt;
        
        if(fi.x>W+80) fi.x=-80;
        if(fi.x<-280) fi.x=W+80;
        
        if(fi.y<50){ fi.y=50; fi.vy=Math.abs(fi.vy)*0.8; }
        if(fi.y>H-50){ fi.y=H-50; fi.vy=-Math.abs(fi.vy)*0.8; }
    }
}

function drawBackground(){
    const bg=ctx.createLinearGradient(0,0,0,H);
    bg.addColorStop(0,'#0a3a3a');
    bg.addColorStop(0.15,'#0e4c4a');
    bg.addColorStop(0.4,'#0b4245');
    bg.addColorStop(0.7,'#072e32');
    bg.addColorStop(1,'#02161a');
    ctx.fillStyle=bg;
    ctx.fillRect(0,0,W,H);
}

function drawLightRays(t){
    ctx.save();
    ctx.globalCompositeOperation='lighter';
    
    // Surface light band
    const surfGrad=ctx.createLinearGradient(0,0,0,180);
    surfGrad.addColorStop(0,'rgba(140,220,200,0.18)');
    surfGrad.addColorStop(0.5,'rgba(80,180,160,0.08)');
    surfGrad.addColorStop(1,'rgba(40,100,90,0)');
    ctx.fillStyle=surfGrad;
    ctx.fillRect(0,0,W,180);
    
    for(let i=0;i<12;i++){
        const baseX=30+i*100+Math.sin(t*0.35+i*1.5)*80;
        const width=25+18*Math.sin(t*0.45+i*0.7);
        const opacity=0.055+0.025*Math.sin(t*0.55+i*1.1);
        
        ctx.globalAlpha=opacity;
        const grad=ctx.createLinearGradient(baseX,0,baseX+160,H);
        grad.addColorStop(0,'rgba(200,255,245,1)');
        grad.addColorStop(0.15,'rgba(140,255,225,0.9)');
        grad.addColorStop(0.4,'rgba(70,200,170,0.5)');
        grad.addColorStop(0.7,'rgba(30,120,100,0.2)');
        grad.addColorStop(1,'rgba(10,60,50,0)');
        ctx.fillStyle=grad;
        ctx.beginPath();
        ctx.moveTo(baseX-width*0.6,0);
        ctx.lineTo(baseX+width*0.6,0);
        ctx.lineTo(baseX+width*2.5+120,H);
        ctx.lineTo(baseX-width*1.5+60,H);
        ctx.closePath();
        ctx.fill();
    }
    ctx.restore();
}

function drawCaustics(t){
    ctx.save();
    ctx.globalCompositeOperation='lighter';
    
    // Wave-based caustics mesh - enhanced
    for(let band=0;band<16;band++){
        const yBase=50+band*90;
        const phase=band*0.7+t*0.9;
        ctx.globalAlpha=0.065+0.03*Math.sin(t*1.0+band*0.5);
        
        ctx.beginPath();
        for(let x=-20;x<=W+20;x+=8){
            const y=yBase+Math.sin(x*0.012+phase)*35+Math.sin(x*0.025-phase*1.3)*22+Math.cos(x*0.007+phase*0.4)*28;
            if(x===-20)ctx.moveTo(x,y);else ctx.lineTo(x,y);
        }
        for(let x=W+20;x>=-20;x-=8){
            const y=yBase+18+Math.sin(x*0.014+phase*0.9)*30+Math.cos(x*0.022-phase*1.2)*16;
            ctx.lineTo(x,y);
        }
        ctx.closePath();
        ctx.strokeStyle='rgba(190,255,245,1)';
        ctx.lineWidth=4+3*Math.sin(phase*0.6);
        ctx.stroke();
    }
    
    // Bright caustic nodes - more and larger
    for(let i=0;i<100;i++){
        const seed=i*7.31+3.7;
        const x=(seed*13.7+t*35+i*19)%(W+100)-50;
        const y=(seed*11.3+Math.sin(t*0.6+seed)*100+150)%(H-80)+40;
        const pulse=Math.sin(t*1.4+seed*0.5);
        const r=14+12*pulse;
        const alpha=0.09+0.06*pulse;
        
        if(alpha>0){
            ctx.globalAlpha=alpha;
            const g=ctx.createRadialGradient(x,y,0,x,y,r);
            g.addColorStop(0,'rgba(240,255,252,1)');
            g.addColorStop(0.2,'rgba(170,255,240,0.8)');
            g.addColorStop(0.5,'rgba(100,230,200,0.4)');
            g.addColorStop(1,'rgba(40,150,130,0)');
            ctx.fillStyle=g;
            ctx.beginPath();
            ctx.arc(x,y,r,0,Math.PI*2);
            ctx.fill();
        }
    }
    
    // Caustic web pattern on reef area
    for(let i=0;i<8;i++){
        const cx=540+Math.cos(i*0.785+t*0.3)*80+Math.sin(t*0.8+i)*30;
        const cy=710+Math.sin(i*0.785-t*0.4)*60+Math.cos(t*0.6+i)*25;
        const r=40+20*Math.sin(t+i);
        ctx.globalAlpha=0.05+0.02*Math.sin(t*1.5+i);
        const g=ctx.createRadialGradient(cx,cy,0,cx,cy,r);
        g.addColorStop(0,'rgba(200,255,240,0.8)');
        g.addColorStop(1,'rgba(80,200,170,0)');
        ctx.fillStyle=g;
        ctx.beginPath();
        ctx.arc(cx,cy,r,0,Math.PI*2);
        ctx.fill();
    }
    
    ctx.restore();
}

function drawReef(){
    ctx.save();
    
    // Deep shadow around reef
    const shadowG=ctx.createRadialGradient(540,710,60,540,710,220);
    shadowG.addColorStop(0,'rgba(0,0,0,0.7)');
    shadowG.addColorStop(0.5,'rgba(0,5,5,0.4)');
    shadowG.addColorStop(1,'rgba(0,0,0,0)');
    ctx.fillStyle=shadowG;
    ctx.fillRect(250,430,580,560);
    
    // Main reef body - very dark black
    for(const reef of reefs){
        const g=ctx.createRadialGradient(reef.x-reef.r*0.2,reef.y-reef.r*0.3,0,reef.x,reef.y,reef.r);
        g.addColorStop(0,'#0a0a0a');
        g.addColorStop(0.7,'#040404');
        g.addColorStop(1,'#000000');
        ctx.fillStyle=g;
        ctx.beginPath();
        ctx.arc(reef.x,reef.y,reef.r,0,Math.PI*2);
        ctx.fill();
    }
    
    // Subtle top edge highlight (from above light)
    for(const reef of reefs){
        ctx.save();
        ctx.beginPath();
        ctx.arc(reef.x,reef.y,reef.r*0.95,Math.PI*1.15,Math.PI*1.85);
        ctx.strokeStyle='rgba(35,55,50,0.35)';
        ctx.lineWidth=2;
        ctx.stroke();
        ctx.restore();
    }
    
    // Small coral protrusions for texture
    for(let i=0;i<15;i++){
        const cr=reefs[i%reefs.length];
        const a=i*2.4;
        const px=cr.x+Math.cos(a)*cr.r*0.85;
        const py=cr.y+Math.sin(a)*cr.r*0.85;
        ctx.fillStyle='#080808';
        ctx.beginPath();
        ctx.arc(px,py,5+3*(i%3),0,Math.PI*2);
        ctx.fill();
    }
    
    ctx.restore();
}

function drawParticles(t){
    ctx.save();
    for(let i=0;i<particles.length;i++){
        const p=particles[i];
        const x=p.x+Math.sin(t*0.5+p.phase)*25+p.drift*t;
        const y=(p.y-p.speed*t+H)%H;
        const alpha=0.2+0.12*Math.sin(t*1.5+p.phase);
        
        ctx.globalAlpha=alpha;
        const g=ctx.createRadialGradient(x,y,0,x,y,p.size*2.5);
        g.addColorStop(0,'rgba(200,245,235,0.9)');
        g.addColorStop(0.4,'rgba(150,220,200,0.5)');
        g.addColorStop(1,'rgba(80,160,140,0)');
        ctx.fillStyle=g;
        ctx.beginPath();
        ctx.arc(x,y,p.size*2.5,0,Math.PI*2);
        ctx.fill();
    }
    ctx.restore();
}

function drawVignette(){
    const v=ctx.createRadialGradient(W/2,H/2,H*0.3,W/2,H/2,H*0.75);
    v.addColorStop(0,'rgba(0,0,0,0)');
    v.addColorStop(0.6,'rgba(0,5,8,0.15)');
    v.addColorStop(1,'rgba(0,2,4,0.45)');
    ctx.fillStyle=v;
    ctx.fillRect(0,0,W,H);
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
        
        const bodyAlpha=0.5+0.4*depthFactor;
        const h=fi.hue, l=fi.light, sa=fi.sat;
        
        // Body
        ctx.fillStyle=`hsla(${h},${sa}%,${l}%,${bodyAlpha})`;
        ctx.beginPath();
        ctx.ellipse(0,0,s*2.2,s*0.55,0,0,Math.PI*2);
        ctx.fill();
        
        // Belly highlight
        ctx.fillStyle=`hsla(${h+5},${sa-15}%,${Math.min(l+20,85)}%,${bodyAlpha*0.6})`;
        ctx.beginPath();
        ctx.ellipse(s*0.3,s*0.15,s*1.4,s*0.25,0,0,Math.PI*2);
        ctx.fill();
        
        // Dorsal fin
        ctx.fillStyle=`hsla(${h+10},${sa}%,${l-12}%,${bodyAlpha*0.75})`;
        ctx.beginPath();
        ctx.moveTo(s*0.6,-s*0.35);
        ctx.quadraticCurveTo(-s*0.1,-s*1.3,-s*0.7,-s*0.35);
        ctx.closePath();
        ctx.fill();
        
        // Tail with wag
        const wag=Math.sin(t*14+i*0.85)*0.45;
        ctx.fillStyle=`hsla(${h+15},${sa-5}%,${l-10}%,${bodyAlpha*0.8})`;
        ctx.beginPath();
        ctx.moveTo(-s*1.5,0);
        ctx.lineTo(-s*3.0,-s*1.0+wag*s*0.9);
        ctx.lineTo(-s*2.6,0+wag*s*0.5);
        ctx.lineTo(-s*3.0,s*1.0+wag*s*0.9);
        ctx.closePath();
        ctx.fill();
        
        // Eye
        ctx.fillStyle=`hsla(0,0%,${Math.min(l+28,95)}%,${bodyAlpha})`;
        ctx.beginPath();
        ctx.arc(s*1.35,-s*0.1,s*0.2,0,Math.PI*2);
        ctx.fill();
        ctx.fillStyle=`rgba(5,5,5,${bodyAlpha})`;
        ctx.beginPath();
        ctx.arc(s*1.4,-s*0.1,s*0.12,0,Math.PI*2);
        ctx.fill();
        
        ctx.restore();
    }
}

function drawTextOverlay(){
    ctx.save();
    const panelGrad=ctx.createLinearGradient(0,0,0,210);
    panelGrad.addColorStop(0,'rgba(0,15,20,0.82)');
    panelGrad.addColorStop(0.6,'rgba(0,20,25,0.55)');
    panelGrad.addColorStop(1,'rgba(0,20,25,0)');
    ctx.fillStyle=panelGrad;
    ctx.fillRect(0,0,640,210);
    
    ctx.font='20px "PingFang SC","Microsoft YaHei","Noto Sans SC",sans-serif';
    ctx.fillStyle='rgba(170,215,215,0.85)';
    ctx.fillText('19 — 测试 · 群体与粒子',40,48);
    
    ctx.font='bold 64px "PingFang SC","Microsoft YaHei","Noto Sans SC",sans-serif';
    ctx.fillStyle='#ffffff';
    ctx.shadowColor='rgba(0,0,0,0.5)';
    ctx.shadowBlur=8;
    ctx.fillText('鱼群涌现',40,118);
    ctx.shadowBlur=0;
    
    ctx.font='26px "PingFang SC","Microsoft YaHei","Noto Sans SC",sans-serif';
    ctx.fillStyle='rgba(200,235,235,0.9)';
    const prefix='没有领头鱼，也能';
    ctx.fillText(prefix,40,165);
    const w1=ctx.measureText(prefix).width;
    ctx.fillStyle='#e83030';
    ctx.font='bold 28px "PingFang SC","Microsoft YaHei","Noto Sans SC",sans-serif';
    ctx.fillText('一起转向',40+w1,165);
    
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
    drawVignette();
    drawTextOverlay();
};

window.seek(0);
})();
</script>
</body>
</html>
```