import json,numpy as np,soundfile as sf
from scipy import signal
from dsp import *
import instruments as I, sfx_gen as X
D=912/30; N=ns(D); m2=I.m2f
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
B=60/112
# theme original : marimba curieux, re dorien ; basse ronde, claps
CH=[(38,(53,57,60,64)),(43,(55,59,62,65)),(45,(52,57,60,64)),(43,(50,55,59,62))]
TH=[[(0,74),(.5,77),(1,81),(1.75,79),(2.5,77),(3.25,74)],[(0,79),(.75,77),(1.5,74),(2.5,71)],[(0,72),(.5,76),(1,79),(1.75,81),(2.5,84)],[(0,83),(.75,79),(1.5,77),(2.25,74),(3,71)]]
def mar(n,v,d=.4): return I.pluck(m2(n),v,r,d,1.)
def gro(t0,t1,k=0,mel=1,dr=1,l=1.,bs=1):
    t=t0
    while t<t1-.05:
        rt,ch=CH[k%4]
        for q_ in np.arange(0,4,.25):
            x=t+q_*B
            if x>=t1-.02: break
            s=int(q_*4)
            if bs and s in (0,3,6,10,12): place(M,I.pluck(m2(rt+(12 if s in(6,) else 7 if s==10 else 0)),1.*l,r,.34,.45,.12),x,.95)
            if s in (2,6,10,14): [place(M,pan(mar(n+12,.38*l,.14),-.4+.28*j),x,.42) for j,n in enumerate(ch)]
            if dr:
                if s in (0,7,10): place(M,kick(),x,.6*l)
                if s in (4,12): place(M,clap(),x,.3*l)
                place(M,pan(hp(r.standard_normal(ns(.04)),7000)*np.exp(-tt(.04)*100),.35),x,.11 if s%2==0 else .06)
        if mel:
            for q_,n in TH[k%4]:
                if t+q_*B<t1-.03: place(M,pan(mar(n,.8*l),.2),t+q_*B,.55); place(M,pan(I.vibes(m2(n),.4*l,r,.5),-.2),t+q_*B,.32)
        t+=4*B;k+=1
def hit(t,ch=(38,50,57,62,65),v=.8,d=.3):
    for n in ch: place(M,I.brass(m2(n),d,v,r,"stab"),t,.2)
    place(M,kick(),t,.8)
tr=wt('hook','trick')
for i in range(5): place(M,mar(62+[0,3,7,3,10][i],.7),.05+i*.25,.5); place(M,I.pluck(m2(38),.8,r,.3,.5),.05+i*.25,.6 if i%2==0 else 0)
hit(tr,(38,50,56,62),.6,.35)
gro(1.92,wt('ten','two')-.1,0); s1,s2=wt('ten','two')+.1,wt('ten','stamps')+.1; cut(s1-.18,s1-.02); hit(s1,(38,50,57,62),.7,.18); hit(s2,(43,55,59,65),.8,.22)
gro(s2+.3,VO['right'][0]-.15,2,mel=0,l=.8); cut(VO['right'][0]-.13,VO['right'][0]-.05)
for i in range(3): place(M,I.pluck(m2(38+[0,1,0][i]),.8,r,.4,.5),VO['right'][0]+i*.34,.7)
nn=wt('nine','nine')
for i in range(9): place(M,mar(62+i*2,.8,.2),nn-.02+i*.094,.55)
gro(wt('nine','plain')-.1,wt('nine','nineteen')-.05,0,mel=0,l=.7,dr=0); hit(wt('nine','nineteen'),(38,50,53,57),.6,.35)
for i in range(10): place(M,I.pluck(m2(50+i),.7,r,.16,.7),18.9+i*.1,.5)
cut(wt('four','thirty')-.06,wt('four','thirty')-.01); hit(wt('four','thirty'),(38,50,57,62,66,69,74),1.,.7); place(M,I.timpani(m2(38),1.,r),wt('four','thirty'),.8)
gro(21.02,wt('why','already')-.05,2,mel=0,l=.75,dr=0); 
for i,n in enumerate((62,66,69,74)): place(M,I.vibes(m2(n+12),.8,r,.9),wt('why','already')+i*.07,.5)
gro(wt('why','already'),24.98,0,mel=0,l=.8); gro(24.98,wt('fin','finish')-.02,1,mel=1,l=1.); hit(wt('fin','finish'),(43,55,59,62,67,71),1.,.5)
gro(27.2,wt('end','look')-.1,0,mel=1,l=.85); cut(wt('end','look')-.09,wt('end','look')-.02)
for i in range(4): place(M,mar(62+[0,3,7,3][i],.7),wt('end','look')+i*.25,.5); place(M,I.pluck(m2(38),.8,r,.3,.5),wt('end','look')+i*.25,.6 if i%2==0 else 0)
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

fx(wh(.35),.36,-14,-.4); fx(wh(.3),.75,-14,.4); fx(pop(420),tr,-4,-.4); fx(pop(560),tr+.07,-4,.4)
fx(poof(),1.62,-6); fx(mono(X.bubbles(1.4,q,14)),1.7,-9); fx(lp(q.standard_normal(ns(1.6)),700)*np.sin(np.pi*tt(1.6)/1.6),2.1,-13); h=wt('give','three'); fx(ding(91),h,-8); fx(pop(400),h,-4)
for i in range(16): fx(wh(.16),h-.08+i*.045,-19,-.7+i*.09)
fx(wh(.4),4.95,-7)
for i in range(8): fx(pop(420+60*i),wt('eight','eight')+i*.075,-9)
fx(ding(96),wt('eight','free'),-7); fx(ding(100),wt('eight','free')+.1,-9); fx(wh(.4),7.75,-7)
for i in range(10): fx(pop(420+50*i),wt('ten','ten')+i*.05,-13)
fx(knock(120),s1,0); fx(thud(60),s1,2); fx(knock(140),s2,0); fx(thud(66),s2,2)
fx(wh(.4),11.0,-8); fx(wh(.7),11.25,-13)
for i in range(8): fx(pop(420+60*i),11.75+i*.1,-11)
fx(ding(88),wt('same','same'),-7); fx(pop(500),wt('same','eight'),-4,.4); fx(pop(620),wt('same','eight')+.12,-4,.4)
fx(wh(.3),13.72,-10); fx(whis(.28,500,950),wt('right','right')+.02,-14); fx(poof(),15.2,-7)
for i in range(9): fx(X.whoosh(.09,q),15.56+i*.094,-13); fx(knock(420),15.6+i*.094,-16)
n1,n2=wt('nine','nineteen'),wt('four','thirty')
for i in range(19): fx(pop(500+14*i),n1+i*.024,-19)
fx(thud(70),n1,-3); fx(wh(.5),18.85,-9)
for i in range(34): fx(pop(500+16*i),n2+i*.014,-20)
fx(boom(.8),n2,-3); fx(X.applause(1.0,q),n2+.1,-21); fx(ding(98),n2+.05,-8)
fx(wh(.35),20.95,-8); al=wt('why','already'); fx(whis(.35,400,1300),al-.03,-13); fx(ding(93),al+.3,-8); fx(wh(.35),24.9,-8)
f1=wt('fin','finish'); a=wt('fin','started')
for i in range(8): fx(knock(200),a+.05+i*(f1-a)/8.5,-8); fx(pop(500+60*i),a+.05+i*(f1-a)/8.5,-12)
fx(ding(96),f1,-6); fx(ding(100),f1+.09,-8); fx(X.applause(.9,q),f1+.05,-20); fx(poof(),26.85,-7)
fx(pop(420),wt('end','hands'),-6); fx(wh(.45),wt('end','look')-.15,-7); fx(ding(86),wt('end','look')+.1,-12)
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
