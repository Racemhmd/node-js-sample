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
# Ep. 4: a lullaby in F in 6/8 (music box, soft plucks), a heart for a drum, an anvil for the nail, and a gallop when the moon runs
A=lambda i:VO[i][0]
H=[wt('hook','nailed')+.04,wt('hook','sky')+.05,wt('hook','hurt')+.05]
AL=wt('nova','and'); TH=wt('heart','through'); PL=wt('pull','pulled'); TA=wt('pull','it'); CA=wt('pull','castle'); PT=wt('king','put'); MO=wt('king','moon'); MG=wt('king','magic'); DR=wt('drink','drank'); EV=wt('drink','every'); ON=wt('rune','one',1); RU=wt('rune','rune'); NE=wt('rune','never'); TN=wt('aim','then'); NO=wt('aim','nova'); MI=wt('miss','miss'); NV=wt('missed','never'); M2=wt('missed','missed',1)-.12; IN_=wt('down','into'); CR=wt('down','nail')+.1; BR=CR+.3; WA=wt('free','it'); BA=wt('free','baby'); DN=wt('ran','down'); CT=wt('catch','caught'); END=VO['catch'][1]
def pads(t,d,ch,v=.5,a=.15): place(M,I.pad([m2(n) for n in ch],d,v,r,att=a),t,.6)
def low(t,n,d=.5,v=.9): place(M,I.brass(m2(n),d,v,r,"tuba"),t,.42)
def drum(t,v=1.,n=40): place(M,I.timpani(m2(n),v,r),t,.6); place(M,kick(),t,.5*v)
def hit(t,ch,d=.9,v=.95):
    for h in ch: place(M,I.brass(m2(h),d,v,r,"tuba" if h<43 else "stab"),t,.22)
def piz(t,n,v=.8,p=0.): place(M,pan(I.pluck(m2(n),v,r,.16,.6,.12),p),t,.75)
def bell(t,n,v=.6,p=0.): place(M,pan(I.vibes(m2(n),v,r,.8),p),t,.45)
def rise(t0,t1,n0,n1,v=.7):
    K=n1-n0
    for i in range(K):
        t=t0+(t1-t0)*(i/K)**.8; piz(t,n0+i,v*(.5+.5*i/K),(-.5,.5)[i%2]); piz(t,n0+i+7,v*.5)
def flute(t,n,d=.3,v=.6,p=.1): place(M,pan(I.fife(m2(n),d,v,r),p),t,.3)
def dum(t,v=1.): x=tt(.4); place(M,(np.sin(TAU*np.cumsum(62+50*np.exp(-x*30))/SR)*np.exp(-x*9)+.25*lp(r.standard_normal(len(x)),1200)*np.exp(-x*40))*v,t,.75)
def tek(t,v=.6,p=.3): x=tt(.12); place(M,pan(bp(r.standard_normal(len(x)),1500,5200)*np.exp(-x*55)*v,p),t,.5)

def mb(t,n,v=.7,p=0.): place(M,pan(I.musicbox(m2(n),v,r),p),t,.5)
def anv(t,v=1.): x=tt(.9); place(M,sum(np.sin(TAU*f*x)*np.exp(-x*d)*a for f,d,a in((523,6,.5),(1046,8,.6),(1480,10,.5),(2217,13,.4),(3520,17,.3)))*.45*v,t,.5)
def heart(t0,t1,v=1.):
    k=0
    while 1:
        t=.314+1.2566*k; k+=1
        if t>=t1: break
        if t>=t0: dum(t-.05,v); dum(t+.16,.6*v)
E6=.19
CH=[(41,(60,65,69)),(38,(57,62,65)),(46,(58,62,65)),(36,(55,60,64))]
LM=[81,0,79,77,0,72, 74,0,77,81,0,0, 82,0,81,79,0,77, 79,0,76,72,0,0]
def lull(t0,t1,v=1.,mel=1,bass=1,ch=CH):
    t=t0;k=0
    while t<t1-.05:
        rt,c3=ch[(k//6)%len(ch)]; j=k%6
        if bass and j==0: piz(t,rt,.9*v); place(M,I.brass(m2(rt),E6*2.5,.45*v,r,"tuba"),t,.26)
        else: piz(t,c3[(0,0,1,2,1,2)[j]],.5*v,(-.35,.35)[k%2])
        if mel and LM[k%24]: mb(t,LM[k%24],.75*v,.15)
        t+=E6;k+=1
GC=[(41,(56,60,65)),(37,(56,61,65)),(39,(55,58,63)),(36,(55,58,64))]
def gallop(t0,t1,v=1.,ch=GC,e=.105,mel=None):
    t=t0;k=0
    while t<t1-.03:
        rt,c3=ch[(k//12)%len(ch)]; j=k%3
        if j==0: piz(t,rt,1.*v); dum(t,.8*v); place(M,I.brass(m2(rt),e*1.6,.6*v,r,"tuba"),t,.26)
        elif j==1: tek(t,.3*v,-.3); piz(t,c3[k//3%3],.5*v,-.3)
        else: tek(t,.55*v); piz(t,c3[(k//3+1)%3]+12,.55*v,.3)
        if mel and k%3==0 and mel[(k//3)%len(mel)]: place(M,I.brass(m2(mel[(k//3)%len(mel)]),e*2.6,.75*v,r,"horn"),t,.26)
        t+=e;k+=1
# 1 the nail
pads(0,2.7,(41,48,53,56,60),.55,.03); hit(.03,(41,53,56),.35,.6); roll(.1,H[0]-.02)
for i,h in enumerate(H): hit(h,(29,41,53,56+i,60+i),.55,1.); drum(h,1.,41); anv(h,1.)
for i,n in enumerate((80,77,73,72)): flute(H[2]+.18+i*.13,n,.16,.6)
# 2 inside
pads(A('nova'),2.8,(41,53,57,60),.45,.3); lull(A('nova')-.05,A('heart')-.1,.95); heart(A('nova'),A('heart'),.9)
# 3 the heart
cut(A('heart')-.12,A('heart')-.03); pads(A('heart'),1.5,(41,49,53,56),.5,.1); hit(TH,(29,41,49,53,56),.9,.9); anv(TH,.8); drum(TH,1.,41); heart(A('heart'),A('pull'),1.)
pads(A('help')-.05,1.6,(41,48,56,60),.4,.3)
for i,n in enumerate((84,80,77,80,84,89)): mb(A('help')+.25+i*.2,n,.6,(-.3,.3)[i%2])
# 4 the pull
roll(A('pull')-.05,PL+.2); hit(PL,(41,53,58),.3,.6); rise(TA,CA,53,77,.85); pads(TA,1.6,(41,53,60,65),.5,.2)
hit(CA,(29,41,53,57,60,65),.7,.9); anv(CA,.6); drum(CA,.9,41)
# 5 the king : slow, pompous
hit(A('king')-.04,(29,41,53,56,60),.6,.95); drum(A('king')-.04,1.,41)
for i,(q_,n) in enumerate(((.28,60),(.42,60),(.56,65),(.84,68))): place(M,I.brass(m2(n),.22,.7,r,"horn"),A('king')+q_,.28)
anv(PT,.7); pads(MO-.05,1.5,(37,49,56,61,65),.5,.2)
for i,n in enumerate((73,77,80,85,89,92)): mb(MO+i*.11,n,.7,(-.4,.4)[i%2])
hit(MG,(37,49,56,61,65),.6,.9)
for i in range(6): bell(MG+.05+i*.07,80+(0,5,9,12,17,21)[i],.5,(-.5,.5)[i%2])
t=A('drink')-.05;k=0
while t<A('rune')-.12:
    low(t,(41,36)[k%2],.16,.8); piz(t+.15,(65,68)[k%2],.7); piz(t+.15,(60,61)[k%2],.6); t+=.3;k+=1
hit(EV,(41,48,53,56,60),.5,.8)
# 6 the archer
gallop(A('rune')-.04,RU-.12,.72); cut(RU-.1,RU-.03); pads(RU,1.2,(41,53,55,60),.45,.1)
for i in range(5): dum(RU+.05+i*.26,.5+.06*i)
bell(NE,89,.7)
hit(A('aim')-.04,(29,41,53,56,61),.5,.9); roll(A('aim')+.1,TN-.1); cut(TN-.1,TN-.02)
pads(TN,1.9,(41,53,57,60),.45,.2); lull(TN,A('miss')-.1,.75,1,0); heart(TN,A('miss'),.9)
hit(MI,(41,53,57,60,65),.25,.95); hit(wt('miss','him'),(36,48,55,60,64),.3,.95); drum(MI,1.,41)
# 7 he misses
cut(A('missed')-.12,A('missed')-.03)
for i,n in enumerate((65,0,64,0,63,0,62)):
    if n: piz(A('missed')+i*.14,n,.75)
roll(NV+.1,M2+.1); hit(M2+.14,(29,41,48,53,59),.45,1.); drum(M2+.14,1.,41)
for i,n in enumerate((68,67,66,65)): piz(M2+.3+i*.08,n,.5)
rise(A('down')-.03,CR-.05,48,80,1.); gallop(A('down')-.03,CR-.05,.6)
hit(CR,(36,48,55,58,64),.28,1.); anv(CR,1.); cut(CR+.24,BR-.01)
hit(BR,(29,41,53,57,60,65,69),1.1,1.); drum(BR,1.,41); pads(BR,1.2,(41,53,57,65,69),.6,.03)
# 8 free, and home
for i,n in enumerate((77,81,84,89,93,96)): bell(BR+.06+i*.08,n,.6,(-.5,.5)[i%2])
lull(A('free')-.05,A('ran')-.1,.95); pads(A('free'),2.2,(41,53,60,65,69),.5,.05); hit(A('free')-.04,(41,53,57,60,65),.4,.6)
for i,(q_,n) in enumerate(((0,72),(.19,77),(.57,81),(.95,82),(1.33,81))): place(M,I.brass(m2(n),.35,.7,r,"horn"),A('free')+q_,.17)
GM=[65,0,68,72,0,73,72,0,68,67,0,64]
gallop(A('ran')-.04,A('catch')-.06,1.1,mel=GM); hit(DN,(29,41,53,56,60),.5,.95); drum(DN,1.,41)
cut(A('catch')-.12,A('catch')-.03); pads(A('catch'),3.2,(41,48,53,57,60),.5,.2)
for i,n in enumerate((81,79,77,72,74,77)): mb(A('catch')+i*.17,n,.8,(-.3,.3)[i%2])
t=CT;k=0
while t<D-.15: dum(t,.45+.08*k); dum(t+.12,.3+.05*k); t+=max(.14,.3-.018*k); k+=1
hit(CT-.04,(37,49,53,56,61),.8,.8); roll(END,D-.15); rise(END-.1,D-.12,60,91,.9); hit(D-.34,(29,41,53,55,60,64,70),.3,1.)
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
def slam(): return boom(1.)
def bowsnap(): x=tt(.5); return np.sin(TAU*np.cumsum(150+260*np.exp(-x*30))/SR)*np.exp(-x*9)*(1+.5*np.sin(TAU*34*x))+.7*bp(q.standard_normal(len(x)),1500,6000)*np.exp(-x*50)
def flame(d): x=tt(d); return lp(q.standard_normal(len(x)),1300)*(.55+.45*smooth_noise(len(x),q,14))*np.minimum(1,x/.06)*np.minimum(1,(d-x)/.2)
def clang(): x=tt(1.1); return sum(np.sin(TAU*f*x)*np.exp(-x*d)*a for f,d,a in((196,5,1),(587,7,.8),(931,9,.8),(1661,12,.6),(2793,16,.5),(4186,22,.3)))+hp(q.standard_normal(len(x)),1500)*np.exp(-x*45)*1.2
def slosh(): x=tt(.35); return sum(np.sin(TAU*np.cumsum(f*(1+.8*x/.35))/SR)*np.exp(-((x-c_)/.03)**2) for f,c_ in((300,.06),(360,.15),(330,.24)))
def gulp(f=180): x=tt(.16); return np.sin(TAU*np.cumsum(f*(1.6-3*x))/SR)*np.sin(np.pi*x/.16)
def beat(): x=tt(.5); return np.sin(TAU*np.cumsum(46+40*np.exp(-x*26))/SR)*np.exp(-x*9)
fx(wh(.35),H[0]-.3,-5)
for i,h in enumerate(H): fx(clang(),h,-1); fx(boom(.7),h,-4); fx(crunch(),h+.03,-7); fx(whale(.55,520-60*i),h+.08,-12); fx(splash(.5),h+.1,-16,(-.5,.5)[i%2])
for i in (1,2): fx(wh(.32),H[i]-.28,-7)
for i in range(3): fx(thud(95),wt('nova','trapped')+i*.28,-4,(-.4,.4)[i%2]); fx(knock(160),wt('nova','trapped')+i*.28,-10)
fx(wh(.5),AL-.2,-9); fx(whale(1.2,190),AL+.1,-12)
fx(wh(.7),A('heart')-.05,-6); fx(clang(),TH,-5); fx(whale(.7,430),TH+.1,-13)
for i in range(4): fx(pop(700+90*i),TH+.3+i*.17,-17,(-.5,.5)[i%2])
fx(drone(1.5,98),A('help')-.1,-17); fx(ding(89),A('help')+.5,-17)
fx(X.creak(.5,q),PL-.05,-9); fx(X.creak(.4,q),PL+.35,-11); fx(wh(1.),TA,-5); fx(lift(1.2,120,700),TA,-11); fx(thud(60),CA,-5); fx(ice(),CA,-12)
fx(thud(55),A('king')-.04,-3); fx(flame(1.2),A('king'),-10); fx(clang(),PT,-8)
fx(whis(.7,1500,420),wt('king','tears')-.1,-16); fx(splash(.6),MG,-7); fx(ding(93),MG,-11); fx(flame(.8),MG,-10); fx(ice(),MG+.05,-9)
for i in range(3): fx(gulp(190-12*i),DR+i*.17,-5)
fx(slosh(),DR-.25,-11); fx(flame(1.),EV,-8); fx(roar(.5,95),EV+.3,-12)
for i in range(4): fx(X.clink(q,2600+300*i,.2),EV+.35+i*.1,-14,(-.6,.6)[i%2])
fx(wind(2.),A('rune'),-14); fx(X.creak(.5,q),ON-.05,-11); fx(X.creak(.5,q),RU+.1,-11); fx(ding(98),NE,-13)
fx(flame(.9),A('aim'),-6,.4); fx(ice(),A('aim')+.15,-9,-.4); fx(X.creak(.4,q),wt('aim','king'),-11)
fx(wh(.6),NO-.3,-6); fx(eek(620,.35),NO+.1,-17); fx(eek(700,.35),NO+.6,-18)
fx(wh(.25),MI-.1,-7); fx(thud(80),MI,-6); fx(thud(80),wt('miss','him'),-6)
fx(boing(.3,220),NV,-16); fx(X.creak(.4,q),NV+.15,-10)
fx(bowsnap(),M2+.14,-1); fx(slam(),M2+.15,-1); fx(ice(),M2+.16,-6); fx(crunch(),M2+.2,-4); fx(boing(.35,160),M2+.34,-13,.5)
fx(wh(.7),A('down')-.05,-2); fx(whis(1.,2600,700),A('down'),-15); fx(rumble(1.1),A('down'),-5)
fx(clang(),CR,0); fx(ice(),CR,-5); fx(X.creak(.28,q),CR+.05,-7); fx(slam(),BR,0); fx(metal(),BR,-5); fx(crunch(),BR+.04,-3)
for i in range(6): fx(X.clink(q,1600+420*i,.3),BR+.1+i*.08,-11,(-.7,.7)[i%2])
fx(whale(1.1,330),A('free')-.02,-18); fx(wh(.6),A('free')-.05,-11); fx(eek(560,.7),A('free')+.1,-21,-.6)
fx(whale(.6,620),BA,-13); fx(ding(91),WA,-14); fx(pop(600),WA+.5,-16)
fx(wh(.9),A('ran')-.05,-5); fx(flame(1.5),A('ran')-.02,-6); fx(rumble(1.5),A('ran'),-3); fx(eek(800,.5),A('ran')+.3,-16,-.3); fx(boom(.8),DN,-4)
fx(roar(.9,120),A('catch')+.05,-12); fx(wind(3.),A('catch'),-10); fx(rumble(3.),A('catch'),-5)
for i in range(4): fx(eek(640+60*i,.3),CT+.3+i*.22,-16,(-.5,.5)[i%2])
fx(flame(1.6),END-.1,-7); fx(lift(1.3,90,1100),END,-6)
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
