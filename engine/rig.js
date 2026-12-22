// ===== Viral Shorts_rcm : 2D character + light kit =====
const W=1080,H=1920,PI=Math.PI,TAU=PI*2;
const cl=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),lerp=(a,b,t)=>a+(b-a)*t,ss=(a,b,x)=>{x=cl((x-a)/(b-a));return x*x*(3-2*x)},back=(x,s=1.7)=>{x=cl(x)-1;return 1+(s+1)*x*x*x+s*x*x},out3=x=>1-Math.pow(1-cl(x),3);
const rnd=s=>()=>{s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
const C={ink:"#1a1240",night:"#241a5e",vio:"#5a35d6",coral:"#ff5a5f",amber:"#ffb52e",mint:"#35dcb6",cream:"#fff4e0",sky:"#59b8ff"};
const hx=h=>[1,3,5].map(i=>parseInt(h.slice(i,i+2),16)),mx=(a,b,t)=>{a=hx(a);b=hx(b);return"#"+a.map((v,i)=>Math.round(v+(b[i]-v)*t).toString(16).padStart(2,"0")).join("")};
const dk=(c,k=.35)=>mx(c,"#1d0f4a",k),lt=(c,k=.3)=>mx(c,"#fff2d8",k);
const mk=(w,h,f)=>{const c=document.createElement("canvas");c.width=w;c.height=h;f&&f(c.getContext("2d"),w,h);return c};
const cache={};const C_=(k,w,h,f)=>cache[k]??=mk(w,h,f);
let L={x:-1,y:-1,rim:"#ffd9a0",rim2:"#59d8ff"}; // light direction and rims
const SKINS=new Set();
// painted shape : gradient + clipped shadow crescent + rim light + tinted contour
function S(g,p,c,o={}){const{sh=22,line=4.5,rim=1,rim2=0,box,k=.34,uni=0}=o;const D=SKINS.has(c)?(q,z)=>mx(q,z>.5?'#5a1838':'#b8323f',z*.9):dk;if(uni&&line){g.strokeStyle=D(c,.62);g.lineWidth=line*2;g.lineJoin='round';g.stroke(p)}g.save();let f=c;if(box){const G=g.createLinearGradient(box[0],box[1],box[2],box[3]);G.addColorStop(0,lt(c,.16));G.addColorStop(.5,c);G.addColorStop(1,dk(c,.2));f=G}
 g.fillStyle=f;g.fill(p);g.save();g.clip(p);
 const cres=(dx,dy,col,a,m)=>{if(uni){const T=S.tmp??=mk(1100,1100),z=T.getContext('2d');const[ux,uy]=uni;z.setTransform(1,0,0,1,0,0);z.globalCompositeOperation='source-over';z.fillStyle=col;z.fillRect(0,0,1100,1100);z.globalCompositeOperation='destination-out';z.translate(550-ux+dx,550-uy+dy);z.fillStyle='#000';z.fill(p);g.globalAlpha=a;g.globalCompositeOperation=m||'source-over';g.drawImage(T,ux-550,uy-550);g.globalAlpha=1;g.globalCompositeOperation='source-over';return}const q=new Path2D();q.rect(-4000,-4000,8000,8000);q.addPath(p,new DOMMatrix().translate(dx,dy));g.globalAlpha=a;g.globalCompositeOperation=m||"source-over";g.fillStyle=col;g.fill(q,"evenodd");g.globalAlpha=1;g.globalCompositeOperation="source-over"};
 if(sh){cres(L.x*sh,L.y*sh*.6,D(c,k),.5);cres(L.x*sh*.45,L.y*sh*.3,D(c,k+.1),.42)}
 if(rim)cres(-L.x*7*rim,-L.y*5*rim,L.rim,.75,"screen");if(rim2)cres(L.x*8*rim2,0,L.rim2,.5,"screen");g.restore();
 if(line&&!uni){g.strokeStyle=D(c,.62);g.lineWidth=line;g.lineJoin="round";g.stroke(p)}g.restore()}
const P=s=>new Path2D(s);
const blob=(pts,cl_=true)=>{const p=new Path2D(),n=pts.length;for(let i=0;i<n;i++){const a=pts[(i-1+n)%n],b=pts[i],c=pts[(i+1)%n],d=pts[(i+2)%n];if(i===0)p.moveTo(...b);p.bezierCurveTo(b[0]+(c[0]-a[0])/6,b[1]+(c[1]-a[1])/6,c[0]-(d[0]-b[0])/6,c[1]-(d[1]-b[1])/6,c[0],c[1])}p.closePath();return p};
const ell=(x,y,a,b,r=0)=>{const p=new Path2D();p.ellipse(x,y,a,b,r,0,TAU);return p};
const rr=(x,y,w,h,r)=>{const p=new Path2D();p.roundRect(x,y,w,h,r);return p};
// limb : tapered tube along a 2-bone arm
function limb(g,a,e,h,r0,r1,c,o={}){const mid=new Path2D();for(let i=0;i<=70;i++){const t=i/70,u=1-t,x=u*u*a[0]+2*u*t*e[0]+t*t*h[0],y=u*u*a[1]+2*u*t*e[1]+t*t*h[1],w=lerp(r0,r1,t);mid.moveTo(x+w,y);mid.arc(x,y,w,0,TAU)}S(g,mid,c,{sh:18,uni:e,line:4.5,...o});return Math.atan2(h[1]-e[1],h[0]-e[0])}
const ik=(a,h,l1,l2,s)=>{const dx=h[0]-a[0],dy=h[1]-a[1],d=Math.min(Math.hypot(dx,dy),l1+l2-1),b=Math.atan2(dy,dx),c=Math.acos(cl((l1*l1+d*d-l2*l2)/(2*l1*d),-1,1));const k=1.2;s=(Math.sin(b-1)*l1>0&&0)||s;const A=[a[0]+Math.cos(b+c)*l1*k,a[1]+Math.sin(b+c)*l1*k],B_=[a[0]+Math.cos(b-c)*l1*k,a[1]+Math.sin(b-c)*l1*k];const sc=q=>q[0]*s*1.0+q[1]*.55;return sc(A)>sc(B_)?A:B_;return[a[0]+Math.cos(b+s*c)*l1*k,a[1]+Math.sin(b+s*c)*l1*k]};
// hands (drawn pointing up, wrist at 0,0, ~120 px)
function hand(g,x,y,r,s,skin,kind,flip=1,layer="all"){g.save();g.translate(x,y);g.rotate(r);g.scale(s*flip,s);const F=(x0,y0,x1,y1,w)=>{const a=Math.atan2(y1-y0,x1-x0),p=new Path2D();p.arc(x0,y0,w,a+PI/2,a-PI/2);p.arc(x1,y1,w*.86,a-PI/2,a+PI/2);p.closePath();S(g,p,skin,{sh:7,rim:.6,line:3.6})};const palm=()=>S(g,blob([[-30,8],[-40,-34],[-36,-72],[0,-84],[36,-74],[40,-34],[28,8]]),skin,{sh:14,line:3.6,rim:.7});
 if(kind==="pinch"){ // holds a card : fingers behind, thumb in front
  if(layer!=="front"){F(-22,-66,-26,-122,14);F(6,-72,6,-134,14.5);F(32,-66,36,-120,13.5);palm()}
  if(layer!=="back"){F(-34,-28,-22,-88,16.5)}}
 else if(kind==="open"){F(-28,-68,-46,-128,13.5);F(-8,-78,-12,-148,14);F(14,-78,20,-146,13.5);F(32,-66,48,-122,12.5);palm();F(-34,-26,-76,-62,15)}
 else if(kind==="point"){F(-16,-70,-20,-152,14.5);palm();[[2,-74],[20,-68],[34,-56]].forEach(([a,b])=>F(a,b-12,a-1,b+18,13));F(-32,-30,6,-52,14)}
 else if(kind==="fist"){palm();[[-24,-66],[-5,-74],[15,-72],[32,-62]].forEach(([a,b])=>F(a,b-8,a,b+18,12.5));F(-34,-28,4,-40,14)}
 else if(kind==="thumb"){F(-24,-60,-34,-134,16);palm();[[-26,-62],[-22,-40],[-20,-18]].forEach(([a,b])=>F(a+48,b,a+8,b,12.5))}
 g.restore()}
// eyes
function eye(g,x,y,o,side){let{lx=0,ly=0,open=1,iris="#6b3f1d",skin,wide=1}=o;open*=o.wide>1?1:.88;const w=43*wide,h=47*wide*Math.max(.04,open);g.save();g.translate(x,y);if(open<.12){g.strokeStyle=dk(skin,.75);g.lineWidth=8;g.lineCap="round";g.beginPath();g.moveTo(-w*.9,0);g.quadraticCurveTo(0,open<.05&&o.happy?-26:17,w*.9,0);g.stroke();g.restore();return}
 const e=ell(0,0,w,h);g.fillStyle="#fffdf6";g.fill(e);g.save();g.clip(e);g.fillStyle="rgba(70,50,140,.24)";g.fill(ell(0,-h*1.05-4,w*1.2,h*.75+8));const ix=lx*17,iy=ly*15,R=30;let G=g.createRadialGradient(ix,iy+6,2,ix,iy,R);G.addColorStop(0,lt(iris,.35));G.addColorStop(.65,iris);G.addColorStop(1,dk(iris,.6));g.fillStyle=G;g.fill(ell(ix,iy,R,R*1.04));g.fillStyle="#150b2e";g.fill(ell(ix,iy,15.5,16.5));g.fillStyle="#fff";g.fill(ell(ix-9,iy-11,8,9));g.globalAlpha=.8;g.fill(ell(ix+9,iy+10,4,4));g.restore();
 g.strokeStyle=dk(skin,.8);g.lineCap="round";g.lineWidth=9;g.beginPath();g.ellipse(0,0,w,h,0,PI*1.06,PI*1.94);g.stroke();if(o.lash){g.lineWidth=6;[[.95,-.38,1.32,-.62],[.8,-.66,1.1,-1.0]].forEach(([a,b,c,d])=>{g.beginPath();g.moveTo(side*w*a,h*b);g.lineTo(side*w*c,h*d);g.stroke()})}g.lineWidth=3;g.globalAlpha=.4;g.beginPath();g.ellipse(0,0,w,h,0,PI*.2,PI*.8);g.stroke();g.restore()}
function mouth(g,x,y,o){const{m=0,w=1,smile=.5,kind="talk",skin}=o;g.save();g.translate(x,y);g.lineCap="round";const ln=dk(skin,.72);
 if(kind==="grin"){const p=P(`M-62,-14 Q0,${8} 62,-14 Q50,46 0,48 Q-50,46 -62,-14Z`);g.fillStyle="#5c1030";g.fill(p);g.save();g.clip(p);g.fillStyle="#fffaf0";g.fill(rr(-60,-26,120,34,10));g.fillStyle="#f0667c";g.fill(ell(0,52,34,22));g.restore();g.strokeStyle=ln;g.lineWidth=5.5;g.stroke(p)}
 else if(kind==="smirk"){g.strokeStyle=ln;g.lineWidth=8;g.beginPath();g.moveTo(-36,8);g.quadraticCurveTo(8,20,46,-14);g.stroke();g.lineWidth=5;g.beginPath();g.moveTo(40,-24);g.quadraticCurveTo(54,-16,52,-4);g.stroke()}
 else if(kind==="flat"){g.strokeStyle=ln;g.lineWidth=8;g.beginPath();g.moveTo(-34,2);g.quadraticCurveTo(0,-4,34,4);g.stroke()}
 else if(kind==="o"){const p=ell(0,8,22+4*m,28+8*m);g.fillStyle="#5c1030";g.fill(p);g.save();g.clip(p);g.fillStyle="#f0667c";g.fill(ell(0,34,22,14));g.restore();g.strokeStyle=ln;g.lineWidth=5.5;g.stroke(p)}
 else{const h=5+m*44,ww=(44-10*m*(1-w))*(.8+.3*w),u=-smile*16;if(m<.08){g.strokeStyle=ln;g.lineWidth=7.5;g.beginPath();g.moveTo(-ww,u*.6);g.quadraticCurveTo(0,smile*20,ww,u*.6);g.stroke()}else{const p=P(`M${-ww},${u*.5} Q0,${-7-h*.12} ${ww},${u*.5} Q${ww*.82},${h} 0,${h+3} Q${-ww*.82},${h} ${-ww},${u*.5}Z`);g.fillStyle="#5c1030";g.fill(p);g.save();g.clip(p);g.fillStyle="#fffaf0";g.fill(rr(-ww*.8,-22,ww*1.6,22+Math.min(9,h*.25),8));g.fillStyle="#f0667c";g.fill(ell(0,h+4,ww*.62,h*.42));g.restore();g.strokeStyle=ln;g.lineWidth=5.5;g.lineJoin="round";g.stroke(p)}}
 g.restore()}
const HAIR={
 curlB(g,c){S(g,blob([[-172,-40],[-196,-130],[-150,-222],[-60,-262],[50,-262],[146,-220],[190,-128],[170,-36],[150,30],[-150,30]]),dk(c,.25),{sh:0,rim:0})},
 curl(g,c){const b=[[-150,-118,62],[-120,-190,70],[-46,-228,74],[40,-226,72],[112,-190,68],[150,-122,58],[-70,-150,58],[10,-160,62],[80,-146,54]];const p=new Path2D();b.forEach(([x,y,r])=>p.addPath(ell(x,y,r,r)));g.save();g.strokeStyle=dk(c,.7);g.lineWidth=10;g.stroke(p);b.forEach(([x,y,r],i)=>{const q=ell(x,y,r,r);S(g,q,c,{sh:18,line:0,rim:i<6?1.1:.4});g.strokeStyle=lt(c,.22);g.globalAlpha=.55;g.lineWidth=5;g.lineCap="round";g.beginPath();g.arc(x,y,r*.55,PI*1.0,PI*1.7);g.stroke();g.globalAlpha=1});g.restore()},
 bobB(g,c){S(g,blob([[-186,-60],[-176,-200],[-60,-262],[70,-260],[180,-190],[196,-50],[204,90],[150,168],[-150,168],[-204,90]]),dk(c,.18),{sh:24,rim:1})},
 bob(g,c){S(g,P("M-172,20 C-196,-110 -166,-236 -20,-250 C120,-262 190,-170 172,20 C150,-20 146,-70 130,-104 C70,-70 -40,-76 -96,-150 C-110,-90 -150,-60 -172,20Z"),c,{sh:20,rim:1.2});g.strokeStyle=lt(c,.4);g.globalAlpha=.6;g.lineWidth=9;g.lineCap="round";g.beginPath();g.moveTo(-60,-212);g.quadraticCurveTo(30,-236,104,-186);g.stroke();g.globalAlpha=1},
 capB(g,c){S(g,blob([[-168,-40],[-160,-150],[0,-200],[160,-150],[168,-40],[150,50],[-150,50]]),dk(c,.15),{sh:0,rim:0});S(g,blob([[150,-60],[232,-70],[268,10],[250,120],[204,170],[206,90],[180,30]]),c,{sh:18})},
 cap(g,c,o){S(g,P("M-166,-92 C-160,-250 -60,-272 6,-272 C90,-272 164,-240 168,-92 C90,-128 -90,-128 -166,-92Z"),o.cap,{sh:24,rim:1.2,box:[0,-270,0,-90]});S(g,P("M-186,-86 C-120,-140 120,-140 190,-86 C200,-58 176,-52 150,-58 C60,-86 -60,-86 -148,-58 C-176,-50 -198,-60 -186,-86Z"),dk(o.cap,.12),{sh:10,rim:1});g.fillStyle=C.cream;g.fill(ell(4,-186,40,40));g.fillStyle=C.coral;const s=P("M4,-216 C22,-192 28,-180 28,-172 A24,24 0 0 1 -20,-172 C-20,-180 -14,-192 4,-216Z");g.fill(s);S(g,P("M-164,-70 C-176,-30 -170,20 -156,44 C-150,0 -146,-40 -128,-66Z"),c,{sh:8});S(g,P("M164,-70 C176,-30 170,20 156,44 C150,0 146,-40 128,-66Z"),c,{sh:8})},
 oldB(g,c){},
 old(g,c){S(g,blob([[-176,20],[-190,-60],[-168,-130],[-140,-92],[-146,-20]]),c,{sh:10});S(g,blob([[176,20],[190,-60],[168,-130],[140,-92],[146,-20]]),c,{sh:10})},
};
// head, origin = chin-neck joint
function head(g,o){const{skin,hair,hs,turn=0,tilt=0,brow=[0,0],jaw=0}=o;g.save();g.rotate(tilt);g.translate(0,-170);const T=turn*26;
 HAIR[hs+"B"]&&HAIR[hs+"B"](g,hair);for(const s of[-1,1]){const x=s*160-T*.6;S(g,blob([[x-24,-6],[x+s*10,-44],[x+s*34,-24],[x+s*28,26],[x,40]]),skin,{sh:9});g.strokeStyle=dk(skin,.45);g.lineWidth=5;g.beginPath();g.arc(x+s*12,0,15,s>0?PI*1.1:-PI*.1,s>0?PI*2.1:PI*.9);g.stroke()}
 const J=jaw*14;S(g,P(`M-158,-60 C-166,-190 -80,-226 0,-226 C80,-226 166,-190 158,-60 C156,40 128,${112+J} 62,${152+J} C30,${170+J} -30,${170+J} -62,${152+J} C-128,${112+J} -156,40 -158,-60Z`),skin,{sh:34,rim2:.8,rim:.5,box:[0,-226,0,170]});
 g.save();const bl=(x)=>{const G=g.createRadialGradient(x,52,4,x,52,52);G.addColorStop(0,"rgba(255,80,90,.42)");G.addColorStop(1,"rgba(255,80,90,0)");g.fillStyle=G;g.fillRect(x-60,-10,120,120)};bl(-98+T);bl(98+T);g.restore();
 if(o.beard){S(g,P(`M-162,-40 C-154,40 -136,74 -92,82 C-60,66 -30,62 0,70 C30,62 60,66 92,82 C136,74 154,40 162,-40 C170,90 124,${186+J} 60,${204+J} C30,${222+J} -30,${222+J} -60,${204+J} C-124,${186+J} -170,90 -162,-40Z`),o.beard,{sh:26,rim:.6})}
 const ex=70,ey=-26;for(const s of[-1,1])eye(g,s*ex+T,ey,{...o,skin},s);
 if(o.glasses){g.strokeStyle=o.glasses;g.lineWidth=11;for(const s of[-1,1]){g.stroke(ell(s*ex+T,ey+2,62,60));g.fillStyle="rgba(190,235,255,.13)";g.fill(ell(s*ex+T,ey+2,62,60))}g.beginPath();g.moveTo(T-10,ey-4);g.lineTo(T+10,ey-4);g.stroke()}
 for(const s of[-1,1]){const b=brow[s<0?0:1];g.save();g.translate(s*ex+T,ey-74-b*24-(o.up??0)*18);g.rotate(s*((o.ang??0)*.4-.07));S(g,P(`M${-s*44},8 C${-s*20},-16 ${s*24},-20 ${s*52},4 C${s*24},-2 ${-s*16},2 ${-s*42},22Z`),dk(hair,.1),{sh:0,rim:0,line:6});g.restore()}
 g.fillStyle=dk(skin,.3);g.globalAlpha=.55;g.fill(P(`M${T*1.5-22},44 Q${T*1.5+2},62 ${T*1.5+26},42 Q${T*1.5+2},52 ${T*1.5-22},44Z`));g.globalAlpha=.8;g.fillStyle=lt(skin,.6);g.fill(ell(T*1.5-6,24,9,12));g.globalAlpha=1;
 mouth(g,T*1.1+2,(o.beard?116:98)+J*.4,{...o,skin});if(o.mst)S(g,P(`M${T},58 C${T+30},42 ${T+80},52 ${T+100},88 C${T+66},82 ${T+30},86 ${T},76 C${T-30},86 ${T-66},82 ${T-100},88 C${T-80},52 ${T-30},42 ${T},58Z`),o.mst,{sh:6,rim:.5});if(o.beard)S(g,P(`M${T},62 C${T+34},44 ${T+76},58 ${T+92},92 C${T+60},84 ${T+30},90 ${T},80 C${T-30},90 ${T-60},84 ${T-92},92 C${T-76},58 ${T-34},44 ${T},62Z`),lt(o.beard,.3),{sh:6,rim:.5});
 HAIR[hs](g,hair,o);g.restore()}
// full upper body ; origin = base of the neck. hands in local px
function person(g,x,y,s,o){const{skin,top,t=0}=o;g.save();g.translate(x,y+Math.sin(t*2.1+(o.ph??0))*3);g.scale(s,s);g.rotate(o.lean??0);const br=1+.008*Math.sin(t*2.1+(o.ph??0));
 const sl=[-172,86],sr=[172,86],HL=o.hl,HR=o.hr;const arm=(sh,h,sd)=>{if(!h)return;const e=ik(sh,h.p,215,205,h.b??-sd*-1);const a=limb(g,sh,e,h.p,64,46,top);const wx=h.p[0],wy=h.p[1];S(g,(()=>{const p=new Path2D();p.addPath(rr(-50,-20,100,40,16),new DOMMatrix().translate(wx,wy).rotate((a+PI/2)*180/PI));return p})(),dk(top,.14),{sh:8});const r=h.r??a+PI/2;hand(g,wx+Math.cos(a)*14,wy+Math.sin(a)*14,r,h.s??1.12,skin,h.k??"open",h.f??-sd,h.k==="pinch"&&h.card?"back":"all");if(h.card){h.card(g,wx+Math.cos(r-PI/2)*150,wy+Math.sin(r-PI/2)*150,r);hand(g,wx+Math.cos(a)*14,wy+Math.sin(a)*14,r,h.s??1.12,skin,"pinch",h.f??-sd,"front")}};
 if(HL&&HL.back)arm(sl,HL,-1);if(HR&&HR.back)arm(sr,HR,1);
 if(o.hood)S(g,blob([[-150,40],[-168,-20],[-110,-64],[110,-64],[168,-20],[150,40],[0,96]]),dk(top,.22),{sh:0});
 S(g,P("M-52,-70 L-58,60 Q0,110 58,60 L52,-70Z"),dk(skin,.14),{sh:0,rim:0});g.save();g.scale(br,1);
 S(g,P("M-74,26 C-150,34 -214,60 -232,130 C-252,230 -226,420 -230,1500 L230,1500 C226,420 252,230 232,130 C214,60 150,34 74,26 C50,84 -50,84 -74,26Z"),top,{sh:44,rim:1.3,rim2:1,box:[0,20,0,640]});
 if(o.hood){S(g,P("M-92,18 C-130,50 -120,96 -20,142 C-10,120 -10,100 -14,92 C-60,80 -78,54 -92,18Z"),dk(top,.06),{sh:10});S(g,P("M92,18 C130,50 120,96 20,142 C10,120 10,100 14,92 C60,80 78,54 92,18Z"),dk(top,.06),{sh:10});g.strokeStyle=C.cream;g.lineWidth=9;g.lineCap="round";for(const q of[-1,1]){g.beginPath();g.moveTo(q*36,124);g.quadraticCurveTo(q*44,190,q*(38+4*Math.sin(t*3)),250);g.stroke()}S(g,P("M-140,430 L140,430 L170,600 L-170,600Z"),dk(top,.08),{sh:14})}
 if(o.apron){S(g,P("M-120,120 L120,120 L190,1500 L-190,1500Z"),o.apron,{sh:26,box:[0,120,0,640]});g.strokeStyle=dk(o.apron,.2);g.lineWidth=20;for(const q of[-1,1]){g.beginPath();g.moveTo(q*110,126);g.quadraticCurveTo(q*120,60,q*82,34);g.stroke()}g.fillStyle=C.cream;g.fill(rr(-104,210,96,56,10));g.fillStyle=C.coral;g.font="900 32px Montserrat";g.textAlign="center";g.fillText(o.name??"DOT",-56,250)}
 if(o.shirt){g.strokeStyle=dk(top,.35);g.lineWidth=5;g.beginPath();g.moveTo(0,90);g.lineTo(0,1500);g.stroke();for(let i=0;i<4;i++){g.fillStyle=C.cream;g.fill(ell(0,150+i*110,9,9))}S(g,P("M-80,20 L-4,104 L-90,130 L-124,40Z"),lt(top,.14),{sh:8});S(g,P("M80,20 L4,104 L90,130 L124,40Z"),lt(top,.14),{sh:8})}
 if(o.scarf)S(g,blob([[-104,10],[0,60],[104,10],[116,56],[0,118],[-116,56]]),o.scarf,{sh:14});g.restore();
 if(HL&&!HL.back&&HL.under)arm(sl,HL,-1);if(HR&&!HR.back&&HR.under)arm(sr,HR,1);
 g.save();g.translate((o.hx??0),-34+(o.hy??0));g.save();g.translate(-(o.hx??0),34-(o.hy??0));g.clip(P("M-52,-70 L-58,60 Q0,110 58,60 L52,-70Z"));g.globalAlpha=.4;g.fillStyle="#5a1838";g.fill(ell(8,-14,96,44));g.restore();head(g,o);g.restore();
 if(HL&&!HL.back&&!HL.under)arm(sl,HL,-1);if(HR&&!HR.back&&!HR.under)arm(sr,HR,1);g.restore()}
const CAST={milo:{skin:"#e9a26e",hair:"#3a2358",hs:"curl",top:"#ffb52e",hood:1,iris:"#3f7a4a"},dot:{skin:"#8d5a3c",hair:"#2a1633",hs:"cap",cap:"#22bfa0",top:"#f3efe6",apron:"#22a890",iris:"#4a2a16",lash:1},rosa:{skin:"#ffcfae",hair:"#d9452f",hs:"bob",top:"#4a56e0",scarf:"#ffd166",iris:"#2f7fc4",lash:1},gus:{skin:"#f0b48c",hair:"#e8e4ee",hs:"old",beard:"#e8e4ee",glasses:"#33205c",top:"#d8486a",shirt:1,iris:"#5a6b7a"}};
const blink=(t,s=0)=>{const p=(t+s)%3.1;return p<.13?Math.abs(p-.065)/.065:1};

CAST.hank={skin:'#eab088',hair:'#5a3a2a',hs:'ranger',cap:'#8a6a3c',top:'#5d7a3e',shirt:1,iris:'#3a6a8a',mst:'#5a3a2a'};
HAIR.rangerB=(g,c)=>{};HAIR.ranger=(g,c,o)=>{S(g,blob([[-170,20],[-184,-50],[-166,-110],[-136,-90],[-146,-10]]),c,{sh:8});S(g,blob([[170,20],[184,-50],[166,-110],[136,-90],[146,-10]]),c,{sh:8});S(g,P('M-150,-104 C-150,-230 -110,-292 -40,-286 C-16,-270 16,-270 40,-286 C110,-292 150,-230 150,-104Z'),o.cap,{sh:26,rim:1.2});g.fillStyle='#4a2f1c';g.fill(P('M-151,-140 Q0,-168 151,-140 L152,-104 Q0,-134 -152,-104Z'));S(g,P('M-262,-104 C-170,-150 170,-150 262,-104 C270,-84 200,-92 150,-100 C60,-124 -60,-124 -150,-100 C-200,-92 -270,-84 -262,-104Z'),o.cap,{sh:10,rim:1.2})};
Object.values(CAST).forEach(c=>{SKINS.add(c.skin);SKINS.add(dk(c.skin,.14))});
