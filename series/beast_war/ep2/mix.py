import json,numpy as np,soundfile as sf
from scipy import signal
from dsp import *
import instruments as I, sfx_gen as X
D=json.load(open('../total.json'))/30; N=ns(D); m2=I.m2f
v,_=sf.read('../voice.wav'); v=signal.resample_poly(v,2,1); V=np.zeros(N); V[:min(N,len(v))]=v[:N]
V=hp(V,75); V=peq(V,230,1.5,1); V=peq(V,3400,2.5,.9); 
# compression douce
e=np.sqrt(signal.sosfiltfilt(signal.butter(1,12,fs=SR,output='sos'),V**2).clip(1e-9)); g=np.minimum(1,(e/.09)**-.4); V=V*g
V=norm_to(V,-15.5,"integrated")
if isinstance(V,tuple): V=V[0]
V=st(V); V=V+convolve_st(V,make_ir(.35,7))*.02



M=np.zeros((2,N)); r=rng(51)
def cut(a,b,f=.03):
    w=np.ones(N); i,j=ns(a),min(N,ns(b)); w[i:j]=0; w=signal.fftconvolve(w,np.hanning(ns(f))/np.hanning(ns(f)).sum(),'same'); M[:]*=w
B=60/108
def kick(): t=tt(.22); return np.sin(TAU*np.cumsum(48+110*np.exp(-t*42))/SR)*np.exp(-t*16)
def clap(): t=tt(.16); e=np.exp(-t*38)+.7*np.exp(-np.abs(t-.012)*300)+.6*np.exp(-np.abs(t-.024)*300); return bp(r.standard_normal(len(t)),900,5200)*e

VO={v['id']:(v['t0'],v['t1']) for v in json.load(open('../voice.json'))}; WD=json.load(open('../words.json'))
def wt(i,w,n=0): return [x[2] for x in WD if x[0]==i and x[1]==w][n]
B=60/120
FC=[(41,(57,60,65)),(41,(57,60,65)),(46,(58,62,65)),(48,(58,60,64))]
FM=[[(0,77),(.5,81),(1,84),(1.5,81),(2.25,82),(3,79)],[(0,81),(.75,77),(1.5,72),(2.5,77)],[(0,82),(.5,86),(1,89),(1.75,86),(2.5,82),(3,86)],[(0,84),(1,82),(1.5,79),(2.5,76),(3,79)]]
def fun(a,b,k=0,l=1.,mel=1,dr=1):
    t=a
    while t<b-.05:
        rt,ch=FC[k%4]
        for q,o in ((0,0),(1,7),(2,0),(3,7)): 
            if t+q*B<b: place(M,I.brass(m2(rt+o-(12 if o else 0)),.2,.6*l,r,"tuba"),t+q*B,.28); place(M,I.pluck(m2(rt+o),.9*l,r,.25,.6,.12),t+q*B,.7)
        for q in (.5,1.5,2.5,3.5):
            if t+q*B<b:
                for j,n in enumerate(ch): place(M,pan(I.pluck(m2(n+12),.5*l,r,.12,1.),-.4+.3*j),t+q*B,.5)
        if dr:
            for q in range(4):
                if t+q*B<b: place(M,kick() if q%2==0 else clap(),t+q*B,.45 if q%2==0 else .22)
            for q in range(8):
                if t+q*B/2<b: place(M,pan(hp(r.standard_normal(ns(.04)),7000)*np.exp(-tt(.04)*100),.4),t+q*B/2,.1)
        if mel:
            for q,n in FM[k%4]:
                if t+q*B<b: place(M,pan(I.pluck(m2(n),.8*l,r,.3,1.),.15),t+q*B,.6); place(M,pan(I.vibes(m2(n),.35*l,r,.4),-.15),t+q*B,.3)
        t+=4*B; k+=1
def stab(t,ch=(41,53,57,60,65),v=.95,d=.32):
    for h in ch: place(M,I.brass(m2(h),d,v,r,"stab"),t,.26)
    place(M,kick(),t,.9); place(M,I.timpani(m2(41),.9,r),t,.6)

def snr(t,v=.5): x=tt(.16); place(M,(bp(r.standard_normal(len(x)),1200,7000)*np.exp(-x*26)+.5*np.sin(TAU*190*x)*np.exp(-x*30))*v,t,.42)
def roll(a,b):
    t=a
    while t<b: snr(t,.18+.5*(t-a)/(b-a)); t+=.055
def slide(t,d,a,b): x=tt(d); place(M,fades(sum(np.sin(TAU*k*np.cumsum(m2(a)*(m2(b)/m2(a))**(x/d))/SR)/k for k in(1,2,3))*.3,.02,.05),t,.3)
# ===== SCORE: rewrite from here for each video =====
# Ep. 2: A minor / E phrygian. Glass bells and a tiptoe waltz on plucked strings, horns for the falling city, no war march
A=lambda i:VO[i][0]
FE=wt('hook','fell'); EY=wt('eye','eye'); LK=wt('eye','looking'); TE_=wt('shadow','the'); UN=wt('worked','until'); TO=wt('worked','touched'); CF=wt('rise','fell'); BI=wt('bite','bit'); HO=wt('bite','held'); BU=wt('saved','but'); MO=wt('saved','moon'); YO=wt('found','you'); CA=wt('claw','came'); IT=wt('took','it',1); TK=wt('took','took'); NO=wt('took','nova'); END=NO+.42
def pads(t,d,ch,v=.5,a=.15): place(M,I.pad([m2(n) for n in ch],d,v,r,att=a),t,.6)
def low(t,n,d=.5,v=.9): place(M,I.brass(m2(n),d,v,r,"tuba"),t,.42)
def drum(t,v=1.,n=40): place(M,I.timpani(m2(n),v,r),t,.6); place(M,kick(),t,.5*v)
def hit(t,ch,d=.9,v=.95):
    for h in ch: place(M,I.brass(m2(h),d,v,r,"tuba" if h<43 else "stab"),t,.22)
def piz(t,n,v=.8,p=0.): place(M,pan(I.pluck(m2(n),v,r,.16,.6,.12),p),t,.75)
def bell(t,n,v=.6,p=0.): place(M,pan(I.vibes(m2(n),v,r,.8),p),t,.45)
def waltz(t0,t1,ch,B=.3,v=1.,mel=None):
    t=t0;k=0
    while t<t1-.05:
        rt,c3=ch[(k//3)%len(ch)]
        if k%3==0: piz(t,rt,.95*v); place(M,I.brass(m2(rt),.12,.4*v,r,"tuba"),t,.22)
        else:
            for j,n in enumerate(c3): piz(t,n,.5*v,-.4+.4*j)
        if mel and mel[k%len(mel)]: bell(t,mel[k%len(mel)],.6*v,.2)
        t+=B;k+=1
def rise(t0,t1,n0,n1,v=.7):
    K=n1-n0
    for i in range(K):
        t=t0+(t1-t0)*(i/K)**.8; piz(t,n0+i,v*(.5+.5*i/K),(-.5,.5)[i%2]); piz(t,n0+i+7,v*.5)
pads(0,2.7,(33,45,52,57,60),.55,.05); hit(.03,(33,45,52),.5,.8); drum(.03,.8,33)
for i in range(3): drum(.45+i*.28,.5+.15*i,33)
hit(FE,(41,53,57,60,65),.7); drum(FE,1.,41); rise(FE,FE+1.25,57,86,.8)
pads(A('eye'),2.9,(40,52,53,59),.5,.1); low(A('eye'),28,.9,.9); hit(EY,(40,52,53,59),.5,.7); drum(EY,.8)
for i,n in enumerate((88,89,83,81,76,77,71,69)): bell(LK+i*.17,n,.55,(-.5,.5)[i%2])
W1=[(45,(57,60,64)),(43,(55,59,64)),(41,(57,60,65)),(40,(56,59,64))]
waltz(A('nova'),A('shadow')-.1,W1,.29,.95,[81,0,84,83,0,79,77,0,81,80,83,0])
pads(A('nova'),3.4,(45,57,64),.25,.3)
waltz(A('shadow'),TE_-.1,W1[2:],.29,.8)
hit(TE_,(38,50,53,57,62),1.1,.85); drum(TE_,.9,38); pads(TE_,1.6,(38,50,57,65),.45,.05)
# tiptoe : one plucked note for each step
for i,n in enumerate((57,64,60,64,56,64,59,62)): piz(A('tip')+.04+i*.192,n,.85,(-.3,.3)[i%2]); piz(A('tip')+.04+i*.192,n-12,.6)
LU=[76,0,0,72,0,74,76,0,0,69,0,0]
t=A('under')
for i in range(8):
    n=LU[i]
    if n: place(M,I.musicbox(m2(n),.75,r),t+i*.31,.55)
    if i%3==0: piz(t+i*.31,(45,41,38)[i//3],.6)
pads(A('under'),2.5,(45,52,60),.25,.4)
pads(A('worked'),1.0,(48,55,60,64),.45,.05)
for i,n in enumerate((72,76,79,84)): bell(A('worked')+i*.11,n,.6)
pads(UN,2.3,(40,41,47,53),.55,.25); low(TO,28,1.0,.8)
for i in range(9): bell(TO+.05+i*.1,76+i,.5,(-.6,.6)[i%2])
for i in range(3): drum(A('rise')-.05+i*.21,.6+.15*i,40)
hit(CF,(33,45,52,57,60,64),1.1,1.); drum(CF,1.,33); rise(CF,CF+1.35,52,83,.95); pads(A('rise'),2.0,(33,45,52,60),.5,.1)
t=A('bite')-.1;k=0
while t<BI-.08: piz(t,40+k,.9); drum(t,.4+.08*k,40); t+=.11; k+=1
hit(BI,(29,41,53,57,60,65),.6,1.); drum(BI,1.,41)
t=BI+.3;k=0
while t<A('saved')-.12:
    piz(t,(41,53,48,53,43,55,50,55)[k%8],.95,(-.2,.2)[k%2])
    if k%4==0: drum(t,.8,41 if k%8<4 else 43)
    if k%8==4: hit(t,(43,55,59,62,67),.3,.6)
    t+=.125;k+=1
hit(A('saved'),(36,48,55,60,64,67),1.2,.95); drum(A('saved'),1.,36)
for q_,n in ((0,72),(.3,76),(.45,79),(.75,84),(1.05,83)): bell(A('saved')+q_,n,.75); place(M,I.brass(m2(n-12),.24,.7,r,"horn"),A('saved')+q_,.24)
cut(BU-.1,BU-.02); pads(BU,2.2,(40,46,52,58),.5,.3)
for i in range(6): drum(BU+.1+i*(.36-.02*i),.35+.1*i,40)
low(MO,28,1.2,1.)
cut(A('found')-.14,A('found')-.04); pads(A('found'),1.9,(28,40,41,47),.6,.1); low(YO,27,1.1,1.); drum(YO,1.,39); hit(YO,(39,51,54,57,60),.8,.7)
for i,n in enumerate((93,92,88,87,84,81,80,76,75,72,69,68)): bell(A('claw')+i*.13,n,.6,(-.6,.6)[i%2])
pads(A('claw'),2.,(33,40,45,46),.55,.2)
for i in range(7): drum(A('claw')+.1+i*.24,.5+.07*i,(33,34)[i%2])
cut(A('took')-.1,A('took')-.02); pads(A('took'),1.4,(45,52,60),.4,.1); piz(A('took')+.3,57,.7); piz(A('took')+.7,60,.7)
hit(TK,(34,46,53,58,62),.35,.9); drum(TK,1.,34)
hit(END,(33,45,52,57,60,63,69),1.1,1.); drum(END,1.,33); rise(END+.1,END+1.1,60,88,.7)
# ===== end of SCORE =====
M+=convolve_st(M,make_ir(.6,3))*.10
S=np.zeros((2,N)); q=rng(9)
def fx(x,t,db=0,p=0.):
    x=np.asarray(x,float); x=x/(abs(x).max()+1e-9); place(S,pan(x,p) if x.ndim==1 else x,t,dbg(db-6))
def boom(big=1.):
    t=tt(3.2); a=np.sin(TAU*np.cumsum(30+70*np.exp(-t*7))/SR)*np.exp(-t*2.1); n=lp(q.standard_normal(len(t)),900)*np.exp(-t*2.6)*.55; c=lp(q.standard_normal(len(t)),7000)*np.exp(-t*28)*.9; return fades(np.tanh((a+n+c)*2.2*big),.001,.4)
def splat(k=1.):
    t=tt(.4); return lp(q.standard_normal(len(t)),1500*k)*np.exp(-t*20)+.8*np.sin(TAU*np.cumsum(190*np.exp(-t*16)+55)/SR)*np.exp(-t*15)
def pop(f=500): t=tt(.14); return np.sin(TAU*np.cumsum(f*(1+2.*t/.14))/SR)*np.exp(-t*28)
def thud(f=70): t=tt(.5); return np.sin(TAU*np.cumsum(f*(.6+np.exp(-t*20)))/SR)*np.exp(-t*10)+.5*lp(q.standard_normal(len(t)),500)*np.exp(-t*24)
def whis(d,a,b): t=tt(d); return fades(np.sin(TAU*np.cumsum(a*(b/a)**(t/d))/SR)*(.4+.6*t/d),.05,.02)
def gull(): t=tt(.42); f=1050+500*np.sin(np.pi*np.minimum(1,t/.3))-250*t/.42; return fades(sum(np.sin(TAU*k*np.cumsum(f)/SR)/k for k in (1,2,3,4))*(.6+.4*np.sin(TAU*28*t)),.03,.12)
def sizz(d): return fades(hp(q.standard_normal(ns(d)),3500)*(.6+.4*smooth_noise(ns(d),q,18)),.05,.05)
def metal():
    t=tt(1.4); return sum(np.sin(TAU*f*t)*np.exp(-t*d)*a for f,d,a in ((213,7,1),(377,9,.8),(611,11,.7),(1040,13,.5),(1733,16,.4),(2710,20,.3)))+hp(q.standard_normal(len(t)),900)*np.exp(-t*16)*.9
def wh(d=.4): return X.whoosh(d,q)



def ding(n=84): return I.glock(m2(n),.9,q,1.)
def poof(): return X.whoosh(.35,q,peak=.08,f_lo=300,f_hi=1600)
def coin(): return X.clink(q,q.uniform(3200,4800),.22)
def register(): # caisse : cla-ching
    y=np.zeros(ns(1.1)); a=X.clink(q,1900,.12); y[:len(a)]+=a
    for f in (2637,3520,5274): t=tt(1.); y[ns(.1):ns(.1)+len(t)]+=np.sin(TAU*f*t)*np.exp(-t*6)*.6
    d=X.rattle(.25,q); d=d.mean(0) if d.ndim>1 else d; y[ns(.1):ns(.1)+len(d)]+=.25*d/abs(d).max(); return y
def beep(): t=tt(.17); return fades(np.sin(TAU*1975*t)+.4*np.sin(TAU*3950*t),.004,.02)
def crunch(): t=tt(.15); return bp(q.standard_normal(len(t)),700,5200)*np.exp(-t*26)*(np.sin(TAU*36*t)>-.2)
def knock(f=230): t=tt(.2); return (np.sin(TAU*np.cumsum(f*(.7+np.exp(-t*60)))/SR)+.6*bp(q.standard_normal(len(t)),400,1800))*np.exp(-t*34)
def cry(): t=tt(.8); f=560*(1-.25*t/.8)*(1+.05*np.sin(TAU*7*t)); return reson(sum(np.sin(TAU*h*np.cumsum(f)/SR)/h for h in range(1,7)),1000,1.3)*np.sin(np.pi*t/.8)**.6
def flut(d): t=tt(d); return lp(q.standard_normal(len(t)),2200)*np.abs(np.sin(TAU*11*t))*np.sin(np.pi*t/d)
def mono(x): return x.mean(0) if x.ndim>1 else x
def boing(d=.45,f0=180): t=tt(d); f=f0*(1+.7*np.sin(TAU*13*t)*np.exp(-t*5)+.9*t); return np.sin(TAU*np.cumsum(f)/SR)*np.exp(-t*5.5)


def drone(d,f=88): x=tt(d); return fades((sum(np.sin(TAU*f*k*x*(1+.004*np.sin(TAU*5*x)))/k for k in range(1,8))+.6*bp(q.standard_normal(len(x)),200,900))*(.8+.2*np.sin(TAU*22*x)),.25,.4)
def wind(d): x=tt(d); return fades(bp(q.standard_normal(len(x)),400,2400)*(.6+.4*smooth_noise(len(x),q,4)),.1,.25)
def eek(f=700,d=.55): x=tt(d); ff=f*(1+.35*np.sin(np.pi*x/d))*(1+.04*np.sin(TAU*13*x)); return reson(sum(np.sin(TAU*h*np.cumsum(ff)/SR)/h for h in range(1,6)),1700,1.2)*np.sin(np.pi*x/d)**.5
def bray():
    a=[]; 
    for f,d in((520,.28),(230,.34),(500,.26),(210,.36)): x=tt(d); a.append(fades(reson(np.sign(np.sin(TAU*np.cumsum(f*(1-.15*x/d)*(1+.03*np.sin(TAU*24*x)))/SR)),1100,1.1)+.2*bp(q.standard_normal(len(x)),600,3000),.02,.05))
    return np.concatenate(a)
def chew(): x=tt(.07); return bp(q.standard_normal(len(x)),900,4500)*np.exp(-x*50)
def splash(d=.9): x=tt(d); return (lp(q.standard_normal(len(x)),3500)*np.exp(-x*5)+.5*hp(q.standard_normal(len(x)),2500)*np.exp(-x*7))*np.minimum(1,x/.03)
# ===== EFFECTS: rewrite from here for each video =====
def roar(d=1.2,f=62):
    x=tt(d); ff=f*(1+.5*np.sin(np.pi*x/d))*(1+.06*np.sin(TAU*23*x)); y=sum(np.sin(TAU*h*np.cumsum(ff)/SR)/h**.7 for h in range(1,16))+1.6*lp(q.standard_normal(len(x)),900); return np.tanh(reson(y,420,1.1)*.8)*np.sin(np.pi*x/d)**.5
def ice(): x=tt(.7); return sum(np.sin(TAU*q.uniform(2200,7000)*x)*np.exp(-x*q.uniform(8,24)) for _ in range(9))+hp(q.standard_normal(len(x)),4000)*np.exp(-x*30)
def rumble(d): x=tt(d); return lp(q.standard_normal(len(x)),140)*np.sin(np.pi*x/d)**.4
def whale(d=1.3,f=240): x=tt(d); ff=f*(1+.45*np.sin(np.pi*x/d*1.3))*(1+.02*np.sin(TAU*6*x)); return sum(np.sin(TAU*h*np.cumsum(ff)/SR)/h**1.5 for h in range(1,6))*np.sin(np.pi*x/d)**.7
def lift(d=1.,a=140,b=900): return whis(d,a,b)+.5*fades(bp(q.standard_normal(ns(d)),300,2600)*tt(d)/d,.05,.05)
def snore(d=.7): x=tt(d); return bp(q.standard_normal(len(x)),150,900)*np.sin(np.pi*x/d)*(.5+.5*np.sign(np.sin(TAU*31*x)))
fx(boom(.8),.02,-6); fx(lift(1.2),.1,-13,-.4); fx(lift(1.0,180,1100),.7,-15,.4); fx(mono(X.breeze(2.4,q)),.1,-12); fx(eek(620,.7),.3,-19,.5)
fx(lift(1.1,120,1500),FE,-8); fx(wh(.6),FE,-8); fx(thud(60),FE,-3); fx(eek(820,.6),FE+.15,-14,-.2)
fx(crunch(),EY-.22,-7); fx(roar(1.0,40),EY,-9); fx(boom(.7),EY,-6); fx(drone(1.2,92),LK,-15); fx(lift(1.,200,900),LK+.5,-12)
fx(thud(48),A('nova'),-3); fx(whale(.9,300),A('nova')+.9,-13); fx(poof(),wt('nova','mountain'),-10); fx(wh(.3),wt('nova','and'),-10); fx(pop(700),wt('nova','hide'),-13)
fx(boing(.4,150),A('shadow')+.05,-14); fx(whale(.7,340),A('shadow')+.35,-14); fx(ice(),TE_,-6); fx(boom(.8),TE_,-7); fx(wind(1.4),TE_,-14)
for i in range(4): fx(thud(95),A('tip')+.04+i*.383,-10,(-.3,.3)[i%2]); fx(crunch(),A('tip')+.06+i*.383,-17)
for i in range(3): fx(snore(),A('under')+.1+i*.75,-14,(-.6,.6,0)[i])
fx(wh(.8),A('under')+1.1,-13); fx(whale(.7,260),A('under')+1.9,-15)
fx(poof(),A('worked')+.1,-11); fx(ding(88),A('worked'),-12)
fx(drone(1.4,110),UN,-15); fx(ice(),TO,-8); fx(sizz(1.),TO,-15)
for i in range(8): fx(ding(86+i),TO+.1+i*.1,-18,(-.6,.6)[i%2])
fx(crunch(),A('rise'),-4); fx(rumble(2.2),A('rise')-.05,-2); fx(ice(),A('rise')+.2,-6); fx(boom(1.),CF,-2); fx(lift(1.5,90,800),CF,-6); fx(metal(),CF+.05,-10)
fx(roar(.9,80),A('bite')-.05,-7); fx(thud(120),BI,-1); fx(crunch(),BI,-1); fx(boom(.9),BI,-4)
fx(rumble(1.8),BI+.2,-4); fx(eek(260,.6),HO,-11); fx(crunch(),HO+.3,-9,.3); fx(crunch(),HO+.55,-10,-.3); fx(roar(.8,95),HO+.1,-12)
fx(boom(1.),A('saved')-.03,-3); fx(ice(),A('saved'),-9)
for i in range(6): fx(eek(q.uniform(420,760),.35),A('saved')+.35+i*.13,-19,q.uniform(-.7,.7))
fx(lift(1.1,200,700),BU+.2,-12); fx(drone(1.6,104),MO-.2,-13); fx(whale(1.,420),MO+.2,-13)
fx(rumble(1.8),A('found')-.05,-3); fx(roar(1.2,36),YO,-6); fx(boom(1.),YO,-4)
fx(wh(1.3),A('claw'),-6); fx(drone(1.6,58),A('claw'),-8); fx(metal(),CA+.2,-10); fx(boom(.8),CA,-5)
for i in range(4): fx(X.clink(q,q.uniform(2600,4200),.25),A('took')+.05+i*.12,-15,(-.5,.5)[i%2])
fx(wh(.5),wt('took','baby')-.15,-8); fx(whale(.5,380),wt('took','baby')+.3,-14)
fx(wh(.35),TK-.1,-3); fx(metal(),TK+.05,-7); fx(lift(.8,200,1600),NO+.2,-7); fx(boom(1.1),END,-1); fx(roar(1.1,74),END+.12,-3); fx(whale(1.,330),END+.3,-9)
# ===== end of EFFECTS =====
# mixage : musique sous la voix
env=np.zeros(N)
for s in json.load(open('../voice.json')): env[ns(max(0,s["t0"]-.06)):ns(s["t1"]+.05)]=1
env=signal.fftconvolve(env,np.hanning(ns(.22))/np.hanning(ns(.22)).sum(),'same').clip(0,1)
nm=lambda x,l:(lambda z:z[0] if isinstance(z,tuple) else z)(norm_to(x,l,"integrated"))
M=nm(M,-24.5)*dbg(1)**(4.5-6.0*env); S=S*dbg(1)**(-7.*env)
w=np.zeros(N); pass; w=signal.fftconvolve(w,np.hanning(ns(.12))/np.hanning(ns(.12)).sum(),"same").clip(0,1); S=S*dbg(1)**(-7*w); V=V*dbg(1)**(2.5*w)
rb=lambda x,a,b:20*np.log10(np.sqrt((bp(x,300,3500)[...,ns(a):ns(b)]**2).mean())+1e-9)
for a,b in list(VO.values()): print(a,"voice-minus-rest dB",round(rb(V,a,b)-rb(M+S,a,b),1))
print("voix",integrated(V),"mus",integrated(M),"sfx",integrated(S))
Y=V+M+S; Y=Y*dbg(-14-integrated(Y))
# limiteur (crêtes mesurées en x4)
Y=lp(Y,16500,4); up=np.abs(signal.resample_poly(Y,4,1,axis=-1)).max(0)[:4*N].reshape(-1,4).max(1); pk=up; from scipy.ndimage import maximum_filter1d,uniform_filter1d
g=np.minimum(1,.84/np.maximum(maximum_filter1d(pk,ns(.008)),1e-6)); g=uniform_filter1d(maximum_filter1d(-g,ns(.03))*-1,ns(.006)) ; Y=Y*g
Y[:,-ns(.12):]*=np.linspace(1,0,ns(.12)); print("final",integrated(Y),true_peak(Y)); sf.write('mix.wav',Y.T,SR,subtype='PCM_24')
