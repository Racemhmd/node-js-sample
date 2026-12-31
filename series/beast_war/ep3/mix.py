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
# Ep. 3: D with a flat second and a raised third (desert mode), 116 bpm. Frame drum and hand claps, plucked riff, flute; every mountain lands on a low hit
A=lambda i:VO[i][0]
MN=wt('hook','mountains')+.05; RE=wt('hook','reach'); MI=wt('rune','missed')-.05; NV=wt('rune','never'); AI=wt('climb','he',1); HE=wt('climb','heart'); VC=wt('voice','voice'); CR=wt('crack','cracked'); SL=wt('crack','slipped'); HR=wt('hero','and'); FZ=wt('froze','froze'); PU=wt('throw','picked'); TW=wt('throw','threw'); AL=wt('wait','already'); KG=wt('crown','king'); WE=wt('crown','wearing'); CW=wt('crown','crown'); END=VO['crown'][1]+.08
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
def flute(t,n,d=.3,v=.6,p=.1): place(M,pan(I.fife(m2(n),d,v,r),p),t,.3)
def dum(t,v=1.): x=tt(.4); place(M,(np.sin(TAU*np.cumsum(62+50*np.exp(-x*30))/SR)*np.exp(-x*9)+.25*lp(r.standard_normal(len(x)),1200)*np.exp(-x*40))*v,t,.75)
def tek(t,v=.6,p=.3): x=tt(.12); place(M,pan(bp(r.standard_normal(len(x)),1500,5200)*np.exp(-x*55)*v,p),t,.5)
RF=[50,62,57,62,51,63,62,57,54,66,62,57,51,63,62,60]
E8=60/116/2
def desert(t0,t1,v=1.,mel=None,riff=RF,dr=1):
    t=t0;k=0
    while t<t1-.05:
        piz(t,riff[k%len(riff)],.85*v,(-.25,.25)[k%2])
        if k%8 in (0,): place(M,I.brass(m2(38 if k%16<8 else 39),E8*3,.7*v,r,"tuba"),t,.34)
        if dr:
            if k%8 in (0,3,4): dum(t,v*(1. if k%8!=3 else .6))
            if k%8 in (2,6): tek(t,.75*v); place(M,clap(),t,.2*v)
            if k%2: tek(t+E8/2,.22*v,-.4)
        if mel and mel[k%len(mel)]: flute(t,mel[k%len(mel)],E8*1.7,.75*v)
        t+=E8;k+=1
ME=[74,0,75,78,0,75,74,0,72,0,74,75,74,0,0,0]
# 1 the stack
pads(0,2.8,(38,45,50,57),.5,.05); hit(.03,(38,50,57),.5,.8); dum(.03); desert(.06,MN-.1,.9)
hit(MN,(26,38,50,54,57),.9,1.); drum(MN,1.,38); dum(MN); rise(RE,RE+.7,62,80,.75)
for i,n in enumerate((74,75,78,81)): bell(RE+.1+i*.13,n,.6)
# 2 the loss
pads(A('why'),2.6,(38,46,53,58),.5,.15); hit(A('why')-.03,(34,46,53,58),.7,.7)
for i,n in enumerate((82,81,78,77)): flute(A('why')+.25+i*.36,n,.36,.7)
for i,n in enumerate((74,78,81,86,81,78)): place(M,I.musicbox(m2(n),.7,r),wt('why','its')+i*.19,.5)
pads(wt('why','its'),1.2,(43,50,59,62),.4,.1)
hit(A('baby')-.04,(38,39,50),.35,.85); drum(A('baby')-.04,.9,38)
for i,n in enumerate((70,69,67,66,62)): piz(wt('baby','just')+i*.21,n,.7)
# 3 the king and the archer
hit(A('king')-.04,(31,43,50,55,58),1.0,.9); drum(A('king')-.04,.9,31); pads(A('king'),1.9,(31,43,50,58),.5,.1)
for i in range(6): drum(A('king')+.35+i*.24,.4+.07*i,31)
roll(A('rune')-.05,NV-.03); hit(NV,(38,50,57,62),.3,.9)
for i in range(3): bell(MI+.17+i*.13,93-i*3,.8,(.5,0,-.5)[i])
# 4 the climb
desert(A('climb')-.05,AI-.08,1.05,[86,0,87,90,0,87,86,81]); hit(AI,(38,50,51,57),.5,.7); pads(AI,1.5,(38,39,50,57),.55,.2)
t=AI+.2;k=0
while t<HE+.2: dum(t,.5+.05*k); dum(t+.13,.3); t+=.34;k+=1
# 5 the voice
cut(A('voice')-.15,A('voice')-.03); pads(A('voice'),5.6,(38,45,52,57,61),.42,.5)
for i,n in enumerate((81,85,88,85,81,76,81,85,88,93)): place(M,I.musicbox(m2(n),.65,r),VC+i*.3,.5)
low(A('please'),33,1.2,.5)
# 6 the secret
pads(A('secret')-.05,1.3,(43,50,55,59),.4,.1)
for i,n in enumerate((79,83,86,83,79,83)): place(M,I.musicbox(m2(n),.7,r),A('secret')+i*.2,.5)
pads(wt('secret','he'),1.6,(37,43,49,55),.6,.3); low(wt('secret','he'),31,1.2,.9)
for i in range(4): dum(wt('secret','he')+.1+i*.34,.6)
# 7 the fall
desert(A('crack')-.05,CR-.05,1.1,None,[50,51,50,51]); hit(CR,(26,38,44,50,51),.8,1.); drum(CR,1.,38)
hit(SL,(33,45,51,57,63),.7,.95); drum(SL,1.,33)
for i in range(7): piz(SL+.05+i*.07,80-i*4,.8,(-.4,.4)[i%2])
cut(A('hero')-.12,A('hero')-.03); pads(A('hero'),.9,(38,45,51),.4,.1); low(A('hero')+.05,38,.5,.6)
for i,(q_,n) in enumerate(((0,62),(.16,62),(.32,66),(.5,69),(.74,74))): place(M,I.brass(m2(n),.2,.7,r,"horn"),HR+q_,.28)
# 8 the ice
roll(A('froze')-.05,FZ-.04); hit(FZ,(26,38,50,57,62,66),1.2,1.); drum(FZ,1.,38); rise(FZ+.02,FZ+.7,74,98,.85)
for i in range(10): bell(FZ+.05+i*.09,86+(0,1,4,5,7)[i%5]+12*(i//5),.55,(-.6,.6)[i%2])
desert(FZ+.62,PU-.06,.95,[78,0,81,0]); hit(PU,(43,55,62),.25,.7)
for i,n in enumerate((67,69,71,74)): piz(PU+i*.12,n,.8)
hit(TW,(26,38,50,54,57,62),1.0,1.); drum(TW,1.,38); rise(TW,TW+1.05,62,95,.95); pads(TW,1.4,(38,50,57,66),.5,.05)
# 9 the moon
cut(A('wait')-.14,A('wait')-.03); pads(A('wait'),2.1,(38,50,51,57),.5,.4); drum(A('wait')+.08,.8,38)
for i,n in enumerate((86,87,93)): bell(A('wait')+.35+i*.45,n,.6,(-.5,.5,0)[i])
for i in range(3): dum(AL+.1+i*.4,.5+.15*i)
hit(A('crown')-.04,(31,43,50,55,58),.8,.95); drum(A('crown')-.04,1.,31); pads(A('crown'),1.,(31,43,50,58),.5,.1)
hit(WE,(38,50,54,57,63),.6,.95); roll(WE+.1,CW-.05); hit(CW,(26,38,51,54,57,63),.8,1.); drum(CW,1.,38)
hit(END,(26,38,50,51,57,63,69),1.1,1.); drum(END,1.,33); rise(END+.1,END+1.2,62,92,.9)
for i in range(8): dum(END+.12+i*.14,.5+.07*i)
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
fx(roar(1.0,58),.03,-6); fx(rumble(1.1),.02,-5); fx(wh(.6),MN-.45,-6); fx(slam(),MN,0); fx(crunch(),MN,-3)
for i in range(5): fx(knock(120+i*30),MN+.12+i*.09,-13,(-.5,.5)[i%2])
fx(eek(700,.4),.45,-20,-.5); fx(eek(820,.4),.9,-21,.4); fx(whale(.9,300),RE+.1,-11)
fx(wh(.7),A('why')-.05,-6); fx(lift(1.2),A('why')+.2,-9); fx(metal(),wt('why','stolen'),-13); fx(whale(.8,360),wt('why','nova'),-14)
fx(poof(),wt('why','its')-.03,-12); fx(ding(90),wt('why','friend'),-15); fx(whale(.5,420),wt('why','friend')+.2,-15)
fx(roar(.8,60),A('baby')-.05,-5); fx(boing(.4,150),wt('baby','just'),-13); fx(whale(.8,430),wt('baby','baby')+.1,-13)
fx(thud(55),A('king')-.04,-3); fx(ice(),A('king'),-10); fx(wind(1.6),A('king'),-15); fx(wh(.25),wt('king','sent'),-9); fx(thud(80),wt('king','one'),-9)
fx(X.creak(.42,q),A('rune')-.05,-12); fx(bowsnap(),NV,-3); fx(wh(.35),NV,-5)
for i in range(3): fx(crunch(),MI+.17+i*.13,-4,(.6,0,-.6)[i]); fx(splat(1.2),MI+.17+i*.13,-10,(.6,0,-.6)[i])
fx(metal(),MI+.6,-14,-.7)
for i in range(4): fx(wh(.28),A('climb')-.02+i*.3,-9,(-.4,.4)[i%2]); fx(ice(),A('climb')+.16+i*.3,-12,(.4,-.4)[i%2])
fx(X.creak(.6,q),AI+.1,-13); fx(thud(60),HE,-5); fx(thud(52),HE+.17,-7); fx(thud(60),HE+.5,-6)
fx(drone(1.7,130),VC,-15); fx(wh(.6),VC-.25,-10); fx(ding(93),VC,-14); fx(thud(60),wt('voice','inside'),-8); fx(thud(56),wt('voice','head'),-8)
fx(whale(1.1,330),A('please')-.02,-16); fx(X.breeze(1.4,q).mean(0) if X.breeze(1.4,q).ndim>1 else X.breeze(1.4,q),A('please'),-15); fx(ding(86),A('please')+.9,-15)
fx(eek(900,.25),wt('secret','hear'),-17,.2); fx(eek(1050,.25),wt('secret','monsters')+.2,-17,-.2)
fx(wh(.9),wt('secret','he')-.05,-7); fx(rumble(1.4),wt('secret','he'),-6)
for i in range(3): fx(X.boot(q).mean(0) if X.boot(q).ndim>1 else X.boot(q),wt('secret','had')+i*.4,-9,.5)
fx(rumble(2.),A('crack')-.05,-3); fx(X.wood_crack(q) if X.wood_crack(q).ndim==1 else X.wood_crack(q).mean(0),CR,-3); fx(slam(),CR,-3); fx(crunch(),CR+.12,-5)
for i in range(6): fx(knock(100+i*24),CR+.1+i*.13,-11,(-.6,.6)[i%2])
fx(roar(.7,90),SL-.02,-8); fx(wh(.5),SL,-4); fx(crunch(),SL+.12,-4)
fx(wind(1.0),A('hero')-.05,-9); fx(poof(),HR-.03,-10); fx(X.applause(1.0,q).mean(0) if X.applause(.2,q).ndim>1 else X.applause(1.0,q),HR,-13)
fx(lift(.5,200,900),A('froze')-.05,-9); fx(slam(),FZ,0); fx(ice(),FZ,-3); fx(metal(),FZ,-8); fx(sizz(1.),FZ,-13)
for i in range(4): fx(ice(),FZ+.12+i*.13,-7,(-.4,.4)[i%2])
fx(poof(),A('throw'),-10); fx(boing(.4,200),PU,-13); fx(eek(640,.4),PU+.12,-17,.4)
fx(roar(.6,80),TW-.12,-8); fx(wh(.5),TW-.12,-2); fx(slam(),TW,-3); fx(whis(1.2,500,2400),TW+.1,-15); fx(eek(760,.9),TW+.15,-17,.2)
fx(thud(70),A('wait')+.08,-1); fx(poof(),A('wait')+.1,-8); fx(wind(1.8),A('wait')+.1,-17); fx(drone(1.4,55),AL,-13)
fx(boom(.8),A('crown')-.04,-4); fx(ice(),KG,-11)
fx(flame(1.6),WE,-6); fx(wh(.5),WE-.05,-5); fx(boom(1.),CW,-3)
fx(slam(),END,0); fx(flame(1.25),END+.05,-5,-.6); fx(ice(),END+.12,-5,.6); fx(lift(1.2,140,1500),END+.1,-7); fx(metal(),END+.5,-10,.5)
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
