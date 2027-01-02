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
# Ep. 5: a hauling song in D (stomps, claps, low brass drone, fife), then a wide night with glass bells and a slow horn
A=lambda i:VO[i][0]
ND=wt('hook','net'); MD=wt('hook','made'); BU=wt('fail','burned'); IC_=wt('fail','the',1); SN=wt('fail','snapped')+.05; AV=wt('alive','alive'); MO=wt('alive','a'); HI=wt('crash','crash')+.03; SH=wt('crash','shatter')+.02; JU=wt('jump','jumped')-.03; CA=wt('caught','caught'); FR=wt('knot','fire'); IE=wt('knot','ice'); SO=wt('knot','so'); TG=wt('knot','together')+.12; TK=wt('pull','took'); HN=wt('pull','hands')+.06; AN=wt('pull','and'); PU=wt('pull','pulled')+.05; SP=wt('inch','stopped')+.1; FI_=wt('inch','finger'); OH=wt('eye','only')+.4; DN=wt('rest','down')+.12; HG=wt('hug','hugged'); BL=wt('stars','blinked')+.06; TY=wt('stars','they'); TO=wt('stars','too'); END=VO['stars'][1]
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

def stomp(t,v=1.): dum(t,v); place(M,lp(r.standard_normal(ns(.12)),700)*np.exp(-tt(.12)*30)*v,t,.5)
def clp(t,v=.6,p=.2): place(M,pan(clap()*v,p),t,.4)
Q=.268
DC=[(38,(57,62,66)),(36,(55,60,64)),(43,(55,59,62)),(38,(57,62,69))]
DM=[74,74,76,78,76,74,0,69, 72,72,74,76,74,72,0,67, 71,0,74,71,69,67,69,71, 69,74,0,74,78,76,74,0]
def haul(t0,t1,v=1.,mel=1,ch=DC,q=Q):
    t=t0;k=0
    while t<t1-.05:
        rt,c3=ch[(k//8)%len(ch)]; j=k%8
        if j in(0,4): stomp(t,.95*v); place(M,I.brass(m2(rt),q*1.6,.7*v,r,"tuba"),t,.3)
        if j in(2,6): clp(t,.8*v); piz(t,c3[1],.5*v,.3)
        if j%2: piz(t,c3[(k//2)%3],.5*v,-.3); tek(t,.25*v)
        if j==0: pads(t,q*8,(rt+12,)+c3,.35*v,.05)
        if mel and DM[k%32]: flute(t,DM[k%32]+(12 if mel>1 else 0),q*.85,.62*v); piz(t,DM[k%32],.55*v,.15)
        t+=q;k+=1
# 1 falling moon, net goes up
hit(.02,(26,38,50,57,62),.5,1.); drum(.02,1.,38); haul(.05,A('fail')-.1,.95,1); rise(MD-.3,ND+.1,57,74,.6); hit(ND+.02,(38,50,57,62,66),.35,.7)
# 2 two nets fail
pads(A('fail'),1.1,(38,50,57,60),.5,.05); roll(A('fail')+.05,BU); hit(BU,(37,49,55,58,64),.5,.9); drum(BU,.9,38)
for i,n in enumerate((76,73,70,67,64)): piz(BU+.1+i*.09,n,.7)
pads(IC_,1.,(36,48,55,62),.45,.05)
for i in range(6): bell(IC_+.02+i*.07,74+(0,5,9,12,16,19)[i],.5,(-.4,.4)[i%2])
cut(SN-.06,SN-.005); hit(SN,(25,37,49,56,61),.5,1.); drum(SN,1.,37)
# 3 alive, running home
pads(A('alive')-.05,1.4,(38,50,57,62,65),.5,.2)
for i in range(3): dum(A('alive')+.1+i*.45,.9); dum(A('alive')+.26+i*.45,.5)
hit(AV,(38,50,57,62,66),.5,.5); haul(MO-.04,A('stop')-.12,.9,2,[DC[3],DC[2]],.2)
# 4 i cannot stop
cut(A('stop')-.1,A('stop')-.02); pads(A('stop'),2.2,(34,46,53,58,62),.55,.15)
for i,(q_,n) in enumerate(((0,70),(.5,69),(1.,65),(1.5,62))): place(M,I.brass(m2(n),.45,.6,r,"horn"),A('stop')+q_,.2)
# 5 the crash that must not happen
roll(A('crash'),HI-.02); hit(HI,(25,37,49,55,58),.5,1.); drum(HI,1.,37); cut(SH-.07,SH-.01); hit(SH,(25,37,49,52,58),.6,.9)
for i,n in enumerate((97,94,91,88,85,82,79,76)): bell(SH+.05+i*.05,n,.6,(-.6,.6)[i%2])
# 6 jump, caught
pads(A('jump')-.05,1.3,(38,45,57,62),.45,.1); piz(A('jump'),62,.8); piz(A('jump')+.4,66,.8); piz(A('jump')+.8,69,.8); roll(JU-.35,JU)
hit(JU,(38,50,57,62,66),.35,.9)
for i in range(18): piz(JU+.08+i*.045,88-i,.65,(-.4,.4)[i%2])
cut(CA-.05,CA-.005); hit(CA,(31,43,55,59,62,67),.5,.85); stomp(CA,1.)
for i,n in enumerate((67,71,74,79,83)): mb(CA+.1+i*.1,n,.75,(-.3,.3)[i%2])
# 7 the knot
pads(A('knot')-.05,2.,(38,45,57,62),.4,.2); 
for i in range(4): stomp(A('knot')+i*.46,.5)
hit(FR,(50,57,62,65),.25,.6); 
for i in range(4): bell(IE+i*.06,81+i*5,.55)
rise(SO,TG-.03,57,81,.8); roll(SO+.15,TG-.03); cut(TG-.04,TG-.005); hit(TG,(26,38,50,57,62,66,69),.8,1.); drum(TG,1.,38)
for i,n in enumerate((74,78,81,86,90,93)): bell(TG+.05+i*.06,n,.6,(-.5,.5)[i%2])
# 8 the haul
haul(A('pull')-.04,PU-.05,1.1,1,[DC[0],DC[2]],.232); hit(HN,(38,50,57,62,66),.35,.9); roll(AN,PU-.02)
hit(PU,(26,38,50,55,57,62),.9,1.); drum(PU,1.,38)
for i in range(5): stomp(PU+.2+i*.13,.8); low(PU+.2+i*.13,38-i%2,.1,.8)
rise(PU+.1,SP-.06,50,76,.9); cut(SP-.05,SP-.005); hit(SP,(26,38,50,57,62,66),.35,1.); drum(SP,1.,38); cut(SP+.42,FI_-.3)
for i,n in enumerate((86,85,86)): mb(FI_-.2+i*.16,n,.7,.2)
bell(FI_+.25,93,.5); pads(FI_,1.1,(50,57,62,69),.3,.3)
# 9 only her eye
cut(A('eye')-.14,A('eye')-.04); pads(A('eye'),1.9,(34,46,53,57,62),.6,.3); low(A('eye'),34,1.3,.7); hit(OH,(34,46,53,57,62,65),.7,.8)
for i,n in enumerate((74,77,81,86,89)): bell(OH+i*.08,n,.6,(-.5,.5)[i%2])
pads(A('rest')-.05,2.,(36,48,55,60,64),.6,.2); roll(A('rest')+.2,DN-.03); hit(DN,(24,36,48,55,60,64,67),1.,1.); drum(DN,1.,36)
# 10 the hug : slow horn song
pads(A('hug')-.1,1.9,(38,50,57,62,66,69),.65,.2)
for i,(q_,n) in enumerate(((0,66),(.3,69),(.6,74),(.95,73))): place(M,I.brass(m2(n),.4,.7,r,"horn"),A('hug')+q_,.24)
for i,n in enumerate((78,81,86,81,78,85,81,78)): mb(A('hug')+i*.17,n,.65,(-.35,.35)[i%2])
# 11 the stars are eyes
cut(A('stars')-.12,A('stars')-.03); pads(A('stars'),1.3,(50,57,62,64),.35,.2)
for i,n in enumerate((86,90,93,88)): mb(A('stars')+i*.2,n,.6,(-.4,.4)[i%2])
cut(BL-.03,BL); tek(BL,.9); tek(BL+.11,.6,-.3); low(BL+.13,38,.3,.6)
pads(TY,3.,(37,49,55,58,64),.65,.2); low(TY,37,1.8,.7)
t=TY;k=0
while t<D-.2: dum(t,.5+.07*k); dum(t+.13,.35+.05*k); piz(t,(61,64,67,70,73,76,79,82)[k%8],.6,(-.5,.5)[k%2]); t+=max(.15,.3-.016*k); k+=1
hit(TO,(25,37,49,55,58,64),.9,.9); roll(END,D-.15); rise(END-.1,D-.12,61,92,.9); hit(D-.34,(25,37,49,55,58,64,70),.3,1.)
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
def glass(): x=tt(1.3); return sum(np.sin(TAU*q.uniform(1800,8200)*x+q.uniform(0,6))*np.exp(-np.maximum(0,x-o)*q.uniform(7,20))*(x>o) for o in np.sort(q.uniform(0,.5,26)))+hp(q.standard_normal(len(x)),3000)*np.exp(-x*24)*2
fx(flame(2.6),0,-5); fx(rumble(2.7),0,-3); fx(wind(2.6),0,-10); fx(wh(.6),MD-.35,-5); fx(X.creak(.5,q),ND-.1,-11); fx(flame(.5),ND,-9,-.4); fx(ice(),ND,-11,.4)
for i in range(4): fx(eek(520+70*i,.3),.5+i*.5,-19,(-.6,.6)[i%2])
fx(wh(.5),A('fail')-.1,-4); fx(flame(1.5),BU-.1,-1); fx(sizz(.9),BU,-9); fx(whis(.8,900,260),BU+.05,-14)
fx(X.creak(.45,q),IC_+.15,-6); fx(ice(),IC_,-8); fx(clang(),SN,-5); fx(glass(),SN,-1); fx(boom(.8),SN,-3); fx(bowsnap(),SN,-4)
for i in range(3): fx(thud(90+i*12),SN+.3+i*.07,-9,(-.6,.6)[i%2])
fx(whale(1.2,210),AV-.35,-10); fx(wind(1.4),A('alive'),-12)
for i in range(7): fx(thud(64),MO+i*.19,-5,(-.2,.2)[i%2])
fx(whale(.7,560),MO+.35,-14); fx(wh(.5),MO-.15,-7)
fx(wind(2.2),A('stop')-.1,-7); fx(drone(2.,74),A('stop')-.05,-15); fx(whale(1.5,170),A('stop')+.1,-15)
fx(whis(.3,1500,300),HI-.35,-9); fx(boom(1.),HI,0); fx(X.creak(.4,q),HI+.2,-8); fx(crunch(),HI+.3,-8); fx(glass(),SH,0); fx(ice(),SH+.1,-6)
for i in range(7): fx(X.clink(q,2200+380*i,.25),SH+.2+i*.07,-12,(-.7,.7)[i%2])
fx(wind(1.2),A('jump'),-8); fx(wh(.8),JU-.1,0); fx(whis(.8,1700,500),JU+.05,-12); fx(wind(1.),JU,-5); fx(flut(.9),JU+.05,-8)
fx(thud(70),CA,0); fx(boing(.4,150),CA+.05,-11); fx(whale(.5,640),CA+.25,-13); fx(ding(91),CA+.3,-14)
fx(flame(.9),FR-.2,-7,-.5); fx(ice(),IE-.1,-8,.5); fx(wh(.4),SO-.1,-8); fx(X.creak(.35,q),SO+.2,-8); fx(X.creak(.3,q),TG-.3,-7); fx(slam(),TG,-2); fx(ding(93),TG+.03,-8); fx(metal(),TG,-12)
for i in range(6): fx(eek(380+55*i,.35),A('pull')+.05+i*.13,-15,(-.7,.7)[i%2])
for i in range(8): fx(thud(80),A('pull')+i*.1,-11,(-.6,.6)[i%2])
fx(slam(),HN,-3); fx(flame(.5),HN,-7,-.4); fx(ice(),HN,-8,.4); fx(clap(),HN,-4)
fx(wh(.4),PU-.35,-3); fx(boom(1.),PU,0); fx(X.creak(.8,q),PU+.1,-2); fx(X.creak(.7,q),PU+.45,-4); fx(bowsnap(),PU,-4); fx(roar(.9,90),PU+.1,-9); fx(rumble(1.5),PU,-1)
fx(X.creak(.35,q),SP-.3,-6); fx(boom(.7),SP,-1); fx(flame(.5),SP,-9); fx(thud(50),SP+.02,-2); fx(wind(.9),SP+.1,-11)
fx(ding(98),FI_+.05,-9); fx(pop(700),FI_-.05,-9); fx(X.breeze(1.1,q),FI_,-16)
fx(wh(1.),A('eye'),-6); fx(drone(1.7,55),A('eye'),-11); fx(boom(.8),OH,-4); fx(whale(1.2,150),OH+.05,-10)
fx(rumble(1.8),A('rest'),-2); fx(whale(1.,120),A('rest')+.05,-9); fx(boom(1.),DN,0); fx(slam(),DN+.1,-3); fx(wind(.9),DN+.05,-7)
fx(whale(.9,230),HG-.1,-12); fx(whale(.5,600),HG+.45,-14); fx(flut(.4),HG,-14); fx(ding(90),HG+.3,-15)
fx(mono(X.crickets(1.2,q)),A('stars'),-16); fx(crunch(),BL,-7); fx(pop(300),BL+.12,-8); fx(wh(.25),BL-.1,-10)
E0=[.02+((i*7)%21)*.042 for i in range(21)]
for i,e in enumerate(E0): fx(pop(240+30*(i%6)),TY-.05+e+.06,-11,(-.7,.7)[i%2])
fx(roar(1.1,70),TY+.1,-11); fx(boom(.9),TO+.03,-2); fx(drone(1.9,48),TO,-8); fx(whale(1.3,95),END-.05,-7); fx(lift(1.2,80,900),D-1.25,-6)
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
