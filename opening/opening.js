// Channel opening. draw(g,t): t in seconds, 1080x1920, transparent where the episode shows through.
const W=1080,H=1920,PI=Math.PI,cl=x=>Math.max(0,Math.min(1,x)),lerp=(a,b,k)=>a+(b-a)*k,
 sg=(a,b,t)=>cl((t-a)/(b-a)),out=k=>1-Math.pow(1-k,4),inn=k=>k*k*k;
const INK="#0d0620",CY="#35e6ff",PK="#ff3d7f",YE="#ffd23f",VI="#4a16c9";
const T_CUT=.42,T_OUT=1.3,T_END=1.58;
const rnd=s=>()=>(s=(s*16807)%2147483647)/2147483647;
function rays(g,cx,cy,n,c,a,rot,r0,seed){const r=rnd(seed);g.save();g.translate(cx,cy);g.rotate(rot);g.fillStyle=c;g.globalAlpha=a;
 for(let i=0;i<n;i++){const q=i/n*2*PI+r()*.05,w=.012+r()*.035,d=r0*(.8+r()*.6);g.beginPath();g.moveTo(Math.cos(q)*d,Math.sin(q)*d);g.lineTo(Math.cos(q-w)*2400,Math.sin(q-w)*2400);g.lineTo(Math.cos(q+w)*2400,Math.sin(q+w)*2400);g.fill()}g.restore()}
function star(g,x,y,r,rot=0){g.save();g.translate(x,y);g.rotate(rot);g.beginPath();for(let i=0;i<8;i++){const q=i%2?r*.2:r,b=i*PI/4;g.lineTo(Math.cos(b)*q,Math.sin(b)*q)}g.closePath();g.fill();g.restore()}
function eye(g,t){const k=sg(0,T_CUT,t);
 g.fillStyle=INK;g.fillRect(-500,-500,W+1000,H+1000);
 g.save();g.translate(W/2,H/2);const z=lerp(1.02,1.2,out(k))+inn(k)*.12;g.scale(z,z);g.rotate(lerp(-.05,-.02,k));
 // skin
 let G=g.createLinearGradient(0,-960,0,960);G.addColorStop(0,"#7a2a86");G.addColorStop(.42,"#f0a07c");G.addColorStop(.62,"#ffc79a");G.addColorStop(1,"#b34a86");g.fillStyle=G;g.fillRect(-1300,-1700,2600,3400);
 g.fillStyle="rgba(74,22,140,.35)";g.beginPath();g.moveTo(-900,-420);g.quadraticCurveTo(0,-560,900,-330);g.lineTo(900,-130);g.quadraticCurveTo(100,-440,-900,-60);g.fill();
 const o=lerp(.8,1.1,out(sg(0,.22,t)));
 const lid=()=>{g.beginPath();g.moveTo(-440,70);g.bezierCurveTo(-300,-300*o,170,-370*o,455,-90);g.bezierCurveTo(390,190*o,-60,330*o,-440,70);g.closePath()};
 g.save();lid();g.clip();g.fillStyle="#f6f3ff";g.fillRect(-600,-600,1200,1200);
 const ix=10,iy=-22;G=g.createRadialGradient(ix,iy+70,20,ix,iy,265);G.addColorStop(0,"#d7fbff");G.addColorStop(.35,CY);G.addColorStop(.72,"#2b4bf0");G.addColorStop(1,"#1a0c5c");
 g.fillStyle=INK;g.beginPath();g.ellipse(ix,iy,250,278,0,0,7);g.fill();g.fillStyle=G;g.beginPath();g.ellipse(ix,iy,232,260,0,0,7);g.fill();
 g.save();g.translate(ix,iy);g.rotate(t*3);g.strokeStyle="rgba(255,255,255,.55)";g.lineWidth=7;for(let i=0;i<20;i++){const q=i/20*2*PI;g.beginPath();g.moveTo(Math.cos(q)*130,Math.sin(q)*145);g.lineTo(Math.cos(q)*(178+i%3*14),Math.sin(q)*(198+i%3*14));g.stroke()}g.restore();
 const p=lerp(118,64,out(sg(.06,.3,t)));g.fillStyle=INK;g.beginPath();g.ellipse(ix,iy,p*.8,p*1.25,0,0,7);g.fill();
 g.fillStyle=YE;star(g,ix,iy,lerp(20,p*1.5,out(sg(.1,.34,t))),t*2);
 g.fillStyle="rgba(26,8,70,.5)";g.beginPath();g.moveTo(-600,-600);g.lineTo(600,-600);g.lineTo(600,-60);g.bezierCurveTo(180,-300*o,-280,-215*o,-600,150);g.fill();
 g.fillStyle="#fff";g.beginPath();g.ellipse(-85,-135,58,74,.4,0,7);g.fill();g.beginPath();g.ellipse(112,92,26,34,.4,0,7);g.fill();g.restore();
 // lashes, brow
 g.fillStyle=INK;g.beginPath();g.moveTo(-500,110);g.bezierCurveTo(-330,-365*o,180,-455*o,560,-190);g.lineTo(470,-70);g.bezierCurveTo(170,-350*o,-280,-275*o,-440,75);g.fill();
 for(const[a,b,c,d]of[[-420,-90,-560,-190],[-300,-235,-395,-385],[330,-300,480,-440],[440,-215,630,-300]]){g.beginPath();g.moveTo(a-42,b+34);g.quadraticCurveTo(a-30,b-40,c,d);g.quadraticCurveTo(a+50,b-30,a+60,b+20);g.fill()}
 g.strokeStyle=INK;g.lineCap="round";g.lineWidth=16;g.beginPath();g.moveTo(-250,205*o);g.quadraticCurveTo(60,300*o,395,80*o);g.stroke();
 g.beginPath();g.moveTo(-520,-430);g.quadraticCurveTo(80,-690,640,-470);g.lineTo(610,-400);g.quadraticCurveTo(80,-590,-520,-430);g.fill();
 // hair strands
 g.lineJoin="round";for(const[x,w,e,f]of[[-560,300,-380,-250],[-300,250,-215,-420],[250,260,330,-480],[520,330,610,-150]]){g.fillStyle="#2a0f6b";g.strokeStyle=INK;g.lineWidth=16;g.beginPath();g.moveTo(x-w/2,-1250);g.quadraticCurveTo(x-w*.2,-750,e,f);g.quadraticCurveTo(x+w*.55,-800,x+w/2,-1250);g.closePath();g.fill();g.stroke();g.strokeStyle=PK;g.lineWidth=12;g.beginPath();g.moveTo(x+w*.12,-1200);g.quadraticCurveTo(x+w*.2,-820,lerp(x,e,.8)+18,lerp(-900,f,.7));g.stroke()}
 g.restore();
 rays(g,W/2,H/2,70,"#fff",.75,Math.floor(t*24)*.7,lerp(900,690,k),11+Math.floor(t*24));
}
function name(g,t){const k=out(sg(T_CUT+.02,T_CUT+.2,t)),h=sg(T_CUT+.2,T_OUT,t);
 let G=g.createRadialGradient(W/2,H/2,40,W/2,H/2,1150);G.addColorStop(0,"#ff5a6e");G.addColorStop(.45,"#c21a8c");G.addColorStop(1,"#2b0a74");g.fillStyle=G;g.fillRect(-500,-500,W+1000,H+1000);
 g.save();g.globalAlpha=.22;g.globalCompositeOperation="screen";g.translate(W/2,H/2);g.rotate(t*.35);g.fillStyle=YE;for(let i=0;i<14;i++){g.beginPath();g.moveTo(0,0);g.arc(0,0,1700,i/14*2*PI,(i+.42)/14*2*PI);g.fill()}g.restore();
 const r=rnd(5);for(let i=0;i<34;i++){const q=r()*2*PI,d=lerp(120,420+r()*900,out(sg(T_CUT,T_CUT+.55,t)))+h*60,s=14+r()*40;g.fillStyle=[YE,CY,"#fff"][i%3];star(g,W/2+Math.cos(q)*d,H/2+Math.sin(q)*d,s,q+t*3)}
 g.save();g.translate(W/2,H/2);const sh=(1-sg(T_CUT+.1,T_CUT+.4,t))*(t>T_CUT+.1?1:0);g.translate(Math.sin(t*150)*22*sh,Math.cos(t*130)*18*sh);
 g.rotate(-.11);const z=lerp(2.6,.92,k)*(1+.05*h);g.scale(z,z);g.textAlign="center";g.textBaseline="alphabetic";g.lineJoin="round";
 const W1=(s,y,px,c,dx)=>{g.font=`900 ${px}px Montserrat`;g.fillStyle=g.strokeStyle=INK;g.lineWidth=60;g.strokeText(s,dx+12,y+18);g.strokeText(s,dx,y);g.strokeStyle="#fff";g.lineWidth=22;g.strokeText(s,dx,y);g.fillStyle=c;g.fillText(s,dx,y)};
 W1("VIRAL",-14,268,YE,-10);W1("SHORTS",212,214,CY,10);
 g.restore()}
// slanted halves: side -1 above the cut, +1 below it
function half(g,src,side,ang,d,spin){g.save();g.translate(W/2,H/2);g.rotate(ang);g.translate(side*d*.35,side*d);g.beginPath();g.rect(-3000,side<0?-3000:0,6000,3000);g.clip();g.rotate(-ang+side*spin);g.drawImage(src,-W/2-M,-H/2-M);g.restore()}
function blade(g,ang,k,a){if(a<=0)return;g.save();g.translate(W/2,H/2);g.rotate(ang);const L=1500,x=lerp(-L*1.5,0,out(k)),th=lerp(54,5,1-a);
 for(const[c,m]of[[PK,2.6],[CY,1.7],["#fff",1]]){g.fillStyle=c;g.globalAlpha=m>1?.75*a:a;g.beginPath();g.moveTo(x-L,0);g.quadraticCurveTo(x,-th*m,x+L,0);g.quadraticCurveTo(x,th*m,x-L,0);g.fill()}g.restore()}
const M=500,A=document.createElement("canvas");A.width=W+2*M;A.height=H+2*M;const ga=A.getContext("2d");ga.translate(M,M); // margin, so a sliding half never shows its edge
function draw(g,t){g.clearRect(0,0,W,H);
 const a1=-.62,a2=.5;
 if(t<T_CUT){eye(g,t);blade(g,a1,sg(T_CUT-.09,T_CUT,t),sg(T_CUT-.09,T_CUT-.03,t));return}
 if(t<T_OUT){name(g,t);const k=sg(T_CUT,T_CUT+.26,t);if(k<1){eye(ga,T_CUT-.001);const d=inn(k)*900+k*900;half(g,A,-1,a1,d,-.12*k);half(g,A,1,a1,d,-.12*k)}
  blade(g,a1,1,1-sg(T_CUT,T_CUT+.16,t));blade(g,a2,sg(T_OUT-.09,T_OUT,t),sg(T_OUT-.09,T_OUT-.03,t));return}
 name(ga,T_OUT-.001);const k=sg(T_OUT,T_END,t),d=inn(k)*800+k*1000;if(k<1){half(g,A,-1,a2,d,.1*k);half(g,A,1,a2,d,.1*k)}blade(g,a2,1,1-sg(T_OUT,T_OUT+.16,t))}
