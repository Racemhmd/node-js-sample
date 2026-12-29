// Channel opening. draw(g,t): t in seconds, 1080x1920, transparent where the episode shows through.
const W=1080,H=1920,PI=Math.PI,cl=x=>Math.max(0,Math.min(1,x)),lerp=(a,b,k)=>a+(b-a)*k,
 sg=(a,b,t)=>cl((t-a)/(b-a)),out=k=>1-Math.pow(1-k,4),inn=k=>k*k*k;
const INK="#0d0620",CY="#35e6ff",PK="#ff3d7f",YE="#ffd23f",VI="#4a16c9";
const LY=760; // height of the logo
const T_CUT=.42,T_OUT=2.5,T_END=2.78,T_SUB=.86,T_LIKE=1.26,T_CLK=1.58,T_BELL=1.92;
const rnd=s=>()=>(s=(s*16807)%2147483647)/2147483647;
function rays(g,cx,cy,n,c,a,rot,r0,seed){const r=rnd(seed);g.save();g.translate(cx,cy);g.rotate(rot);g.fillStyle=c;g.globalAlpha=a;
 for(let i=0;i<n;i++){const q=i/n*2*PI+r()*.05,w=.012+r()*.035,d=r0*(.8+r()*.6);g.beginPath();g.moveTo(Math.cos(q)*d,Math.sin(q)*d);g.lineTo(Math.cos(q-w)*2400,Math.sin(q-w)*2400);g.lineTo(Math.cos(q+w)*2400,Math.sin(q+w)*2400);g.fill()}g.restore()}
function star(g,x,y,r,rot=0){g.save();g.translate(x,y);g.rotate(rot);g.beginPath();for(let i=0;i<8;i++){const q=i%2?r*.2:r,b=i*PI/4;g.lineTo(Math.cos(b)*q,Math.sin(b)*q)}g.closePath();g.fill();g.restore()}
// Series styles: iris before and after the star lights up, background, letters, ribbon text.
const THEMES={
 channel:{i0:["#d7fbff","#35e6ff","#2b4bf0","#1a0c5c"],i1:["#fff3c4","#ffb52e","#f0463c","#5c0c3a"],bg:["#ff6a5e","#c21a8c","#2b0a74"],a:["#fff6b0","#ffd23f","#ff8a1f"],b:["#e2fdff","#35e6ff","#2a7bff"],hair:["#2a0f6b","#ff3d7f"],glow:"255,170,70",label:""},
 star_ninja:{i0:["#d7fbff","#35e6ff","#2b4bf0","#1a0c5c"],i1:["#ffffff","#8ff6ff","#19b6d8","#0b3a78"],bg:["#ff5a4a","#a01668","#1d0a52"],a:["#fff6b0","#ffd23f","#ff8a1f"],b:["#eaffff","#4ff0e0","#0fa3b8"],hair:["#c9dcf7","#ffffff"],glow:"90,240,255",label:"STAR NINJA"},
 nullshift:{i0:["#e6ffd9","#4dff9a","#0f9c6a","#063b3a"],i1:["#fbe6ff","#c65bff","#6d1ff0","#220a66"],bg:["#b43cff","#4b12b8","#0a0524"],a:["#f7e3ff","#c77bff","#7a2bff"],b:["#eaffee","#5dffa6","#0fb87a"],hair:["#15101f","#b05cff"],glow:"190,90,255",label:"NULLSHIFT"},
 rank_zero:{i0:["#dff4ff","#4ab8ff","#1f62c8","#0b1c5c"],i1:["#fffbe0","#ffc02e","#e8780e","#5c200a"],bg:["#ffb42e","#c8501a","#161a5e"],a:["#fffbe0","#ffd24a","#ff9a1a"],b:["#e2f6ff","#6ac8ff","#2a6ae0"],hair:["#d99a3e","#fff3b8"],glow:"255,190,70",label:"RANK ZERO"},
 beast_war:{i0:["#f4ffd0","#7dff9e","#149a72","#063a40"],i1:["#fff6c9","#ffb52e","#c8361f","#3d0826"],bg:["#6fdc9a","#2a5a78","#0d0a34"],a:["#f4ffd8","#8dffb0","#1fae78"],b:["#fff3d0","#ffc04a","#e8642a"],hair:["#d8c6ff","#ffffff"],glow:"150,255,190",label:"BEAST WAR"}};
let TH=THEMES.channel;
const mix=(a,b,k)=>"#"+[1,3,5].map(i=>Math.round(lerp(parseInt(a.substr(i,2),16),parseInt(b.substr(i,2),16),k)).toString(16).padStart(2,"0")).join("");
const glow=(g,x,y,r,a,c=TH.glow)=>{const G=g.createRadialGradient(x,y,0,x,y,r);G.addColorStop(0,`rgba(${c},${a})`);G.addColorStop(.4,`rgba(${c},${a*.35})`);G.addColorStop(1,`rgba(${c},0)`);g.save();g.globalCompositeOperation="screen";g.fillStyle=G;g.fillRect(x-r,y-r,2*r,2*r);g.restore()};
const dots=(g,c,a,f)=>{g.save();g.fillStyle=c;g.globalAlpha=a;g.beginPath();for(let y=-500;y<H+500;y+=34)for(let x=-500+(y/34&1)*17;x<W+500;x+=34){const r=f(x,y)*17;if(r>1.5){g.moveTo(x+r,y);g.arc(x,y,r,0,7)}}g.fill();g.restore()};
function bolt(g,x,y,q,len,seed,w){const r=rnd(seed);g.beginPath();g.moveTo(x,y);for(let i=1;i<=6;i++){const d=len*i/6,o=(r()-.5)*len*.22;g.lineTo(x+Math.cos(q)*d-Math.sin(q)*o,y+Math.sin(q)*d+Math.cos(q)*o)}g.lineJoin="miter";g.lineWidth=w*2.6;g.strokeStyle=`rgba(${TH.glow},.55)`;g.stroke();g.lineWidth=w;g.strokeStyle="#fff";g.stroke()}
function eye(g,t){const k=sg(0,T_CUT,t);
 g.fillStyle=INK;g.fillRect(-500,-500,W+1000,H+1000);
 g.save();g.translate(W/2,H/2);const z=lerp(1.02,1.2,out(k))+inn(k)*.12;g.scale(z,z);g.rotate(lerp(-.05,-.02,k));
 // skin
 let G=g.createLinearGradient(0,-960,0,960);G.addColorStop(0,"#7a2a86");G.addColorStop(.42,"#f0a07c");G.addColorStop(.62,"#ffc79a");G.addColorStop(1,"#b34a86");g.fillStyle=G;g.fillRect(-1300,-1700,2600,3400);
 g.fillStyle="rgba(74,22,140,.35)";g.beginPath();g.moveTo(-900,-420);g.quadraticCurveTo(0,-560,900,-330);g.lineTo(900,-130);g.quadraticCurveTo(100,-440,-900,-60);g.fill();
 const o=lerp(.8,1.1,out(sg(0,.22,t)));
 const lid=()=>{g.beginPath();g.moveTo(-440,70);g.bezierCurveTo(-300,-300*o,170,-370*o,455,-90);g.bezierCurveTo(390,190*o,-60,330*o,-440,70);g.closePath()};
 dots(g,"#7a1f6a",.28,(x,y)=>cl((y-1050)/1100)*.8);
 g.save();lid();g.clip();g.fillStyle="#f6f3ff";g.fillRect(-600,-600,1200,1200);
 const ix=10,iy=-22;G=g.createRadialGradient(ix,iy+70,20,ix,iy,265);const c1=out(sg(.14,.3,t));[0,.35,.72,1].forEach((q,i)=>G.addColorStop(q,mix(TH.i0[i],TH.i1[i],c1)));
 g.fillStyle=INK;g.beginPath();g.ellipse(ix,iy,250,278,0,0,7);g.fill();g.fillStyle=G;g.beginPath();g.ellipse(ix,iy,232,260,0,0,7);g.fill();
 g.save();g.translate(ix,iy);g.rotate(t*3);g.strokeStyle="rgba(255,255,255,.55)";g.lineWidth=7;for(let i=0;i<20;i++){const q=i/20*2*PI;g.beginPath();g.moveTo(Math.cos(q)*130,Math.sin(q)*145);g.lineTo(Math.cos(q)*(178+i%3*14),Math.sin(q)*(198+i%3*14));g.stroke()}g.rotate(-t*7);g.lineWidth=5;for(let i=0;i<3;i++){g.beginPath();g.ellipse(0,0,186,208,0,i*2.1,i*2.1+1.25);g.stroke()}g.restore();glow(g,ix,iy+110,230,.75*c1+.2);
 const p=lerp(118,64,out(sg(.06,.3,t)));g.fillStyle=INK;g.beginPath();g.ellipse(ix,iy,p*.8,p*1.25,0,0,7);g.fill();
 g.fillStyle=YE;star(g,ix,iy,lerp(20,p*1.5,out(sg(.1,.34,t))),t*2);
 g.fillStyle="rgba(26,8,70,.5)";g.beginPath();g.moveTo(-600,-600);g.lineTo(600,-600);g.lineTo(600,-60);g.bezierCurveTo(180,-300*o,-280,-215*o,-600,150);g.fill();
 g.fillStyle="#fff";g.beginPath();g.ellipse(-85,-135,58,74,.4,0,7);g.fill();g.beginPath();g.ellipse(112,92,26,34,.4,0,7);g.fill();g.restore();
 // lashes, brow
 g.fillStyle=INK;g.beginPath();g.moveTo(-500,110);g.bezierCurveTo(-330,-365*o,180,-455*o,560,-190);g.lineTo(470,-70);g.bezierCurveTo(170,-350*o,-280,-275*o,-440,75);g.fill();
 for(const[a,b,c,d]of[[-420,-90,-560,-190],[-300,-235,-395,-385],[330,-300,480,-440],[440,-215,630,-300]]){g.beginPath();g.moveTo(a-42,b+34);g.quadraticCurveTo(a-30,b-40,c,d);g.quadraticCurveTo(a+50,b-30,a+60,b+20);g.fill()}
 g.strokeStyle=INK;g.lineCap="round";g.lineWidth=16;g.beginPath();g.moveTo(-250,205*o);g.quadraticCurveTo(60,300*o,395,80*o);g.stroke();
 g.beginPath();g.moveTo(-520,-430);g.quadraticCurveTo(80,-690,640,-470);g.lineTo(610,-400);g.quadraticCurveTo(80,-590,-520,-430);g.fill();
 if(c1>0)glow(g,ix,iy,lerp(200,760,c1),.75*c1);for(let i=0;i<5;i++)if(c1>.25)bolt(g,ix+Math.cos(i*1.26+t*2)*215,iy+Math.sin(i*1.26+t*2)*235,i*1.26+t*2,lerp(120,400,c1),31+i*7+Math.floor(t*24)*13,7);
 // hair strands, blown by the push in
 g.lineJoin="round";for(const[x,w,e0,f]of[[-560,300,-380,-250],[-300,250,-215,-420],[250,260,330,-480],[520,330,610,-150]]){const e=e0+(x<0?-1:1)*70*out(k)+Math.sin(t*22+x)*14;g.fillStyle=TH.hair[0];g.strokeStyle=INK;g.lineWidth=16;g.beginPath();g.moveTo(x-w/2,-1250);g.quadraticCurveTo(x-w*.2,-750,e,f);g.quadraticCurveTo(x+w*.55,-800,x+w/2,-1250);g.closePath();g.fill();g.stroke();g.strokeStyle=TH.hair[1];g.lineWidth=12;g.beginPath();g.moveTo(x+w*.12,-1200);g.quadraticCurveTo(x+w*.2,-820,lerp(x,e,.8)+18,lerp(-900,f,.7));g.stroke()}
 g.restore();
 rays(g,W/2,H/2,70,"#fff",.75,Math.floor(t*24)*.7,lerp(900,690,k),11+Math.floor(t*24));
}
let LOGO=null; // the channel's own logo (opening/logo.png, round, transparent outside), set by render.cjs
const rr=(g,x,y,w,h,r)=>{g.beginPath();g.roundRect(x,y,w,h,r)};
function logo(g,t){const k=sg(T_CUT,T_CUT+.15,t);if(k<=0||!LOGO)return;const e=out(k),R=392,b=Math.sin(cl((t-T_CUT-.13)/.2)*PI),z=lerp(3.1,1,e)*(1-.07*b)+.035*sg(.8,T_OUT,t);
 g.save();g.scale(z,z);g.rotate(lerp(-.55,0,e));
 // energy ring in the colours of the series
 g.lineCap="butt";for(let i=0;i<9;i++){const q=t*3.4+i/9*2*PI;g.strokeStyle=[TH.a[1],TH.b[1],"#ffffff"][i%3];g.lineWidth=i%3?18:30;g.beginPath();g.arc(0,0,R+64,q,q+.42);g.stroke()}
 for(let i=0;i<14;i++){const q=-t*2.2+i/14*2*PI;g.fillStyle=i%2?TH.b[1]:"#ffffff";star(g,Math.cos(q)*(R+112),Math.sin(q)*(R+112),16+10*Math.sin(t*20+i),q)}
 g.fillStyle=INK;g.beginPath();g.arc(12,20,R+34,0,7);g.fill();g.fillStyle="#fff";g.beginPath();g.arc(0,0,R+22,0,7);g.fill();g.fillStyle=INK;g.beginPath();g.arc(0,0,R+6,0,7);g.fill();
 g.imageSmoothingQuality="high";g.drawImage(LOGO,-R,-R,2*R,2*R);
 // light passing over the logo
 g.save();g.beginPath();g.arc(0,0,R,0,7);g.clip();for(const[a,d]of[[.6,.36],[1.85,.45]]){const q=lerp(-900,900,sg(a,a+d,t)),S=g.createLinearGradient(q-110,-60,q+110,60);S.addColorStop(0,"rgba(255,255,255,0)");S.addColorStop(.5,"rgba(255,255,255,.6)");S.addColorStop(1,"rgba(255,255,255,0)");g.fillStyle=S;g.fillRect(-R,-R,2*R,2*R)}
 g.fillStyle=`rgba(255,255,255,${.95*Math.exp(-Math.max(0,t-T_CUT-.1)*16)})`;g.fillRect(-R,-R,2*R,2*R);g.restore();g.restore()}
function bell(g,x,y,s,q){g.save();g.translate(x,y-34*s);g.rotate(q);g.scale(s,s);g.translate(0,34);g.beginPath();g.moveTo(-34,22);g.quadraticCurveTo(-24,12,-24,-8);g.bezierCurveTo(-24,-46,24,-46,24,-8);g.quadraticCurveTo(24,12,34,22);g.closePath();g.fill();g.beginPath();g.arc(-q*20,31,9,0,7);g.fill();g.beginPath();g.arc(0,-38,6,0,7);g.fill();g.restore()}
function thumb(g,x,y,s,q){g.save();g.translate(x,y);g.rotate(q);g.scale(s,s);rr(g,-42,-8,20,46,5);g.fill();g.beginPath();g.moveTo(-15,-6);g.lineTo(2,-44);g.bezierCurveTo(20,-46,20,-28,13,-10);g.lineTo(36,-10);g.quadraticCurveTo(47,-8,44,4);g.lineTo(35,31);g.quadraticCurveTo(32,38,24,38);g.lineTo(-15,38);g.closePath();g.lineJoin="round";g.lineWidth=5;g.strokeStyle=g.fillStyle;g.stroke();g.fill();g.restore()}
// like, subscribe, bell: each one is really clicked by the pointer
function subscribe(g,t){if(t<T_SUB)return;const Y=1440,B=[[-350,T_LIKE],[0,T_CLK],[350,T_BELL]];
 B.forEach(([x,tc],i)=>{const k=sg(T_SUB+i*.05,T_SUB+i*.05+.18,t);if(k<=0)return;const c=t>=tc,u=t-tc,e=1-Math.pow(1-k,3),cc=out(sg(tc,tc+.09,t)),z=(1+.12*Math.sin(cl((k-.5)/.5)*PI))*(c?1+.2*Math.sin(cl(u/.2)*PI)*(i==1?.45:1):1-.09*sg(tc-.07,tc,t));
  if(c){const r=rnd(21+i*8);for(let n=0;n<16;n++){const q=n/16*2*PI+r()*.3,d=out(cl(u/.5)),s=(16+r()*24)*cl(1.2-u*1.9);if(s>0){g.fillStyle=[TH.a[1],TH.b[1],"#ffffff","#ff9d00"][n%4];star(g,W/2+x+Math.cos(q)*((i==1?290:110)+d*(60+r()*80)),Y+Math.sin(q)*(105+d*(40+r()*80)),s,q+t*5)}}}
  g.save();g.translate(W/2+x,Y+lerp(640,0,e));g.scale(z,z);g.textAlign="center";g.textBaseline="alphabetic";
  if(i==1){g.fillStyle=INK;rr(g,-250,-92,500,206,100);g.fill();g.fillStyle="#fff";rr(g,-238,-80,476,160,80);g.fill();g.fillStyle=mix("#ff1f3d","#2b2440",cc);rr(g,-226,-68,452,136,68);g.fill();g.fillStyle="#fff";g.font=`900 ${c?58:66}px Montserrat`;g.fillText(c?"SUBSCRIBED":"SUBSCRIBE",0,c?21:24)}
  else{g.fillStyle=INK;g.beginPath();g.arc(0,12,96,0,7);g.arc(0,0,96,0,7);g.fill();g.fillStyle="#fff";g.beginPath();g.arc(0,0,84,0,7);g.fill();g.fillStyle=mix("#e4e0ee",i?"#ff9d00":"#1f7bff",cc);g.beginPath();g.arc(0,0,72,0,7);g.fill();g.fillStyle=mix("#5d5674","#ffffff",cc);
   if(i)bell(g,0,4,1.25,c?Math.sin(u*40)*.6*Math.exp(-u*2.6):0);else thumb(g,0,0,1.12,c?-.4*Math.exp(-u*7)*Math.cos(u*18):0);
   if(c){g.strokeStyle=i?"#ff9d00":"#1f7bff";g.lineWidth=12*cl(1-u*2.4);if(g.lineWidth>0&&u<.4){g.beginPath();g.arc(0,0,96+u*230,0,7);g.stroke()}}}
  g.restore()});
 // pointer: like, subscribe, bell, then away
 const P=[[1060,2000,T_SUB+.08],[205,1470,T_LIKE-.05],[205,1470,T_LIKE+.07],[600,1492,T_CLK-.05],[600,1492,T_CLK+.07],[905,1470,T_BELL-.05],[905,1470,T_BELL+.14],[1120,2050,T_BELL+.42]];
 if(t>P[0][2]&&t<P[7][2]){let n=0;while(n<6&&t>P[n+1][2])n++;const a=P[n],b=P[n+1],m=sg(a[2],b[2],t),e=m*m*(3-2*m),near=Math.max(...B.map(q=>Math.exp(-Math.pow((t-q[1])/.045,2))));
  g.save();g.translate(lerp(a[0],b[0],e),lerp(a[1],b[1],e)-Math.sin(m*PI)*(n==2||n==4?70:0));const z=1.85-.4*near;g.scale(z,z);g.beginPath();[[0,0],[0,84],[20,66],[34,98],[52,90],[38,59],[64,59]].forEach(p=>g.lineTo(...p));g.closePath();g.lineJoin="round";g.lineWidth=16;g.strokeStyle=INK;g.stroke();g.fillStyle="#fff";g.fill();g.restore()}}
function name(g,t){const h=sg(.62,T_OUT,t),cx=W/2,cy=LY;
 let G=g.createRadialGradient(cx,cy,40,cx,cy,1250);TH.bg.forEach((c,i)=>G.addColorStop([0,.42,1][i],c));g.fillStyle=G;g.fillRect(-500,-500,W+1000,H+1000);
 g.save();g.globalAlpha=.2;g.globalCompositeOperation="screen";g.translate(cx,cy);g.rotate(t*.6);g.fillStyle=TH.a[1];for(let i=0;i<16;i++){g.beginPath();g.moveTo(0,0);g.arc(0,0,1900,i/16*2*PI,(i+.4)/16*2*PI);g.fill()}g.restore();
 dots(g,INK,.5,(x,y)=>cl((Math.hypot(x-cx,y-cy)-520-90*Math.sin(t*9))/900)*.85);
 rays(g,cx,cy,46,"#fff",.55,Math.floor(t*24)*.9,lerp(620,860,h),3+Math.floor(t*12));
 // shock rings
 for(const[a,w]of[[.5,46],[.6,22]]){const k=sg(a,a+.42,t);if(k>0&&k<1){g.save();g.globalAlpha=1-k;g.lineWidth=w*(1-k)+3;g.strokeStyle="#fff";g.beginPath();g.ellipse(cx,cy,out(k)*1150,out(k)*1150,0,0,7);g.stroke();g.restore()}}
 glow(g,cx,cy,lerp(1000,760,h),.55);
 // ink brush behind the name
 g.save();g.translate(cx,cy);g.rotate(-.11);const bk=out(sg(T_CUT+.03,T_CUT+.2,t));g.fillStyle=INK;for(const[y,w,l]of[[-120,150,900],[105,165,940],[-10,120,1050]]){g.beginPath();g.moveTo(-l*bk,y+20);g.quadraticCurveTo(-l*.5*bk,y-w,l*.4*bk,y-w*.72);g.lineTo(l*bk,y-w*.25);g.lineTo(l*.72*bk,y-w*.05);g.lineTo(l*.94*bk,y+w*.3);g.quadraticCurveTo(0,y+w*1.05,-l*.8*bk,y+w*.42);g.fill()}g.restore();
 for(let i=0;i<7;i++)if((Math.floor(t*24)+i)%3){const q=i*.9+.3;bolt(g,cx+Math.cos(q)*430,cy+Math.sin(q)*300,q,330+i*30,50+i*11+Math.floor(t*24)*17,8)}
 const r=rnd(5);for(let i=0;i<40;i++){const q=r()*2*PI,d=lerp(90,460+r()*900,out(sg(T_CUT,T_CUT+.6,t)))+h*80,s=12+r()*44,x=cx+Math.cos(q)*d,y=cy+Math.sin(q)*d,c=[TH.a[1],TH.b[1],"#fff"][i%3];g.save();g.strokeStyle=c;g.lineWidth=s*.22;g.lineCap="round";g.globalAlpha=.6*(1-h*.7);g.beginPath();g.moveTo(x,y);g.lineTo(x-Math.cos(q)*s*5*(1-h),y-Math.sin(q)*s*5*(1-h));g.stroke();g.restore();g.fillStyle=c;star(g,x,y,s,q+t*3)}
 const hit=x=>t>x?Math.exp(-(t-x)*13):0,sh=hit(.53)+.5*hit(T_CLK);g.save();g.translate(cx+Math.sin(t*150)*30*sh,LY+Math.cos(t*130)*28*sh);logo(g,t);
 if(TH.label){const k=out(sg(.68,.84,t));if(k>0){g.textAlign="center";g.textBaseline="alphabetic";g.font="900 96px Montserrat";const w=g.measureText(TH.label).width+130;g.translate(lerp(1300,0,k),452);g.rotate(-.05);g.transform(1,0,-.22,1,0,0);g.fillStyle=INK;g.fillRect(-w/2-16,-80+12,w+32,164);g.fillStyle="#fff";g.fillRect(-w/2,-68,w,136);g.fillStyle=TH.bg[1];g.fillText(TH.label,0,35)}}
 g.restore();subscribe(g,t)}
// slanted halves: side -1 above the cut, +1 below it
function half(g,src,side,ang,d,spin){g.save();g.translate(W/2,H/2);g.rotate(ang);g.translate(side*d*.35,side*d);g.beginPath();g.rect(-3000,side<0?-3000:0,6000,3000);g.clip();g.rotate(-ang+side*spin);g.drawImage(src,-W/2-M,-H/2-M);g.restore()}
function blade(g,ang,k,a){if(a<=0)return;g.save();g.translate(W/2,H/2);g.rotate(ang);const L=1500,x=lerp(-L*1.5,0,out(k)),th=lerp(54,5,1-a);
 for(const[c,m]of[[PK,2.6],[CY,1.7],["#fff",1]]){g.fillStyle=c;g.globalAlpha=m>1?.75*a:a;g.beginPath();g.moveTo(x-L,0);g.quadraticCurveTo(x,-th*m,x+L,0);g.quadraticCurveTo(x,th*m,x-L,0);g.fill()}g.restore()}
const M=500,A=document.createElement("canvas");A.width=W+2*M;A.height=H+2*M;const ga=A.getContext("2d");ga.translate(M,M); // margin, so a sliding half never shows its edge
function draw(g,t){g.clearRect(0,0,W,H);
 const a1=-.62,a2=.5;
 if(t<T_CUT){eye(g,t);blade(g,a1,sg(T_CUT-.09,T_CUT,t),sg(T_CUT-.09,T_CUT-.03,t));return}
 if(t<T_CUT+.04){eye(ga,T_CUT-.001);g.save();g.filter="grayscale(1) contrast(5) invert(1)";half(g,A,-1,a1,26,0);half(g,A,1,a1,26,0);g.restore();blade(g,a1,1,1);return} // one impact frame
 if(t<T_OUT){name(g,t);const k=sg(T_CUT,T_CUT+.26,t);if(k<1){eye(ga,T_CUT-.001);const d=inn(k)*900+k*900;half(g,A,-1,a1,d,-.12*k);half(g,A,1,a1,d,-.12*k)}
  blade(g,a1,1,1-sg(T_CUT,T_CUT+.16,t));blade(g,a2,sg(T_OUT-.09,T_OUT,t),sg(T_OUT-.09,T_OUT-.03,t));return}
 name(ga,T_OUT-.001);const k=sg(T_OUT,T_END,t),d=inn(k)*800+k*1000;if(k<1){half(g,A,-1,a2,d,.1*k);half(g,A,1,a2,d,.1*k);
  const r=rnd(9);for(let i=0;i<16;i++){const x=(r()-.5)*1300,z=50+r()*110,v=(r()-.5)*2*(500+900*k),X=W/2+x*Math.cos(a2)-v*k*Math.sin(a2)*1.4,Y=H/2+x*Math.sin(a2)+v*k*1.4;g.save();g.globalAlpha=1-k*k;g.translate(X,Y);g.rotate(k*6*(r()-.5)+i);g.beginPath();g.moveTo(-z,z*.4);g.lineTo(z*.3,-z);g.lineTo(z,z*.7);g.closePath();g.fillStyle=[TH.a[1],TH.b[1],"#fff",TH.bg[1]][i%4];g.fill();g.lineWidth=7;g.strokeStyle=INK;g.stroke();g.restore()}}
 blade(g,a2,1,1-sg(T_OUT,T_OUT+.16,t))}
